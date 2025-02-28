from rest_framework.routers import DefaultRouter
from apps.pqrs.views import PqrsView

pqrs_router = DefaultRouter()

pqrs_router.register(
    r'pqrs',
    basename='pqrs',
    viewset=PqrsView
)