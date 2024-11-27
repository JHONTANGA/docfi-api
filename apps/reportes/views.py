from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from apps.reportes.models import Reporte
from apps.reportes.serializers import ReporteSerializer
from rest_framework.permissions import IsAuthenticated
# Create your views here.
class ReportesView(ModelViewSet):
    serializer_class = ReporteSerializer
    permission_classes = [IsAuthenticated]
    queryset = Reporte.objects.all()