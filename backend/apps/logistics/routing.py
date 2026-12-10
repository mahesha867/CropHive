"""
Capacitated Nearest-Neighbor multi-stop pickup & delivery routing utility.

Computes pickup order greedily by Haversine distance when GPS coordinates are
present, followed by delivery stops. Explicitly tags route_method as
CALCULATED or ESTIMATED depending on coordinate availability.
"""
from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

from apps.core.geo import haversine_km
from apps.crops.models import MeasurementUnit

UNIT_WEIGHT_KG = {
    MeasurementUnit.KG: Decimal("1"),
    MeasurementUnit.QUINTAL: Decimal("100"),
    MeasurementUnit.TON: Decimal("1000"),
}

AVG_SPEED_KMH = Decimal("40.0")


@dataclass
class RouteStopInput:
    order_id: int
    stop_type: str
    label: str
    lat: Optional[Decimal]
    lon: Optional[Decimal]


def compute_order_weight_kg(order) -> Decimal:
    total = Decimal("0.00")
    for item in order.items.select_related("listing").all():
        mult = UNIT_WEIGHT_KG.get(item.listing.unit, Decimal("1"))
        total += item.quantity * mult
    return total.quantize(Decimal("0.01"))


def plan_nearest_neighbor_route(
    pickups: list[RouteStopInput],
    deliveries: list[RouteStopInput],
) -> tuple[list[RouteStopInput], Decimal, Decimal, str]:
    """
    Order pickup stops via nearest-neighbor Haversine distance, then append deliveries.
    Returns (ordered_stops, total_km, est_hours, route_method).
    """
    all_have_gps = all(
        s.lat is not None and s.lon is not None for s in pickups + deliveries
    )

    if not all_have_gps:
        ordered = pickups + deliveries
        # Conservative district-level fallback estimate when GPS is incomplete
        est_km = Decimal(str(max(15, 25 * len(ordered)))).quantize(Decimal("0.01"))
        est_hours = (est_km / AVG_SPEED_KMH).quantize(Decimal("0.01"))
        return ordered, est_km, est_hours, "ESTIMATED"

    remaining = list(pickups)
    ordered: list[RouteStopInput] = []
    total_km = 0.0

    current = remaining.pop(0)
    ordered.append(current)

    while remaining:
        nearest_idx = min(
            range(len(remaining)),
            key=lambda i: haversine_km(
                current.lat, current.lon, remaining[i].lat, remaining[i].lon
            ),
        )
        nxt = remaining.pop(nearest_idx)
        total_km += haversine_km(current.lat, current.lon, nxt.lat, nxt.lon)
        ordered.append(nxt)
        current = nxt

    for d in deliveries:
        total_km += haversine_km(current.lat, current.lon, d.lat, d.lon)
        ordered.append(d)
        current = d

    km_dec = Decimal(str(round(total_km, 2)))
    hours_dec = (km_dec / AVG_SPEED_KMH).quantize(Decimal("0.01"))
    return ordered, km_dec, hours_dec, "CALCULATED"
