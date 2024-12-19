from django.shortcuts import render
from apps.reportes.models import Reporte
from apps.reportes.serializers import ReporteSerializer, CambiarEstadoReporteSerializer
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