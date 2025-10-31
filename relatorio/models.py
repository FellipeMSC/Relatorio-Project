# relatorio/models.py
from django.db import models
from django.utils import timezone

# Opções de escolha para campos fixos
# Isso cria menus dropdown, evitando erros de digitação.
TURNO_CHOICES = (
    ('A', 'Turno A'),
    ('B', 'Turno B'),
    ('C', 'Turno C'),
)

TIPO_SERVICO_CHOICES = (
    ('Preventiva', 'Preventiva'),
    ('Corretiva', 'Corretiva'),
    ('Montagem', 'Montagem'),
    ('Coleta', 'Coleta'),
    ('Rota', 'Rota'),
    ('Filtro de ar', 'Filtro de ar'),
    # Adicione mais tipos se precisar
)


# 1. A Categoria do equipamento (ex: CARGA, TRANSPORTE)
class Categoria(models.Model):
    nome = models.CharField(max_length=100, unique=True) # unique=True impede nomes duplicados

    def __str__(self):
        # Isso define como ele aparece no painel de admin (ex: "TRANSPORTE")
        return self.nome


# 2. O Equipamento (ex: 1017, 6001)
class Equipamento(models.Model):
    numero_id = models.CharField(max_length=20, unique=True, verbose_name="Número ID")
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="equipamentos")
    # ForeignKey = Relacionamento (Um Equipamento pertence a uma Categoria)
    # on_delete=PROTECT = Impede que uma Categoria seja deletada se tiver equipamentos nela.

    def __str__(self):
        # Ex: "1017 (TRANSPORTE)"
        return f"{self.numero_id} ({self.categoria.nome})"


# 3. O Relatório principal de cada turno
class RelatorioTurno(models.Model):
    data = models.DateField(default=timezone.now, verbose_name="Data")
    turno = models.CharField(max_length=1, choices=TURNO_CHOICES, verbose_name="Turno")
    # choices=TURNO_CHOICES = Usa nossas opções de escolha lá de cima
    
    # Vamos adicionar um campo de responsável mais tarde, quando tivermos usuários.
    # Por enquanto, vamos focar nos dados.
    
    criado_em = models.DateTimeField(auto_now_add=True) # Salva a data/hora exata que foi criado

    def __str__(self):
        # Ex: "Relatório de 29/10/2025 - Turno B"
        return f"Relatório de {self.data.strftime('%d/%m/%Y')} - Turno {self.turno}"
    
    class Meta:
        # Garante que só exista um relatório por data/turno
        unique_together = ('data', 'turno')
        # Ordena os relatórios pela data mais nova primeiro
        ordering = ['-data']


# 4. Cada atividade realizada (ex: 6001 - Preventiva)
class Atividade(models.Model):
    relatorio = models.ForeignKey(RelatorioTurno, on_delete=models.CASCADE, related_name="atividades")
    # on_delete=CASCADE = Se o Relatório do dia for apagado, apaga essa atividade junto.
    
    equipamento = models.ForeignKey(Equipamento, on_delete=models.PROTECT, related_name="atividades")
    tipo_servico = models.CharField(max_length=50, choices=TIPO_SERVICO_CHOICES, verbose_name="Tipo de Serviço")

    def __str__(self):
        return f"{self.equipamento.numero_id} - {self.tipo_servico}"


# 5. Os Pontos de Atenção (ex: 1017 - Completou 200 lts óleo)
class PontoDeAtencao(models.Model):
    relatorio = models.ForeignKey(RelatorioTurno, on_delete=models.CASCADE, related_name="pontos_atencao")
    equipamento = models.ForeignKey(Equipamento, on_delete=models.PROTECT, related_name="alertas")
    
    descricao = models.TextField(verbose_name="Descrição")
    reincidente = models.BooleanField(default=False, verbose_name="É reincidente?")
    # BooleanField = Um checkbox (Verdadeiro/Falso)

    def __str__(self):
        return f"Atenção {self.equipamento.numero_id}: {self.descricao[:50]}..." # Mostra os 50 primeiros caracteres