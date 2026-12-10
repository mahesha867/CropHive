from django.contrib import admin

from .models import FPO, FarmerProfile, FpoMembership

admin.site.register(FPO)
admin.site.register(FarmerProfile)
admin.site.register(FpoMembership)
