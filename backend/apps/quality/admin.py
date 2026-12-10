from django.contrib import admin

from .models import QualityChecklist, QualityEvidence, QualityVerification

admin.site.register(QualityChecklist)
admin.site.register(QualityVerification)
admin.site.register(QualityEvidence)
