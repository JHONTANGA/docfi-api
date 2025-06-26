from django.shortcuts import render
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from apps.reportes.models import Reporte
from apps.reportes.serializers import ReporteSerializer, CrearReporteSerializer, CambiarEstadoReporteSerializer, ActualizarReporteSerializer
from apps.documentos.models import Documento
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.views import APIView
from rest_framework.decorators import permission_classes, api_view, parser_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
from apps.usuarios.permissions import IsAdmin
from apps.auditoria.middleware.auditoria_user import set_current_user
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

# Create your views here.
#class ReportesView(ModelViewSet):
#    serializer_class = ReporteSerializer
#    permission_classes = [IsAuthenticated]
#    queryset = Reporte.objects.all()


# Cambiar estados del reporte por parte de administradores
# Recibe ID del reporte y el estado como string
# Estados: en_revision, aprobado, no_probado, identidad_confirmada, entregado, archivado

@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsAdmin])
def cambiarEstadoReporteView(request, **kwargs):
    set_current_user(request.user)
    # Obtener Argumentos de la petición
    idReporte = kwargs.get('idReporte')
    estado = kwargs.get('estado')
    try:
        reporte = Reporte.objects.get(id=idReporte)
    except Reporte.DoesNotExist:
        return Response({"detail": "No se ha encontrado un reporte con este id"},status=status.HTTP_404_NOT_FOUND)
    
    serializer = CambiarEstadoReporteSerializer(reporte, data={"estado": estado}, partial=True)
    
    if serializer.is_valid():
        # Validar tipo de estado recibido en los argumentos de la petición
        match estado:
            case "en_revision":
                serializer.save()
                return Response({"message": "Estado actualizado a: en_revision"},status=status.HTTP_200_OK)
            case "aprobado":
                serializer.save()
                return Response({"message": "Estado actualizado a: aprobado"},status=status.HTTP_200_OK)
            case "no_aprobado":
                serializer.save()
                return Response({"message": "Estado actualizado a: no_aprobado"},status=status.HTTP_200_OK)
            case "identidad_confirmada":
                serializer.save()
                return Response({"message": "Estado actualizado a: identidad_confirmada"},status=status.HTTP_200_OK)
            case "entregado":
                serializer.save()
                return Response({"message": "Estado actualizado a: entregado"},status=status.HTTP_200_OK)
            case "archivado":
                serializer.save()
                return Response({"message": "Estado actualizado a: archivado"},status=status.HTTP_200_OK)
            case _:
                return Response({"detail": "Estado no valido, Opciones: en_revision, aprobado, no_probado, identidad_confirmada, entregado, archivado"},status=status.HTTP_400_BAD_REQUEST)
    return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)


# Obtener listado de los reportes para admin
@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def listadoReportesAdminView(request, **kwargs):
    data = []
    nextPage = 1
    previousPage = 1

    numdoc = request.GET.get('numero_documento', '').strip()
    estado = request.GET.get('estado', '').strip()

    ESTADOS_VALIDOS = [
        'en_revision',
        'aprobado',
        'no_aprobado',
        'identidad_confirmada',
        'entregado',
        'archivado',
    ]

    reporte = Reporte.objects.select_related('id_documento').all()

    if numdoc:
        reporte = reporte.filter(id_documento__numero_documento__icontains=numdoc)

    if estado in ESTADOS_VALIDOS:
        reporte = reporte.filter(estado=estado)
    elif estado:  
        reporte = reporte.filter(estado='en_revision')
        estado = 'en_revision'

    page = request.GET.get('page', 1)
    paginator = Paginator(reporte, 10)
    try:
        data = paginator.page(page)
    except PageNotAnInteger:
        data = paginator.page(1)
    except EmptyPage:
        data = paginator.page(paginator.num_pages)

    reportes_con_documento = []
    for r in data:
        documento = r.id_documento
        # Construir la URL completa
        foto_url = request.build_absolute_uri(documento.foto_documento.url) if documento.foto_documento else None

        documento_data = {
            'tipo_documento': documento.tipo_documento,
            'numero_documento': documento.numero_documento,
            'fecha_expedicion': documento.fecha_expedicion,
            'nombre_propietario': documento.nombre_propietario,
            'foto_url': foto_url  # Ahora contiene la URL completa
        }
        reporte_data = ReporteSerializer(r, context={'request': request}).data
        reporte_data['documento'] = documento_data

        reportes_con_documento.append(reporte_data)

    query_params = f"numero_documento={numdoc}&estado={estado}"
    if data.has_next():
        nextPage = data.next_page_number()
    if data.has_previous():
        previousPage = data.previous_page_number()
    return Response({
        'data': reportes_con_documento,
        'count': paginator.count,
        'numpages': paginator.num_pages,
        'nextlink': f'reporte/admin/?{query_params}&page={nextPage}',
        'prevlink': f'reporte/admin/?{query_params}&page={previousPage}',
    })



