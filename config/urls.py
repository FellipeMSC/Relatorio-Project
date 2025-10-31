# config/urls.py

from django.contrib import admin
from django.urls import path, include  # Apenas esta linha de import de URLs

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Esta linha é a importante:
    # Ela diz "qualquer outra URL, envie para o arquivo relatorio.urls"
    path('', include('relatorio.urls')),
]