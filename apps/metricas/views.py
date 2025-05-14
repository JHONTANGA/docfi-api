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
from apps.usuarios.permissions import IsAdmins,IsDesktop
# Create your views here.

''' 
    Metricas generales para admins: deuelve la cantidad total de registros por apartados
    Se filtra por los valores encontrados desde la fecha calculada con base
    al rango de tiempo especificado hasta el dia de hoy.
    los valores se actualizan al pasar del tiempo debido al filtrado. 
'''
@api_view(['GET'])
@permission_classes([IsAuthenticated,IsDesktop])
def ObtenerMetricasGeneralAdminView(request, **kwargs):
    user=request.user
    # diario | mensual | trimestral | semestral | anual | total (defecto)
    medTiempo=kwargs.get('medTiempo', '')
    hoy = timezone.now()

    # Extraer listado total de datos
    usuarios = Usuario.objects.all()
    usuariosAdmin = usuarios.filter(tipo_usuario='admin')
    usuariosUser = usuarios.filter(tipo_usuario='usuario')
    usuariosSoporte = usuarios.filter(tipo_usuario='soporte')
    
    reportes = Reporte.objects.all()
    reportesApr = reportes.filter(estado='aprobado')
    reportesNoApr = reportes.filter(estado='no_aprobado')
    reportesRev = reportes.filter(estado='en_revision')
    reportesIdC = reportes.filter(estado='identidad_confirmada')
    reportesEnt = reportes.filter(estado='entregado')
    reportesArc = reportes.filter(estado='archivado')



    tickets = Ticket.objects.all()
    ticketsEsp = tickets.filter(estado='Espera')
    ticketsAPro = tickets.filter(estado='Proceso')
    ticketsFin = tickets.filter(estado='Finalizado')
    
    pqrs = Pqrs.objects.all()
    pqrsEsp = pqrs.filter(estado='Espera')
    pqrsPro = pqrs.filter(estado='Proceso')
    pqrsFin = pqrs.filter(estado='Finalizado')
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

    tiempo = hoy


    # Establecer valores para calcular el tiempo
    match medTiempo:
        case 'diario':
            tiempo = hoy - timedelta(days=1)
    
        case 'semanal':
            tiempo = hoy - timedelta(days=7)

        case 'mensual':
            tiempo= hoy - timedelta(days=30)
            
        case 'trimestral':
            tiempo= hoy - timedelta(days=90)

        case 'semestral':
            tiempo= hoy - timedelta(days=180)
           
        case 'anual':
            tiempo= hoy - timedelta(days=365)
        # Si se especifica que se desea el total de datos no se aplicarán filtros adicionales
        case 'total':
            tiempo = None
        case _:
            return Response({'detail': 'No se ha especificado una medida de tiempo valida.'}, status=status.HTTP_400_BAD_REQUEST)
    

    '''
        Realizar filtrado con base al valor conseguido en el match

        Se obtienen todos los valores que se encuentren desde la fecha calculada hasta
        el dia de hoy.
    '''
    if tiempo:
        usuarios = usuarios.filter(date_joined__gte=tiempo)
        usuariosUser = usuariosUser.filter(date_joined__gte=tiempo)
        usuariosAdmin = usuariosAdmin.filter(date_joined__gte=tiempo)
        usuariosSoporte = usuariosSoporte.filter(date_joined__gte=tiempo)

        reportes = reportes.filter(fecha_reporte__gte=tiempo)
        reportesApr = reportesApr.filter(fecha_reporte__gte=tiempo)
        reportesNoApr = reportesNoApr.filter(fecha_reporte__gte=tiempo)
        reportesRev = reportesRev.filter(fecha_reporte__gte=tiempo)
        reportesIdC = reportesIdC.filter(fecha_reporte__gte=tiempo)
        reportesEnt = reportesEnt.filter(fecha_reporte__gte=tiempo)
        reportesArc = reportesArc.filter(fecha_reporte__gte=tiempo)

        ticketsEsp = ticketsEsp.filter(fecha__gte=tiempo)
        ticketsAPro = ticketsAPro.filter(fecha__gte=tiempo)
        ticketsFin = ticketsFin.filter(fecha__gte=tiempo)
        tickets = tickets.filter(fecha__gte=tiempo)

        pqrs = pqrs.filter(fecha__gte=tiempo)
        pqrsEsp = pqrsEsp.filter(fecha__gte=tiempo)
        pqrsPro = pqrsPro.filter(fecha__gte=tiempo)
        pqrsFin = pqrsFin.filter(fecha__gte=tiempo)
    
    # Establecer el numero de registros despues de realizar todos los filtros
    numUsuarios = usuarios.count()
    numUsuariosUser = usuariosUser.count()
    numUsuariosAdmin = usuariosAdmin.count()
    numUsuariosSoporte = usuariosSoporte.count()

    numTickets = tickets.count()
    numTicketsEsp = ticketsEsp.count()
    numTicketsAPro = ticketsAPro.count()
    numTicketsFin = ticketsFin.count()

    numPqrs = pqrs.count()
    numpqrsEsp = pqrsEsp.count()
    numpqrsPro = pqrsPro.count()
    numpqrsFin = pqrsFin.count()
    
    numReportes = reportes.count()
    numReportesApr = reportesApr.count()
    numReportesNoApr = reportesNoApr.count()
    numReportesRev = reportesRev.count()
    numreportesIdC = reportesIdC.count()
    numreportesEnt = reportesEnt.count()
    numreportesArc = reportesArc.count()
    
    # Establecer datos para respuesta de la petición
    data={
        f'rango_de_tiempo': medTiempo,
        f'total_usuarios': numUsuarios,

        f'total_usuarios_user': numUsuariosUser,
        f'total_usuarios_admin': numUsuariosAdmin,
        f'total_usuarios_soporte': numUsuariosSoporte,

        f'total_tickets': numTickets,
        f'total_tickets_espera':numTicketsEsp,
        f'total_tickets_proceso':numTicketsAPro,
        f'total_tickets_finalizado':numTicketsFin,

        f'total_pqrs': numPqrs,
        f'total_pqrs_espera': numpqrsEsp,
        f'total_pqrs_proceso': numpqrsPro,
        f'total_pqrs_finalizado': numpqrsFin,

        f'total_reportes_documentos': numReportes,
        f'total_reportes_aprobados': numReportesApr,
        f'total_reportes_no_aprobados': numReportesNoApr,
        f'total_reportes_en_revision': numReportesRev,
        f'total_reportes_en_identidad_confirmada':numreportesIdC,
        f'total_reportes_en_entregado':numreportesEnt,
        f'total_reportes_en_archivado':numreportesArc
    }

    return Response(data,status=status.HTTP_200_OK)