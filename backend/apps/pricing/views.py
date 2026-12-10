from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .calculator import calculate_recommended_price
from .models import PriceRecommendation
from .serializers import PriceAdvisoryRequestSerializer


class PriceAdvisorView(APIView):
    """Calculate and return a transparent, source-tagged price recommendation."""

    permission_classes = [AllowAny]

    def post(self, request):
        ser = PriceAdvisoryRequestSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data

        result = calculate_recommended_price(
            crop=data["crop"],
            quality_grade=data["quality_grade"],
            unit=data["unit"],
            state=data.get("state", ""),
            distance_km=data["distance_km"],
        )
        if result is None:
            return Response(
                {
                    "detail": f"No reference market price data available for {data['crop'].name}."
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        rec = PriceRecommendation.objects.create(
            crop=data["crop"],
            quality_grade=data["quality_grade"],
            unit=data["unit"],
            state=data.get("state", ""),
            distance_km=data["distance_km"],
            reference_mandi_price=result.reference_mandi_price,
            msp_price=result.msp_price,
            estimated_transport_cost=result.estimated_transport_cost,
            estimated_operational_deductions=result.estimated_operational_deductions,
            recommended_farmer_floor_price=result.recommended_farmer_floor_price,
            suggested_buyer_min_price=result.suggested_buyer_min_price,
            suggested_buyer_max_price=result.suggested_buyer_max_price,
            source=result.source,
            is_simulated=result.is_simulated,
            explanation=result.explanation,
        )

        return Response(
            {
                "id": rec.id,
                "crop": data["crop"].id,
                "crop_name": data["crop"].name,
                "quality_grade": rec.quality_grade,
                "unit": rec.unit,
                "distance_km": str(rec.distance_km),
                "reference_mandi_price": str(rec.reference_mandi_price),
                "msp_price": str(rec.msp_price) if rec.msp_price is not None else None,
                "estimated_transport_cost": str(rec.estimated_transport_cost),
                "estimated_operational_deductions": str(rec.estimated_operational_deductions),
                "recommended_farmer_floor_price": str(rec.recommended_farmer_floor_price),
                "suggested_buyer_range": {
                    "min": str(rec.suggested_buyer_min_price),
                    "max": str(rec.suggested_buyer_max_price),
                },
                "source": rec.source,
                "reference_recorded_at": result.reference_recorded_at,
                "is_simulated": rec.is_simulated,
                "is_estimated": True,
                "explanation": rec.explanation,
            },
            status=status.HTTP_200_OK,
        )
