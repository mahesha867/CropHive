from django.contrib import admin

from .models import InventoryReservation, Order, OrderEvent, OrderItem

admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(InventoryReservation)
admin.site.register(OrderEvent)
