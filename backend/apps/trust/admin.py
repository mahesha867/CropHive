from django.contrib import admin

from .models import Dispute, Notification, Rating

admin.site.register(Rating)
admin.site.register(Dispute)
admin.site.register(Notification)
