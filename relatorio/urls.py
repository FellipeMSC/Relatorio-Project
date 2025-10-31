# relatorio/urls.py

from django.urls import path
from . import views  # <-- Este arquivo SIM, deve importar o views

urlpatterns = [
    path('', views.criar_relatorio, name='criar_relatorio'),
    path('historico/', views.lista_relatorios, name='lista_relatorios'),
    path('relatorio/<int:pk>/', views.detalhe_relatorio, name='detalhe_relatorio'),
    path('relatorio/<int:pk>/formatado/', views.relatorio_formatado, name='relatorio_formatado'),
]