# Obtener listado general de reportes
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def listadoReportesView(request, **kwargs):
    data = []
    nextPage = 1
    previousPage = 1
    numdoc = request.GET.get('numero_documento', '')

    if numdoc == '':
        reporte = Reporte.objects.filter(estado="aprobado")
    else:
        documentos = Documento.objects.filter(numero_documento__icontains=numdoc)
        documento_ids = [documento.id for documento in documentos]
        reporte = Reporte.objects.filter(estado="aprobado", id_documento__in=documento_ids)

    # Paginación
    page = request.GET.get('page', 1)
    paginator = Paginator(reporte, 10)
    try:
        data = paginator.page(page)
    except PageNotAnInteger:
        data = paginator.page(1)
    except EmptyPage:
        data = paginator.page(paginator.num_pages)

    reportes_con_documento = []

    for r in data:
        documento_obj = r.id_documento
        numero_doc = documento_obj.numero_documento
        longitud = len(numero_doc)

        if longitud > 3:
            documento_censurado = '*' * (longitud - 3) + numero_doc[-3:]
        else:
            documento_censurado = numero_doc

        # Construir URL absoluta de la imagen
        if documento_obj.foto_documento:
            foto_url = request.build_absolute_uri(documento_obj.foto_documento.url)
        else:
            foto_url = None

        documento_data = {
            'tipo_documento': documento_obj.tipo_documento,
            'numero_documento': documento_censurado,
            'nombre_propietario': documento_obj.nombre_propietario,
            'foto_documento': foto_url
        }

        reporte_data = ReporteSerializer(r, context={'request': request}).data
        reporte_data['documento'] = documento_data
        reportes_con_documento.append(reporte_data)

    if data.has_next():
        nextPage = data.next_page_number()
    if data.has_previous():
        previousPage = data.previous_page_number()

    return Response({
        'data': reportes_con_documento,
        'count': paginator.count,
        'numpages': paginator.num_pages,
        'nextlink': f'/reporte/listado/?numero_documento={numdoc}&page={nextPage}',
        'prevlink': f'/reporte/listado/?numero_documento={numdoc}&page={previousPage}'
    })

# Obtener listado de reportes del usuario con sesión iniciada
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def listadoMisReportesView(request, **kwargs):
    data = []
    nextPage = 1
    previousPage = 1
    numdoc = request.GET.get('numero_documento', '')

    if numdoc == '':
        reporte = Reporte.objects.filter(id_usuario=request.user.id)
    else:
        documentos = Documento.objects.filter(numero_documento__icontains=numdoc)
        documento_ids = [documento.id for documento in documentos]
        reporte = Reporte.objects.filter(id_usuario=request.user.id, id_documento__in=documento_ids)

    # Paginación
    page = request.GET.get('page', 1)
    paginator = Paginator(reporte, 10)
    try:
        data = paginator.page(page)
    except PageNotAnInteger:
        data = paginator.page(1)
    except EmptyPage:
        data = paginator.page(paginator.num_pages)

    reportes_con_documento = []

    for r in data:
        documento_obj = r.id_documento
        numero_doc = documento_obj.numero_documento
        longitud = len(numero_doc)

        if longitud > 3:
            documento_censurado = '*' * (longitud - 3) + numero_doc[-3:]
        else:
            documento_censurado = numero_doc

        # Construir URL absoluta de la imagen
        if documento_obj.foto_documento:
            foto_url = request.build_absolute_uri(documento_obj.foto_documento.url)
        else:
            foto_url = None

        documento_data = {
            'tipo_documento': documento_obj.tipo_documento,
            'numero_documento': documento_censurado,
            'nombre_propietario': documento_obj.nombre_propietario,
            'foto_documento': foto_url
        }

        reporte_data = ReporteSerializer(r, context={'request': request}).data
        reporte_data['documento'] = documento_data
        reportes_con_documento.append(reporte_data)

    if data.has_next():
        nextPage = data.next_page_number()
    if data.has_previous():
        previousPage = data.previous_page_number()

    return Response({
        'data': reportes_con_documento,
        'count': paginator.count,
        'numpages': paginator.num_pages,
        'nextlink': f'/reporte/mis-reportes/?numero_documento={numdoc}&page={nextPage}',
        'prevlink': f'/reporte/mis-reportes/?numero_documento={numdoc}&page={previousPage}'
    })


