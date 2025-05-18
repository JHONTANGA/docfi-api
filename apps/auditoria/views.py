from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from apps.auditoria.models import Auditoria
from apps.usuarios.permissions import IsAdmins
from datetime import timedelta
from django.utils import timezone

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmins])
def obtenerAuditoria(request, **kwargs):
    usuario_id = request.GET.get('usuario', '').strip()
    modelo = request.GET.get('modelo', '').strip()
    rango = request.GET.get('rango', '').strip().lower() 

    queryset = Auditoria.objects.filter(accion__in=['modificado', 'eliminado', 'creado']).order_by('fecha')

    if usuario_id:
        queryset = queryset.filter(usuario__id=usuario_id)
    if modelo:
        queryset = queryset.filter(modelo_afectado__icontains=modelo)

    # filtro por rango de fecha
    ahora = timezone.now()

    if rango == '1semana':
        fecha_inicio = ahora - timedelta(weeks=1)
        queryset = queryset.filter(fecha__gte=fecha_inicio)
    elif rango == '1mes':
        fecha_inicio = ahora - timedelta(days=30)
        queryset = queryset.filter(fecha__gte=fecha_inicio)
    elif rango == '3meses':
        fecha_inicio = ahora - timedelta(days=90)
        queryset = queryset.filter(fecha__gte=fecha_inicio)
    elif rango == '1año' or rango == '1anio':
        fecha_inicio = ahora - timedelta(days=365)
        queryset = queryset.filter(fecha__gte=fecha_inicio)

    page = request.GET.get('page', 1)
    paginator = Paginator(queryset, 20)

    try:
        data = paginator.page(page)
    except PageNotAnInteger:
        data = paginator.page(1)
    except EmptyPage:
        data = paginator.page(paginator.num_pages)

    resultado = [{
        "id": auditoria.id,
        "usuario": auditoria.usuario.username if auditoria.usuario else None,
        "accion": auditoria.accion,
        "modelo_afectado": auditoria.modelo_afectado,
        "id_objeto": auditoria.id_objeto,
        "datos": auditoria.datos,
        "fecha": auditoria.fecha.isoformat(),
    } for auditoria in data]

    nextPage = data.next_page_number() if data.has_next() else None
    prevPage = data.previous_page_number() if data.has_previous() else None

    base_url = request.build_absolute_uri(request.path)
    query_params = request.GET.copy()

    nextlink = None
    prevlink = None

    if nextPage:
        query_params['page'] = nextPage
        nextlink = f"{base_url}?{query_params.urlencode()}"

    if prevPage:
        query_params['page'] = prevPage
        prevlink = f"{base_url}?{query_params.urlencode()}"

    return Response({
        'data': resultado,
        'count': paginator.count,
        'numpages': paginator.num_pages,
        'nextlink': nextlink,
        'prevlink': prevlink,
    })
