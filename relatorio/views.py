# relatorio/views.py
from django.shortcuts import render, redirect
from .models import Equipamento, RelatorioTurno, Atividade, PontoDeAtencao
from .models import Categoria

def criar_relatorio(request):
    
    todos_equipamentos = Equipamento.objects.all().order_by('numero_id')

    if request.method == "POST":
        
        data = request.POST.get('data')
        turno = request.POST.get('turno')
        
        novo_relatorio = RelatorioTurno.objects.create(data=data, turno=turno)
        
        # --- LÓGICA DE ATIVIDADE ATUALIZADA ---
        # 1. Pegamos os NÚMEROS (texto) que ele digitou
        equipamentos_atividade_numeros = request.POST.getlist('equipamento_atividade')
        tipos_servico = request.POST.getlist('tipo_servico')
        
        for i in range(len(equipamentos_atividade_numeros)):
            # Limpa o texto (remove espaços em branco antes/depois)
            equip_numero = equipamentos_atividade_numeros[i].strip() 
            tipo = tipos_servico[i]
            
            if equip_numero: # Só tenta salvar se algo foi digitado
                try:
                    # 2. Tenta ENCONTRAR o equipamento por esse número
                    equipamento = Equipamento.objects.get(numero_id=equip_numero)
                    
                    # 3. Se encontrou, cria a atividade
                    Atividade.objects.create(
                        relatorio=novo_relatorio,
                        equipamento=equipamento,
                        tipo_servico=tipo
                    )
                except Equipamento.DoesNotExist:
                    # 4. Se NÃO encontrou (erro de digitação), PULA esta linha e continua
                    print(f"AVISO: Equipamento '{equip_numero}' não encontrado. Atividade pulada.")
                    pass 

        # --- LÓGICA DE PONTO DE ATENÇÃO ATUALIZADA ---
        # 1. Pegamos os NÚMEROS (texto)
        equipamentos_atencao_numeros = request.POST.getlist('equipamento_atencao')
        descricoes = request.POST.getlist('descricao')
        reincidentes = request.POST.getlist('reincidente') 

        for i in range(len(equipamentos_atencao_numeros)):
            equip_numero = equipamentos_atencao_numeros[i].strip()
            desc = descricoes[i]
            eh_reincidente = str(i) in reincidentes
            
            if equip_numero and desc: # Só tenta se tiver número E descrição
                try:
                    # 2. Tenta ENCONTRAR o equipamento
                    equipamento = Equipamento.objects.get(numero_id=equip_numero)
                    
                    # 3. Se encontrou, cria o ponto de atenção
                    PontoDeAtencao.objects.create(
                        relatorio=novo_relatorio,
                        equipamento=equipamento,
                        descricao=desc,
                        reincidente=eh_reincidente
                    )
                except Equipamento.DoesNotExist:
                    # 4. Se NÃO encontrou, PULA
                    print(f"AVISO: Equipamento '{equip_numero}' não encontrado. Ponto de Atenção pulado.")
                    pass

        return redirect('criar_relatorio') 
    
    context = {
        'todos_equipamentos': todos_equipamentos
    }
    return render(request, 'relatorio/formulario.html', context)

def lista_relatorios(request):
    # 1. Busca TODOS os objetos RelatorioTurno no banco de dados
    todos_relatorios = RelatorioTurno.objects.all()
    
    # 2. Define o contexto para enviar os dados ao template
    context = {
        'todos_relatorios': todos_relatorios
    }
    
    # 3. Renderiza o novo template que vamos criar
    return render(request, 'relatorio/lista_relatorios.html', context)


def detalhe_relatorio(request, pk):
    # 'pk' é o ID do relatório que veio da URL
    
    # 1. Busca o Relatório específico pelo seu ID (pk)
    relatorio = RelatorioTurno.objects.get(pk=pk)
    
    # 2. Busca as Atividades e Pontos de Atenção que pertencem a ESSE relatório
    atividades = relatorio.atividades.all()
    pontos_atencao = relatorio.pontos_atencao.all()
    
    # 3. Define o contexto
    context = {
        'relatorio': relatorio,
        'atividades': atividades,
        'pontos_atencao': pontos_atencao
    }
    
    # 4. Renderiza o template de detalhes
    return render(request, 'relatorio/detalhe_relatorio.html', context)

def relatorio_formatado(request, pk):
    # 1. Busca o relatório principal (igual à view de detalhe)
    relatorio = RelatorioTurno.objects.get(pk=pk)
    
    # 2. Busca todas as categorias que existem
    categorias = Categoria.objects.all()
    
    # 3. Esta é a "mágica": criar um dicionário para organizar os dados
    dados_agrupados = {}
    
    # Para cada categoria (CARGA, TRANSPORTE, etc.)
    for categoria in categorias:
        # Pega as atividades DESTE relatório E DESTA categoria
        atividades = relatorio.atividades.filter(equipamento__categoria=categoria)
        
        # Pega os pontos de atenção DESTE relatório E DESTA categoria
        pontos_atencao = relatorio.pontos_atencao.filter(equipamento__categoria=categoria)
        
        # Só adiciona a categoria ao relatório se ela teve alguma movimentação
        if atividades.exists() or pontos_atencao.exists():
            dados_agrupados[categoria.nome] = {
                'atividades': atividades,
                'pontos_atencao': pontos_atencao
            }

    # 4. Busca os pontos de atenção que não são por equipamento
    #    (No futuro, podemos adicionar um Ponto de Atenção "Geral")
    #    Por enquanto, vamos focar nos agrupados.

    context = {
        'relatorio': relatorio,
        'dados_agrupados': dados_agrupados,
    }
    
    # 5. Renderiza o novo template que vamos criar
    return render(request, 'relatorio/relatorio_formatado.html', context)