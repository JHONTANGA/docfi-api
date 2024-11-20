from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from apps.documentos.models import Documento
from apps.documentos.serializers import DocumentoSerializer
# Create your views here.
class DocumentosView(ModelViewSet):
    serializer_class = DocumentoSerializer
    queryset = Documento.objects.all()