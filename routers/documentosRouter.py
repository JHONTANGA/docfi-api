from rest_framework.routers import DefaultRouter
from apps.documentos.views import DocumentosView

documento_router = DefaultRouter()

documento_router.register(
    r'documento',
    basename='documento',
    viewset=DocumentosView
)