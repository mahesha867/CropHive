"""
Transparent Dynamic Pricing Advisor calculation engine.

Formula (per normalized unit):
1. Reference mandi modal price (converted to requested unit if needed).
2. Grade adjustment factor: A=1.08, B=1.00, C=0.88, UNGRADED=0.95.
3. MSP reference (only if crop.has_msp is True and reference has msp_price).
4. Estimated transport cost per kg = 0.50 + (0.015 * distance_km), scaled to unit.
5. Estimated operational deductions = 2.5% of grade-adjusted mandi price.
6. Recommended farmer floor price = max(MSP if applicable, grade_adjusted - deductions - 0.5 * transport).
7. Suggested buyer range = [floor + 0.5 * transport, grade_adjusted * 1.05 + transport].
"""
from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

from apps.crops.models import Crop, MeasurementUnit, PriceReference, QualityGrade

UNIT_TO_KG = {
    MeasurementUnit.KG: Decimal("1"),
    MeasurementUnit.QUINTAL: Decimal("100"),
    MeasurementUnit.TON: Decimal("1000"),
}

GRADE_MULTIPLIER = {
    QualityGrade.A: Decimal("1.08"),
    QualityGrade.B: Decimal("1.00"),
    QualityGrade.C: Decimal("0.88"),
    QualityGrade.UNGRADED: Decimal("0.95"),
}

OPERATIONAL_DEDUCTION_RATE = Decimal("0.025")


@dataclass(frozen=True)
class PriceCalculationResult:
    reference_mandi_price: Decimal
    msp_price: Optional[Decimal]
    estimated_transport_cost: Decimal
    estimated_operational_deductions: Decimal
    recommended_farmer_floor_price: Decimal
    suggested_buyer_min_price: Decimal
    suggested_buyer_max_price: Decimal
    source: str
    reference_recorded_at: str
    is_simulated: bool
    explanation: str


def convert_price(amount: Decimal, from_unit: str, to_unit: str) -> Decimal:
    if from_unit == to_unit:
        return amount
    per_kg = amount / UNIT_TO_KG[from_unit]
    return (per_kg * UNIT_TO_KG[to_unit]).quantize(Decimal("0.01"))


def calculate_recommended_price(
    *,
    crop: Crop,
    quality_grade: str,
    unit: str,
    state: str = "",
    distance_km: Decimal = Decimal("50"),
) -> Optional[PriceCalculationResult]:
    """Compute a transparent, documented price recommendation from reference data."""
    ref = None
    if state:
        ref = (
            PriceReference.objects.filter(crop=crop, state__iexact=state)
            .order_by("-recorded_at")
            .first()
        )
    if ref is None:
        ref = PriceReference.objects.filter(crop=crop).order_by("-recorded_at").first()
    if ref is None:
        return None

    mandi_price = convert_price(ref.modal_price, ref.unit, unit)
    msp_converted = (
        convert_price(ref.msp_price, ref.unit, unit)
        if crop.has_msp and ref.msp_price is not None
        else None
    )

    grade_mult = GRADE_MULTIPLIER.get(quality_grade, Decimal("0.95"))
    grade_adjusted = (mandi_price * grade_mult).quantize(Decimal("0.01"))

    # Transport cost: ₹0.50/kg base + ₹0.015/kg per km, scaled to unit
    transport_per_kg = Decimal("0.50") + (Decimal("0.015") * distance_km)
    transport_cost = (transport_per_kg * UNIT_TO_KG[unit]).quantize(Decimal("0.01"))

    operational_deductions = (grade_adjusted * OPERATIONAL_DEDUCTION_RATE).quantize(
        Decimal("0.01")
    )

    farmer_floor = (
        grade_adjusted - operational_deductions - (transport_cost * Decimal("0.5"))
    ).quantize(Decimal("0.01"))
    if msp_converted is not None and msp_converted > farmer_floor:
        farmer_floor = msp_converted

    buyer_min = (farmer_floor + (transport_cost * Decimal("0.5"))).quantize(Decimal("0.01"))
    buyer_max = (grade_adjusted * Decimal("1.05") + transport_cost).quantize(Decimal("0.01"))

    msp_note = f"MSP reference: ₹{msp_converted}/{unit}. " if msp_converted else "No MSP applicable. "
    explanation = (
        f"Estimated from {ref.market_name} modal price ₹{mandi_price}/{unit} "
        f"(grade {quality_grade} x{grade_mult} = ₹{grade_adjusted}/{unit}). "
        f"{msp_note}"
        f"Deducts 2.5% operational fee (₹{operational_deductions}) and 50% of "
        f"estimated {distance_km}km transport (₹{transport_cost}/{unit}). "
        f"Advisory estimate only, not a guaranteed selling price."
    )

    return PriceCalculationResult(
        reference_mandi_price=mandi_price,
        msp_price=msp_converted,
        estimated_transport_cost=transport_cost,
        estimated_operational_deductions=operational_deductions,
        recommended_farmer_floor_price=farmer_floor,
        suggested_buyer_min_price=buyer_min,
        suggested_buyer_max_price=buyer_max,
        source=ref.source,
        reference_recorded_at=ref.recorded_at.isoformat(),
        is_simulated=ref.is_simulated,
        explanation=explanation,
    )
