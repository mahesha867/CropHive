from django.contrib import admin

from .models import CreditApplication, StorageFacility, StorageReservation

admin.site.register(StorageFacility)
admin.site.register(StorageReservation)
admin.site.register(CreditApplication)
