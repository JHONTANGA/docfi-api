from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from apps.documentos.models import Documento
from apps.documentos.serializers import DocumentoSerializer
from rest_framework.permissions import IsAuthenticated
# Create your views here.
class DocumentosView(ModelViewSet):
    serializer_class = DocumentoSerializer
    permission_classes = [IsAuthenticated]
    queryset = Documento.objects.all()  