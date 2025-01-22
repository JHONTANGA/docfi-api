"""
URL configuration for docfiApi project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Imports usuarios | sesiones
from apps.usuarios.views import LoginAPIView, RegisterAPIView, get_user_data, activarUsuarioView, desactivarUsuarioView
# Imports documentos
from routers.documentosRouter import documento_router
# Imports Reportes
from routers.reportesRouter import reporte_router
from apps.reportes.views import cambiarEstadoReporteView
# Import pqrs
from routers.pqrsRouter import pqrs_router 
# Import ticket
from routers.ticketRouter import ticket_router 

urlpatterns = [
    # Django admin
    path('admin/', admin.site.urls),
    # Usuarios
    path('api/usuario/activar/<int:idUsuario>/', activarUsuarioView, name='activar-usuario'),
    path('api/usuario/desactivar/<int:idUsuario>/', desactivarUsuarioView, name='desactivar-usuario'),
    # Sesiones
    path('api/login/', LoginAPIView.as_view(), name='login'),
    path('api/register/', RegisterAPIView.as_view(), name='register'),
    path('api/me/', get_user_data, name='me'),
    # Documentos
    path('api/', include(documento_router.urls), name='documento'),
    # Reportes de documentos
    path('api/', include(reporte_router.urls), name='reporte'),
    path('api/reporte/estado/<int:idReporte>/<str:estado>', cambiarEstadoReporteView, name='cambiar-estado-reporte'),
    # pqrs
    path('api/',include(pqrs_router.urls),name ='pqrs'),
    # ticket
    path('api/',include(ticket_router.urls),name ='ticket')
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
