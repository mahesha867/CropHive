from rest_framework import serializers

from .models import Dispute, Notification, Rating


class RatingSerializer(serializers.ModelSerializer):
    rater_username = serializers.CharField(source="rater.username", read_only=True)
    ratee_username = serializers.CharField(source="ratee.username", read_only=True)

    class Meta:
        model = Rating
        fields = (
            "id",
            "order",
            "rater",
            "rater_username",
            "ratee",
            "ratee_username",
            "score",
            "comment",
            "created_at",
        )
        read_only_fields = ("id", "rater", "created_at")


class DisputeSerializer(serializers.ModelSerializer):
    raised_by_username = serializers.CharField(
        source="raised_by.username", read_only=True
    )
    order_number = serializers.CharField(source="order.order_number", read_only=True)

    class Meta:
        model = Dispute
        fields = (
            "id",
            "order",
            "order_number",
            "raised_by",
            "raised_by_username",
            "reason",
            "status",
            "resolution_notes",
            "resolved_by",
            "resolved_at",
            "created_at",
        )
        read_only_fields = (
            "id",
            "raised_by",
            "status",
            "resolution_notes",
            "resolved_by",
            "resolved_at",
            "created_at",
        )


class DisputeResolveSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["RESOLVED", "REJECTED"])
    resolution_notes = serializers.CharField(min_length=3)


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ("id", "title", "message", "is_read", "created_at")
        read_only_fields = ("id", "title", "message", "created_at")
