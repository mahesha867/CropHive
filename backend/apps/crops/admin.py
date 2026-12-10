from django.contrib import admin

from .models import Crop, CropCategory, CropListing, ListingImage, PriceReference

admin.site.register(CropCategory)
admin.site.register(Crop)
admin.site.register(PriceReference)
admin.site.register(CropListing)
admin.site.register(ListingImage)
