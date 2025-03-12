from django.shortcuts import render
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from apps.usuarios.models import Usuario
from apps.reportes.models import Reporte
from apps.ticket.models import Ticket
from apps.pqrs.models import Pqrs
from datetime import datetime, timedelta
# Create your views here.

''' 
    Metricas generales para admins: deuelve la cantidad total de registros por apartados
    Se filtra por los valores encontrados desde la fecha calculada con base
    al rango de tiempo especificado hasta el dia de hoy.
    los valores se actualizan al pasar del tiempo debido al filtrado. 
'''
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ObtenerMetricasGeneralAdminView(request, **kwargs):
    user=request.user
    # diario | mensual | trimestral | semestral | anual | total (defecto)
    medTiempo=kwargs.get('medTiempo', '')
    hoy = timezone.now()

    # Extraer listado total de datos
    usuarios = Usuario.objects.all()
    reportes = Reporte.objects.all()
    reportesApr = reportes.filter(estado='aprobado')
    reportesNoApr = reportes.filter(estado='no_aprobado')
    reportesRev = reportes.filter(estado='en_revision')
    tickets = Ticket.objects.all()
    pqrs = Pqrs.objects.all()

    ''' 
        Filtrar por tiempo
        - Se filtra por dias en base a la fecha actual restando el tiempo
        deseado con respecto a la fecha actual
        - Luego se filtran los datos desde la fecha resultante de la resta hasta la fecha actual
        
        Mensual: 30 dias
        Trimestral: 90 dias
        Semestral: 180 dias
        Anual: 365 dias
        Total: sin filtros
    '''

    ult_mes= hoy - timedelta(days=30)
    ult_trim= hoy - timedelta(days=90)
    ult_sem= hoy - timedelta(days=180)
    ult_an= hoy - timedelta(days=365)

    '''
        Realizar filtrado con base al valor del parametro del medTiempo
        extraido del endpoint

        Se obtienen todos los valores que se encuentren desde la fecha calculada hasta
        el dia de hoy.
    '''
    match medTiempo:
        case 'mensual':
            print(hoy)
            print(ult_mes)
            usuarios = usuarios.filter(date_joined__gte=ult_mes)
            reportes = reportes.filter(fecha_reporte__gte=ult_mes)
            reportesApr = reportesApr.filter(fecha_reporte__gte=ult_mes)
            reportesNoApr = reportesApr.filter(fecha_reporte__gte=ult_mes)
            reportesRev = reportesRev.filter(fecha_reporte__gte=ult_mes)
            tickets = tickets.filter(fecha__gte=ult_mes)
            pqrs = pqrs.filter(fecha__gte=ult_mes)
        case 'trimestral':
            usuarios = usuarios.filter(date_joined__gte=ult_trim)
            reportes = reportes.filter(fecha_reporte__gte=ult_trim)
            reportesApr = reportesApr.filter(fecha_reporte__gte=ult_trim)
            reportesNoApr = reportesApr.filter(fecha_reporte__gte=ult_trim)
            reportesRev = reportesRev.filter(fecha_reporte__gte=ult_trim)
            tickets = tickets.filter(fecha__gte=ult_trim)
            pqrs = pqrs.filter(fecha__gte=ult_trim)
        case 'semestral':
            usuarios = usuarios.filter(date_joined__gte=ult_sem)
            reportes = reportes.filter(fecha_reporte__gte=ult_sem)
            reportesApr = reportesApr.filter(fecha_reporte__gte=ult_sem)
            reportesNoApr = reportesApr.filter(fecha_reporte__gte=ult_sem)
            reportesRev = reportesRev.filter(fecha_reporte__gte=ult_sem)
            tickets = tickets.filter(fecha__gte=ult_sem)
            pqrs = pqrs.filter(fecha__gte=ult_sem)
        case 'anual':
            usuarios = usuarios.filter(date_joined__gte=ult_an)
            reportes = reportes.filter(fecha_reporte__gte=ult_an)
            reportesApr = reportesApr.filter(fecha_reporte__gte=ult_an)
            reportesNoApr = reportesApr.filter(fecha_reporte__gte=ult_an)
            reportesRev = reportesRev.filter(fecha_reporte__gte=ult_an)
            tickets = tickets.filter(fecha__gte=ult_an)
            pqrs = pqrs.filter(fecha__gte=ult_an)
        # Si se especifica que se desea el total de datos no se aplicarán filtros adicionales
        case 'total':
            pass
        case _:
            return Response({'detail': 'No se ha especificado una medida de tiempo valida.'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Establecer el numero de registros despues de realizar todos los filtros
    numUsuarios = usuarios.count()
    numTickets = tickets.count()
    numPqrs = pqrs.count()
    numReportes = reportes.count()
    numReportesApr = reportesApr.count()
    numReportesNoApr = reportesNoApr.count()
    numReportesRev = reportesRev.count()
    
    # Establecer datos para respuesta de la petición
    data={
        f'rango_de_tiempo': medTiempo,
        f'total_usuarios': numUsuarios,
        f'total_tickets': numTickets,
        f'total_pqrs': numPqrs,
        f'total_reportes_documentos': numReportes,
        f'total_reportes_aprobados': numReportesApr,
        f'total_reportes_no_aprobados': numReportesNoApr,
        f'total_reportes_en_revision': numReportesRev,

    }

    return Response(data,status=status.HTTP_200_OK)