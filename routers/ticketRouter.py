from rest_framework.routers import DefaultRouter
from apps.ticket.views import TicketView

ticket_router = DefaultRouter()

ticket_router.register(
    r'ticket',
    basename='ticket',
    viewset=TicketView
)