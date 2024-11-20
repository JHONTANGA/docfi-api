from rest_framework.routers import DefaultRouter
from apps.reportes.views import ReportesView

reporte_router = DefaultRouter()

reporte_router.register(
    r'reporte',
    basename='reporte',
    viewset=ReportesView
)