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
from rest_framework_simplejwt.views import TokenRefreshView
from django.urls import re_path
from rest_framework import permissions

# Imports usuarios | sesiones
from apps.usuarios.views import LoginAPIView, LoginAdminAPIView,RegisterAPIView, listadoUsuariosView, obtenerUsuarioID, get_user_data, activarUsuarioView, desactivarUsuarioView, cambiarRolUsuarioView, actualizarUsuarioView,actualizarPerfilView,EnviarCodigoVerificacionView,VerificarCodigoVerificacionView,VerificacionFinalAPIView,VerificacionFinalAdminAPIView,CambiarContraView,RecuperarContraView, ValidarIdentidadFechaView
# Imports documentos
from routers.documentosRouter import documento_router
# Imports Reportes
#from routers.reportesRouter import reporte_router
from apps.reportes.views import cambiarEstadoReporteView, obtenerReporteView, obtenerReporteAdminView, listadoReportesView, listadoMisReportesView, listadoReportesAdminView, CrearReporteView, actualizarReporteView
# Imports pqrs
from routers.pqrsRouter import pqrs_router 
from apps.pqrs.views import listadoPqrsView, listadoPqrsAdminView, obtenerPqrsID, CrearPqrsView, cambiarEstadoPqrsView, usuarioAsignadoPqrsView
# Imports ticket
from routers.ticketRouter import ticket_router 
from apps.ticket.views import listadoTicketsAdminView, listadoTicketsView, obtenerTicketID, CrearTicketView, cambiarEstadoTicketView, usuarioAsignadoTicketView
# Imports Métricas
from apps.metricas.views import ObtenerMetricasGeneralAdminView
# Imports auditoria
from apps.auditoria.views import obtenerAuditoria,obtenerAuditoriaPorId
# Imports drf_yasg
from drf_yasg.views import get_schema_view
from drf_yasg import openapi


# Sub-Rutas de usuarios
usuario_patterns = [
    path('<int:idUsuario>/', obtenerUsuarioID, name='obtener-usuario'),
    path('listado/', listadoUsuariosView, name='listado-usuarios'),
    path('activar/<int:idUsuario>/', activarUsuarioView, name='activar-usuario'),
    path('desactivar/<int:idUsuario>/', desactivarUsuarioView, name='desactivar-usuario'),
    path('rol/<int:idUsuario>/<str:rol>/', cambiarRolUsuarioView, name='rol-usuario'),
    path('actualizar/<int:idUsuario>/', actualizarUsuarioView, name='actualizar-usuario'),
    path('cambiar-contra/', CambiarContraView.as_view(), name='cambiar-contraseña'),
    path('recuperar-contra/', RecuperarContraView.as_view(), name='recuperar-contraseña'),
    path('validar-identidad-fecha/', ValidarIdentidadFechaView.as_view(), name='validar-identidad-fecha'),
    path('perfil/actualizar/<int:idUsuario>/', actualizarPerfilView, name='actualizar-perfil'),
]

# Sub-Rutas de reportes 
reporte_patterns = [
    path('<int:idReporte>/', obtenerReporteView, name='obtener-reporte'),
    path('admin/<int:idReporte>/', obtenerReporteAdminView, name='obtener-reporte-Admin'),
    path('listado/', listadoReportesView, name='listado-reportes'),
    path('mis-reportes/', listadoMisReportesView, name='listado-mis-reportes'),
    path('crear/', CrearReporteView, name='crear-reporte'),
    path('actualizar/<int:idReporte>/', actualizarReporteView, name='actualizar-reporte'),
    path('estado/<int:idReporte>/<str:estado>/', cambiarEstadoReporteView, name='cambiar-estado-reporte'),
    path('admin/listado/', listadoReportesAdminView, name='listado-reportes-admin'),
]

# Sub-Rutas de Tickets
ticket_patterns = [
    path('<int:idTicket>/', obtenerTicketID, name='obtener-ticket'),
    path('crear/', CrearTicketView, name='crear-ticket'),
    path('estado/<int:idTicket>/<str:estado>/', cambiarEstadoTicketView, name='cambiar-estado-reporte'),
    path('tomar/<int:idTicket>/', usuarioAsignadoTicketView, name='tomar-ticket'),
    path('admin/listado/', listadoTicketsAdminView, name='listado-tickets-admin'),
    path('listado/', listadoTicketsView, name='listado-tickets'),
]

# Sub-Rutas de PQRS
pqrs_patterns = [
    path('<int:idPqrs>/', obtenerPqrsID, name='obtener-pqrs'),
    path('crear/', CrearPqrsView, name='crear-pqrs'),
    path('estado/<int:idPqrs>/<str:estado>/', cambiarEstadoPqrsView, name='cambiar-estado-reporte'),
    path('tomar/<int:idPqrs>/', usuarioAsignadoPqrsView, name='tomar-pqrs'),
    path('listado/', listadoPqrsView, name='listado-pqrs'),
    path('admin/listado/', listadoPqrsAdminView, name='listado-pqrs-admin'),
]

# Sub-Rutas de Métricas
metricas_patterns = [
    path('admin/general/<str:medTiempo>/', ObtenerMetricasGeneralAdminView, name='obtener-metricas-general-admin')
]

# auditoria
auditorias_patterns=[
    path('admin/listado/', obtenerAuditoria, name='auditoria-filtro'),
    path('admin/detalle/<int:id>/', obtenerAuditoriaPorId, name='auditoria-detalle')    
]

#doble factor autenticación
dosfa_patterns = [
    #path('enviar-codigo/', EnviarCodigoVerificacionView.as_view(), name='enviar-codigo'), 
    #path('verificar-codigo/', VerificarCodigoVerificacionView.as_view()),
]

# Documentacion API Swager
schema_view = get_schema_view(
   openapi.Info(
      title="Docfi API",
      default_version='v1',
      description="Documentacion del API Rest del proyecto formativo Docfi",
      terms_of_service="https://www.docfi.com/terminos-servicio",
      contact=openapi.Contact(email="joanestiven4.3@gmail.com"),
      license=openapi.License(name="BSD License"),
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)


urlpatterns = [
    # Documentacion
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    # Django admin
    path('admin/', admin.site.urls),
    # Usuarios
    path('api/usuario/', include((usuario_patterns, 'usuarios'))),
    # Sesiones usuarios
    path('api/login/', LoginAPIView.as_view(), name='login'),
    path('api/login/verificar/', VerificacionFinalAPIView.as_view(), name='login-verificar'),
    # Sesiones admin
    path('api/admin/login/', LoginAdminAPIView.as_view(), name='login-admin'),
    path('api/admin/login/verificar/', VerificacionFinalAdminAPIView.as_view(), name='login-admi-verificar'),
    # Registro de usuarios
    path('api/register/', RegisterAPIView.as_view(), name='register'),
    path('api/me/', get_user_data, name='me'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='refresh-token'),
    # Documentos
    #path('api/', include(documento_router.urls), name='documento'),
    # Reportes de documentos
    path('api/reporte/', include((reporte_patterns, 'reportes'))),
    # pqrs
    path('api/pqrs/',include((pqrs_patterns, 'pqrs'))),
    # ticket
    path('api/ticket/',include((ticket_patterns, 'tickets'))),
    # métricas
    path('api/metricas/', include((metricas_patterns, 'metricas'))),
    # auditoria
    path('api/auditoria/', include((auditorias_patterns, 'auditorias'))),
    #2fa
    #path('api/2fa/', include((dosfa_patterns, 'dosfa')))
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
