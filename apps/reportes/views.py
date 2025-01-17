from django.shortcuts import render
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from apps.reportes.models import Reporte
from apps.reportes.serializers import ReporteSerializer, CambiarEstadoReporteSerializer
from apps.documentos.models import Documento
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.views import APIView
from rest_framework.decorators import permission_classes, api_view
from rest_framework.response import Response
from rest_framework import status
# Create your views here.
class ReportesView(ModelViewSet):
    serializer_class = ReporteSerializer
    permission_classes = [IsAuthenticated]
    queryset = Reporte.objects.all()


# Cambiar estados del reporte por parte de administradores
# Recibe ID del reporte y el estado como string
# Estados: en_revision, aprobado, no_probado, identidad_confirmada, entregado, archivado

@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsAdminUser])
def cambiarEstadoReporteView(self, **kwargs):
    # Obtener Argumentos de la petición
    idReporte = kwargs.get('idReporte')
    estado = kwargs.get('estado')

    reporte = Reporte.objects.get(id=idReporte)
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

# Obtener listado de reportes
@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def listadoReportesView(request, **kwargs):
    data = []
    nextPage = 1
    previousPage = 1
    numdoc = request.GET.get('numero_documento', '')

    # Si se especifica un número de documento, filtrar por el documento relacionado
    if numdoc:
        # Filtrar Documento por número de documento, debe terminar con las cifras proporcionadas
        documento = Documento.objects.filter(numero_documento__endswith=numdoc)

        if documento:  # Si se encuentra el documento
            print('Documento encontrado')
            # Filtrar Reporte que tenga este id_documento
            reporte = Reporte.objects.filter(estado="aprobado", id_documento=documento.id)
        else:
            print('Documento no encontrado')
            reporte = Reporte.objects.none()  # Si no hay documento, devolver un queryset vacío
    else:
        # Si no se proporciona número de documento, simplemente filtrar los reportes aprobados
        reporte = Reporte.objects.filter(estado="aprobado")

    # Paginación
    page = request.GET.get('page', 1)
    paginator = Paginator(reporte, 10)
    try:
        data = paginator.page(page)
    except PageNotAnInteger:
        data = paginator.page(1)
    except EmptyPage:
        data = paginator.page(paginator.num_pages)

    # Incluir los datos del Documento en la respuesta
    reportes_con_documento = []
  
    for r in data:
        # Obtener los campos del Documento relacionado a través de la clave foránea
        documento_data = r.id_documento.numero_documento  # Obtener el número de documento completo
        longitud_documento = len(documento_data)  # Longitud del número de documento

        # Reemplazar los primeros caracteres con asteriscos y dejar las últimas 3 cifras
        if longitud_documento > 3:
            documento_censurado = '*' * (longitud_documento - 3) + documento_data[-3:]
        else:
            documento_censurado = documento_data  # Si el número tiene menos de 3 cifras, mostrar completo

        documento_data = {
            'tipo_documento': r.id_documento.tipo_documento,
            'numero_documento': documento_censurado,
            'nombre_propietario': r.id_documento.nombre_propietario,
        }

        # Serializar el reporte y agregar el Documento relacionado
        reporte_data = ReporteSerializer(r, context={'request': request}).data
        reporte_data['documento'] = documento_data  # Agregar la información del Documento al reporte

        reportes_con_documento.append(reporte_data)

    if data.has_next():
        nextPage = data.next_page_number()
    if data.has_previous():
        previousPage = data.previous_page_number()

    return Response({
        'data': reportes_con_documento,
        'count': paginator.count,
        'numpages': paginator.num_pages,
        'nextlink': 'articulo/?numero_documento=' + numdoc + '&page=' + str(nextPage),
        'prevlink': 'articulo/?numero_documento=' + numdoc + '&page=' + str(previousPage)
    })
