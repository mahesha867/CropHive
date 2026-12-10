from django.contrib import admin

from .models import (
    DeliveryConfirmation,
    Shipment,
    ShipmentStop,
    TransporterProfile,
    Vehicle,
)

admin.site.register(TransporterProfile)
admin.site.register(Vehicle)
admin.site.register(Shipment)
admin.site.register(ShipmentStop)
admin.site.register(DeliveryConfirmation)