# Obtener reporte individual con id
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def obtenerReporteView(request, **kwargs):
    idReporte = kwargs.get('idReporte', '')
    reporte = Reporte.objects.get(id=idReporte)

    documento_obj = reporte.id_documento
    numero_doc = documento_obj.numero_documento
    longitud = len(numero_doc)

    if longitud > 3:
        documento_censurado = '*' * (longitud - 3) + numero_doc[-3:]
    else:
        documento_censurado = numero_doc

    if documento_obj.foto_documento:
        foto_url = request.build_absolute_uri(documento_obj.foto_documento.url)
    else:
        foto_url = None

    documento_data = {
        'tipo_documento': documento_obj.tipo_documento,
        'numero_documento': documento_censurado,
        'nombre_propietario': documento_obj.nombre_propietario,
        'foto_documento': foto_url
    }

    reporte_data = ReporteSerializer(reporte, context={'request': request}).data
    reporte_data['documento'] = documento_data

    return Response({
        'data': [reporte_data],
    })


# Obtener reporte individual con id para Admin
@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def obtenerReporteAdminView(request, **kwargs):
    idReporte = kwargs.get('idReporte', '')
    reporte = Reporte.objects.get(id=idReporte)

    documento = reporte.id_documento

    if documento.foto_documento:
        foto_url = request.build_absolute_uri(documento.foto_documento.url)
    else:
        foto_url = None

    documento_data = {
        'tipo_documento': documento.tipo_documento,
        'numero_documento': documento.numero_documento,
        'fecha_expedicion': documento.fecha_expedicion,
        'nombre_propietario': documento.nombre_propietario,
        'foto_documento': foto_url  # Cambiado a mantener consistencia
    }

    reporte_data = ReporteSerializer(reporte, context={'request': request}).data
    reporte_data['documento'] = documento_data

    return Response({
        'data': [reporte_data],
    })




# Modificar / actualizar reporte
@swagger_auto_schema(method='patch',request_body=ActualizarReporteSerializer)    
@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def actualizarReporteView(request,**kwargs):
    set_current_user(request.user)    
    # Obtener Argumentos de la petición
    idReporte = kwargs.get('idReporte')
    try:
        reporte = Reporte.objects.get(id=idReporte)
    except Reporte.DoesNotExist:
        return Response({"detail": "No se ha encontrado un reporte con este id"},status=status.HTTP_404_NOT_FOUND)
    
    serializer = ActualizarReporteSerializer(reporte, data=request.data, partial=True)
    
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Datos del reporte actualizados"},status=status.HTTP_200_OK)
    return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
'''
# Vista para crear un Reporte
@swagger_auto_schema(method='post',request_body=CrearReporteSerializer)    
@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def CrearReporteView(request, **kwargs):
    serializer = CrearReporteSerializer(data=request.data)
    set_current_user(request.user)    

    if serializer.is_valid():
        try:
            # Obtener datos del documento
            documento_data = {
                'numero_documento': serializer.validated_data.pop('numero_documento'),
                'tipo_documento': serializer.validated_data.pop('tipo_documento'),
                'foto_documento': serializer.validated_data.pop('foto_documento', None),
                'nombre_propietario': serializer.validated_data.pop('nombre_propietario'),
                'fecha_expedicion': serializer.validated_data.pop('fecha_expedicion')
            }

            # Obtener o crear el documento con los datos recibidos en la petición
            documento, created = Documento.objects.get_or_create(
                numero_documento=documento_data['numero_documento'],
                tipo_documento=documento_data['tipo_documento'],
                defaults=documento_data
            )

            # Guardar el reporte estableciendo el ID en base a lo obtenido con el get_or_create
            serializer.save(id_documento=documento)

            return Response({"message": "Reporte creado exitosamente.", "id_documento": documento.id}, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": f"Error al crear el reporte: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
'''
@swagger_auto_schema(method='post', request_body=CrearReporteSerializer)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def CrearReporteView(request):
    serializer = CrearReporteSerializer(data=request.data)
    set_current_user(request.user)

    if serializer.is_valid():
        try:
            documento_data = {
                'numero_documento': serializer.validated_data.pop('numero_documento'),
                'tipo_documento': serializer.validated_data.pop('tipo_documento'),
                'foto_documento': serializer.validated_data.pop('foto_documento', None),
                'nombre_propietario': serializer.validated_data.pop('nombre_propietario'),
                'fecha_expedicion': serializer.validated_data.pop('fecha_expedicion'),
            }

            documento, created = Documento.objects.get_or_create(
                numero_documento=documento_data['numero_documento'],
                tipo_documento=documento_data['tipo_documento'],
                defaults=documento_data
            )

            # Si el documento ya existe pero no tiene foto, actualizarla si se recibe
            if not created and documento.foto_documento is None and documento_data['foto_documento']:
                documento.foto_documento = documento_data['foto_documento']
                documento.save()

            serializer.save(id_documento=documento)
            return Response({
                "message": "Reporte creado exitosamente.",
                "id_documento": documento.id
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": f"Error al crear el reporte: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)