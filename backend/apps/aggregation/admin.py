from django.contrib import admin

from .models import Aggregation, AggregationContribution

admin.site.register(Aggregation)
admin.site.register(AggregationContribution)
