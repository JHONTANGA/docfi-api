from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from apps.pqrs.models import Pqrs
from apps.pqrs.serializers import PqrsSerializer
from rest_framework.permissions import IsAuthenticated
# Create your views here.
class PqrsView(ModelViewSet):
    serializer_class = PqrsSerializer
    permission_class = [IsAuthenticated]
    queryset = Pqrs.objects.all()