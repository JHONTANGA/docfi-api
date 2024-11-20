from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from apps.reportes.models import Reporte
from apps.reportes.serializers import ReporteSerializer
# Create your views here.
class ReportesView(ModelViewSet):
    serializer_class = ReporteSerializer
    queryset = Reporte.objects.all()