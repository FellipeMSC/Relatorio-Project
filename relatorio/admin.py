# relatorio/admin.py

from django.contrib import admin
from .models import Categoria, Equipamento, RelatorioTurno, Atividade, PontoDeAtencao

# Simplesmente registrar os modelos para que apareçam no admin
admin.site.register(Categoria)
admin.site.register(Equipamento)
admin.site.register(RelatorioTurno)
admin.site.register(Atividade)
admin.site.register(PontoDeAtencao)