# Arquivo: core/views.py

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required 
from .models import Competicao, Modalidade, Equipe, Criterio, Integrante, Pontuacao, VotoPublico, Instituicao, Partida, Penalidade
from django.http import JsonResponse
import json
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt
from django.db import transaction
from django.contrib import messages 
from django.db.models import Sum, Count 
from django.utils import timezone

# --- Views PÃºblicas ---
# (NÃ£o precisam de login)

def view_index_publica(request):
    return render(request, 'index.html')

def view_placar_publico(request):
    return render(request, 'placar.html')

def view_voto_publico(request):
    return render(request, 'voto.html')

def view_telao_publico(request):
    return render(request, 'telao.html')

# --- Views de renderizaÃ§Ã£o de pÃ¡gina (ADMIN) ---

@login_required(login_url='core:login') # Protegido
@ensure_csrf_cookie
def view_admin_shell(request):
    return render(request, 'admin.html')

@login_required(login_url='core:login') # Protegido
@ensure_csrf_cookie
def view_dashboard_content(request):
    # 1. KPIs
    total_competicoes = Competicao.objects.filter(status='active').count()
    total_equipes = Equipe.objects.filter(status='active').count()
    total_modalidades = Modalidade.objects.filter(status='active').count()
    total_votos = VotoPublico.objects.count()

    # 2. Próximas Competições
    hoje = timezone.now().date()
    proximas_competicoes = Competicao.objects.filter(status='active', data__gte=hoje).order_by('data')[:4]
    if proximas_competicoes.count() == 0:
        proximas_competicoes = Competicao.objects.filter(status='active').order_by('-data')[:4]

    # 3. Top 5 Equipes Destaque (Ranking Geral)
    top_equipes = Equipe.objects.filter(status='active').annotate(
        pontos_totais=Sum('pontuacoes__valor')
    ).order_by('-pontos_totais')[:5]

    context = {
        'kpis': {
            'competicoes_ativas': total_competicoes,
            'total_equipes': total_equipes,
            'total_modalidades': total_modalidades,
            'total_votos': total_votos,
        },
        'proximas_competicoes': proximas_competicoes,
        'top_equipes': top_equipes
    }
    
    return render(request, 'dashboard.html', context)

@login_required(login_url='core:login') # Protegido
@ensure_csrf_cookie
def view_gerenciar_competicoes(request):
    lista_de_competicoes = Competicao.objects.all().order_by('-data')
    modalidades = Modalidade.objects.filter(status='active')
    equipes = Equipe.objects.filter(status='active')
    context = {'competicoes': lista_de_competicoes, 'modalidades_disponiveis': modalidades, 'equipes_disponiveis': equipes,}
    return render(request, 'competicoes_v3.html', context)

@login_required(login_url='core:login') # Protegido
@ensure_csrf_cookie
def view_gerenciar_modalidades(request):
    lista_de_modalidades = Modalidade.objects.all().order_by('nome')
    context = {'modalidades': lista_de_modalidades,}
    return render(request, 'modalidades.html', context)

@login_required(login_url='core:login') # Protegido
@ensure_csrf_cookie
def view_gerenciar_equipes(request):
    lista_de_equipes = Equipe.objects.prefetch_related('integrantes', 'modalidades').all().order_by('nome')
    modalidades_ativas = Modalidade.objects.filter(status='active').order_by('nome')
    context = {'equipes': lista_de_equipes, 'modalidades_ativas': modalidades_ativas,}
    return render(request, 'equipes.html', context)

@login_required(login_url='core:login') # Protegido
@ensure_csrf_cookie
def view_lancar_pontos(request):
    competicoes_ativas = Competicao.objects.select_related('modalidade').filter(status='active').order_by('data', 'nome')
    for comp in competicoes_ativas:
        num_rodadas = comp.modalidade.num_rodadas if comp.modalidade else 1
        comp.range_rodadas = range(1, num_rodadas + 1)
    context = {'competicoes': competicoes_ativas,}
    return render(request, 'pontos.html', context)

# --- VIEWS DE CRUD CompetiÃ§Ã£o ---
@login_required(login_url='core:login')
def competicao_criar(request):
    if request.method == 'POST':
        nome = request.POST.get('nome'); data_comp = request.POST.get('data'); descricao = request.POST.get('descricao'); modalidade_id = request.POST.get('modalidade_id'); equipes_ids = request.POST.getlist('participantes')
        if not nome or not data_comp or not modalidade_id:
            messages.error(request, 'Erro: Nome, data e modalidade sÃ£o obrigatÃ³rios.')
            return redirect('core:gerenciar_competicoes')
        try:
            modalidade_obj = Modalidade.objects.get(id=modalidade_id)
            nova_competicao = Competicao.objects.create(nome=nome, data=data_comp, descricao=descricao, status='inactive', modalidade=modalidade_obj)
            if equipes_ids: equipes_objs = Equipe.objects.filter(id__in=equipes_ids); nova_competicao.equipes_participantes.set(equipes_objs)
            messages.success(request, f'CompetiÃ§Ã£o "{nova_competicao.nome}" criada com sucesso!')
            return redirect('core:gerenciar_competicoes')
        except Exception as e:
            messages.error(request, f'Erro ao salvar competiÃ§Ã£o: {e}')
            return redirect('core:gerenciar_competicoes')
    return redirect('core:gerenciar_competicoes')

@login_required(login_url='core:login')
def competicao_deletar(request, comp_id):
    if request.method == 'POST':
        try:
            competicao = get_object_or_404(Competicao, id=comp_id); nome_competicao = competicao.nome
            competicao.delete()
            messages.success(request, f'CompetiÃ§Ã£o "{nome_competicao}" excluÃ­da com sucesso!')
            return redirect('core:gerenciar_competicoes')
        except Exception as e:
            messages.error(request, f'Erro ao deletar competiÃ§Ã£o: {e}')
            return redirect('core:gerenciar_competicoes')
    return redirect('core:gerenciar_competicoes')

@login_required(login_url='core:login')
def competicao_toggle_status(request, comp_id):
    if request.method == 'POST':
        try:
            comp = get_object_or_404(Competicao, id=comp_id); comp.status = 'inactive' if comp.status == 'active' else 'active'; comp.save()
            return JsonResponse({'status': 'sucesso', 'new_status': comp.status, 'new_status_display': comp.get_status_display()})
        except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'erro', 'message': 'MÃ©todo nÃ£o permitido'}, status=405)

@login_required(login_url='core:login')
def competicao_detalhes(request, comp_id):
    try:
        comp = get_object_or_404(Competicao, id=comp_id); equipes_ids = list(comp.equipes_participantes.values_list('id', flat=True))
        data = {'id': comp.id, 'nome': comp.nome, 'data': comp.data.strftime('%Y-%m-%d'), 'descricao': comp.descricao, 'modalidade_id': comp.modalidade.id if comp.modalidade else None, 'equipes_ids': equipes_ids,}
        return JsonResponse({'status': 'sucesso', 'competicao': data})
    except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)

@login_required(login_url='core:login')
def competicao_editar(request, comp_id):
    if request.method == 'POST':
        try:
            comp = get_object_or_404(Competicao, id=comp_id); nome = request.POST.get('nome'); data_comp = request.POST.get('data'); descricao = request.POST.get('descricao'); modalidade_id = request.POST.get('modalidade_id'); equipes_ids = request.POST.getlist('participantes')
            if not nome or not data_comp or not modalidade_id:
                messages.error(request, 'Erro: Nome, data e modalidade sÃ£o obrigatÃ³rios.')
                return redirect('core:gerenciar_competicoes')
            modalidade_obj = Modalidade.objects.get(id=modalidade_id)
            comp.nome = nome; comp.data = data_comp; comp.descricao = descricao; comp.modalidade = modalidade_obj; comp.save()
            if equipes_ids: equipes_objs = Equipe.objects.filter(id__in=equipes_ids); comp.equipes_participantes.set(equipes_objs)
            else: comp.equipes_participantes.clear()
            messages.success(request, f'CompetiÃ§Ã£o "{comp.nome}" atualizada com sucesso!')
            return redirect('core:gerenciar_competicoes')
        except Exception as e:
            messages.error(request, f'Erro ao editar competiÃ§Ã£o: {e}')
            return redirect('core:gerenciar_competicoes')
    return redirect('core:gerenciar_competicoes')

@login_required(login_url='core:login')
def competicao_parametros_detalhes(request, comp_id):
    try:
        comp = get_object_or_404(Competicao, id=comp_id)
        data = {'id': comp.id, 'nome': comp.nome, 'regras_descricao_extra': comp.regras_descricao_extra, 'tipo_pontuacao': comp.tipo_pontuacao, 'max_equipes': comp.max_equipes,}
        return JsonResponse({'status': 'sucesso', 'parametros': data})
    except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)

@login_required(login_url='core:login')
def competicao_parametros_salvar(request, comp_id):
    if request.method == 'POST':
        try:
            comp = get_object_or_404(Competicao, id=comp_id); regras = request.POST.get('regras_descricao_extra'); tipo_pont = request.POST.get('tipo_pontuacao'); max_teams_str = request.POST.get('max_equipes')
            comp.regras_descricao_extra = regras; comp.tipo_pontuacao = tipo_pont
            try: comp.max_equipes = int(max_teams_str) if max_teams_str else None
            except ValueError: comp.max_equipes = None
            comp.save()
            messages.success(request, f'ParÃ¢metros da competiÃ§Ã£o "{comp.nome}" salvos com sucesso!')
            return redirect('core:gerenciar_competicoes')
        except Exception as e:
            messages.error(request, f'Erro ao salvar parÃ¢metros: {e}')
            return redirect('core:gerenciar_competicoes')
    return redirect('core:gerenciar_competicoes')

# --- VIEWS DE CRUD Modalidade ---
@login_required(login_url='core:login')
def modalidade_criar(request):
    if request.method == 'POST':
        nome = request.POST.get('modalidade_name'); descricao = request.POST.get('modalidade_description'); num_rodadas = request.POST.get('modalidade_rounds'); status = request.POST.get('modalidade_status')
        if not nome or not num_rodadas:
            messages.error(request, 'Erro: Nome e nÃºmero de rodadas sÃ£o obrigatÃ³rios.')
            return redirect('core:gerenciar_modalidades')
        try:
            nova_modalidade = Modalidade.objects.create(nome=nome, descricao=descricao, num_rodadas=int(num_rodadas), status=status)
            messages.success(request, f'Modalidade "{nova_modalidade.nome}" criada com sucesso!')
            return redirect('core:gerenciar_modalidades')
        except Exception as e:
            messages.error(request, f'Erro ao criar modalidade: {e}')
            return redirect('core:gerenciar_modalidades')
    return redirect('core:gerenciar_modalidades')

@login_required(login_url='core:login')
def modalidade_detalhes(request, mod_id):
    try: mod = get_object_or_404(Modalidade, id=mod_id); data = {'id': mod.id, 'nome': mod.nome, 'descricao': mod.descricao, 'num_rodadas': mod.num_rodadas, 'status': mod.status,}; return JsonResponse({'status': 'sucesso', 'modalidade': data})
    except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)

@login_required(login_url='core:login')
def modalidade_editar(request, mod_id):
    if request.method == 'POST':
        try:
            mod = get_object_or_404(Modalidade, id=mod_id); nome = request.POST.get('modalidade_name'); descricao = request.POST.get('modalidade_description'); num_rodadas = request.POST.get('modalidade_rounds'); status = request.POST.get('modalidade_status')
            if not nome or not num_rodadas:
                messages.error(request, 'Erro: Nome e nÃºmero de rodadas sÃ£o obrigatÃ³rios.')
                return redirect('core:gerenciar_modalidades')
            mod.nome = nome; mod.descricao = descricao; mod.num_rodadas = int(num_rodadas); mod.status = status; mod.save()
            messages.success(request, f'Modalidade "{mod.nome}" atualizada com sucesso!')
            return redirect('core:gerenciar_modalidades')
        except Exception as e:
            messages.error(request, f'Erro ao editar modalidade: {e}')
            return redirect('core:gerenciar_modalidades')
    return redirect('core:gerenciar_modalidades')

@login_required(login_url='core:login')
def modalidade_regras_detalhes(request, mod_id):
    try: mod = get_object_or_404(Modalidade, id=mod_id); return JsonResponse({'status': 'sucesso', 'id': mod.id, 'nome': mod.nome, 'regras': mod.regras})
    except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)

@login_required(login_url='core:login')
def modalidade_regras_salvar(request, mod_id):
    if request.method == 'POST':
        try:
            mod = get_object_or_404(Modalidade, id=mod_id); mod.regras = request.POST.get('rules_description'); mod.save()
            messages.success(request, f'Regras da modalidade "{mod.nome}" salvas com sucesso!')
            return redirect('core:gerenciar_modalidades')
        except Exception as e:
            messages.error(request, f'Erro ao salvar regras: {e}')
            return redirect('core:gerenciar_modalidades')
    return redirect('core:gerenciar_modalidades')

@login_required(login_url='core:login')
@csrf_exempt # OK para GET
def modalidade_criterios_detalhes(request, mod_id):
    try: mod = get_object_or_404(Modalidade, id=mod_id); criterios = list(mod.criterios.values('id', 'nome')); return JsonResponse({'status': 'sucesso', 'id': mod.id, 'nome': mod.nome, 'criterios': criterios})
    except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)

@login_required(login_url='core:login')
@csrf_exempt # OK, JS envia JSON
@transaction.atomic
def modalidade_criterios_salvar(request, mod_id):
    if request.method == 'POST':
        try:
            mod = get_object_or_404(Modalidade, id=mod_id); data = json.loads(request.body); novos_criterios_nomes = data.get('criterios', [])
            mod.criterios.exclude(nome__in=novos_criterios_nomes).delete()
            for nome_criterio in novos_criterios_nomes:
                if nome_criterio: Criterio.objects.update_or_create(modalidade=mod, nome=nome_criterio.strip())
            return JsonResponse({'status': 'sucesso', 'message': 'CritÃ©rios salvos.'})
        except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'erro', 'message': 'MÃ©todo nÃ£o permitido'}, status=405)

@login_required(login_url='core:login')
def modalidade_deletar(request, mod_id):
    if request.method == 'POST':
        try:
            mod = get_object_or_404(Modalidade, id=mod_id); nome_modalidade = mod.nome
            if Competicao.objects.filter(modalidade=mod).exists():
                messages.error(request, f'Erro: A modalidade "{mod.nome}" estÃ¡ em uso por competiÃ§Ãµes e nÃ£o pode ser excluÃ­da.')
                return redirect('core:gerenciar_modalidades')
            mod.delete()
            messages.success(request, f'Modalidade "{nome_modalidade}" excluÃ­da com sucesso!')
            return redirect('core:gerenciar_modalidades')
        except Exception as e:
            messages.error(request, f'Erro ao deletar modalidade: {e}')
            return redirect('core:gerenciar_modalidades')
    return redirect('core:gerenciar_modalidades')

# --- VIEWS DE CRUD Equipe ---
@login_required(login_url='core:login')
def equipe_criar(request):
    if request.method == 'POST':
        nome = request.POST.get('equipe_name'); lider = request.POST.get('equipe_leader'); descricao = request.POST.get('equipe_description'); status = request.POST.get('equipe_status')
        if not nome:
            messages.error(request, 'Erro: Nome da equipe Ã© obrigatÃ³rio.')
            return redirect('core:gerenciar_equipes')
        try:
            nova_equipe = Equipe.objects.create(nome=nome, lider=lider, descricao=descricao, status=status)
            messages.success(request, f'Equipe "{nova_equipe.nome}" criada com sucesso!')
            return redirect('core:gerenciar_equipes')
        except Exception as e:
            messages.error(request, f'Erro ao criar equipe: {e}')
            return redirect('core:gerenciar_modalidades')
    return redirect('core:gerenciar_equipes')

@login_required(login_url='core:login')
def equipe_detalhes(request, equipe_id):
    try: equipe = get_object_or_404(Equipe, id=equipe_id); data = {'id': equipe.id, 'nome': equipe.nome, 'lider': equipe.lider, 'descricao': equipe.descricao, 'status': equipe.status,}; return JsonResponse({'status': 'sucesso', 'equipe': data})
    except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)

@login_required(login_url='core:login')
def equipe_editar(request, equipe_id):
    if request.method == 'POST':
        try:
            equipe = get_object_or_404(Equipe, id=equipe_id); nome = request.POST.get('equipe_name'); lider = request.POST.get('equipe_leader'); descricao = request.POST.get('equipe_description'); status = request.POST.get('equipe_status')
            if not nome:
                 messages.error(request, 'Erro: Nome da equipe Ã© obrigatÃ³rio.')
                 return redirect('core:gerenciar_equipes')
            equipe.nome = nome; equipe.lider = lider; equipe.descricao = descricao; equipe.status = status; equipe.save()
            messages.success(request, f'Equipe "{equipe.nome}" atualizada com sucesso!')
            return redirect('core:gerenciar_equipes')
        except Exception as e:
            messages.error(request, f'Erro ao editar equipe: {e}')
            return redirect('core:gerenciar_equipes')
    return redirect('core:gerenciar_equipes')

@login_required(login_url='core:login')
@csrf_exempt # OK para GET
def equipe_integrantes_detalhes(request, equipe_id):
    try: equipe = get_object_or_404(Equipe, id=equipe_id); integrantes = list(equipe.integrantes.values('id', 'nome', 'matricula_id')); return JsonResponse({'status': 'sucesso', 'id': equipe.id, 'nome': equipe.nome, 'integrantes': integrantes})
    except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)

@login_required(login_url='core:login')
@csrf_exempt # OK, JS envia JSON
@transaction.atomic
def equipe_integrantes_salvar(request, equipe_id):
    if request.method == 'POST':
        try:
            equipe = get_object_or_404(Equipe, id=equipe_id); data = json.loads(request.body); novos_integrantes_data = data.get('integrantes', [])
            integrantes_existentes_map = {str(i.id): i for i in equipe.integrantes.all()}; integrantes_enviados_ids = set()
            for integrante_data in novos_integrantes_data:
                nome = integrante_data.get('nome','').strip(); matricula = integrante_data.get('id','').strip(); integrante_id_str = str(integrante_data.get('db_id', None))
                if not nome: continue
                if integrante_id_str in integrantes_existentes_map: integrante = integrantes_existentes_map[integrante_id_str]; integrante.nome = nome; integrante.matricula_id = matricula; integrante.save(); integrantes_enviados_ids.add(integrante_id_str)
                else: novo_integrante = Integrante.objects.create(equipe=equipe, nome=nome, matricula_id=matricula); integrantes_enviados_ids.add(str(novo_integrante.id))
            ids_para_deletar = set(integrantes_existentes_map.keys()) - integrantes_enviados_ids
            if ids_para_deletar: Integrante.objects.filter(id__in=ids_para_deletar).delete()
            return JsonResponse({'status': 'sucesso', 'message': 'Integrantes salvos.'})
        except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'erro', 'message': 'MÃ©todo nÃ£o permitido'}, status=405)

@login_required(login_url='core:login')
def equipe_deletar(request, equipe_id):
    if request.method == 'POST':
        try:
            equipe = get_object_or_404(Equipe, id=equipe_id); nome_equipe = equipe.nome
            if Competicao.objects.filter(equipes_participantes=equipe).exists():
                messages.error(request, f'Erro: A equipe "{equipe.nome}" estÃ¡ participando de competiÃ§Ãµes e nÃ£o pode ser excluÃ­da.')
                return redirect('core:gerenciar_equipes')
            equipe.delete()
            messages.success(request, f'Equipe "{nome_equipe}" excluÃ­da com sucesso!')
            return redirect('core:gerenciar_equipes')
        except Exception as e:
            messages.error(request, f'Erro ao deletar equipe: {e}')
            return redirect('core:gerenciar_equipes')
    return redirect('core:gerenciar_equipes')

# --- VIEWS para Associar Modalidades Ã  Equipe ---
@login_required(login_url='core:login')
@csrf_exempt # OK para GET
def equipe_assoc_modalidades_detalhes(request, equipe_id):
    try:
        equipe = get_object_or_404(Equipe.objects.prefetch_related('modalidades'), id=equipe_id)
        associated_mod_ids = list(equipe.modalidades.values_list('id', flat=True))
        all_active_mods = list(Modalidade.objects.filter(status='active').values('id', 'nome'))
        return JsonResponse({'status': 'sucesso','equipe_id': equipe.id,'equipe_nome': equipe.nome,'associated_mod_ids': associated_mod_ids,'all_active_mods': all_active_mods})
    except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)

@login_required(login_url='core:login')
@csrf_exempt # OK, JS envia JSON
def equipe_assoc_modalidades_salvar(request, equipe_id):
    if request.method == 'POST':
        try:
            equipe = get_object_or_404(Equipe, id=equipe_id); data = json.loads(request.body); modalidade_ids = data.get('modalidade_ids', [])
            modalidades_objs = Modalidade.objects.filter(id__in=modalidade_ids, status='active')
            equipe.modalidades.set(modalidades_objs)
            return JsonResponse({'status': 'sucesso', 'message': 'Modalidades associadas salvas.'})
        except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'erro', 'message': 'MÃ©todo nÃ£o permitido'}, status=405)

# --- VIEWS para LanÃ§ar Pontos ---
@login_required(login_url='core:login')
@csrf_exempt # OK para GET
def pontuacao_detalhes(request, comp_id):
    try:
        comp = get_object_or_404(Competicao.objects.prefetch_related('modalidade__criterios', 'equipes_participantes'), id=comp_id); modalidade = comp.modalidade
        if not modalidade: return JsonResponse({'status': 'erro', 'message': 'CompetiÃ§Ã£o sem modalidade definida.'}, status=400)
        criterios = list(modalidade.criterios.values('id', 'nome')); equipes = list(comp.equipes_participantes.values('id', 'nome')); pontuacoes_objs = Pontuacao.objects.filter(competicao=comp); scores = {}
        for p in pontuacoes_objs:
            r = p.rodada; e_id = p.equipe_id; c_id = p.criterio_id
            if r not in scores: scores[r] = {}
            if e_id not in scores[r]: scores[r][e_id] = {}
            scores[r][e_id][c_id] = p.valor
        data = {'id': comp.id, 'nome': comp.nome, 'num_rodadas': modalidade.num_rodadas, 'criterios': criterios, 'equipes': equipes, 'scores': scores,}
        return JsonResponse({'status': 'sucesso', 'data': data})
    except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)

@login_required(login_url='core:login')
@csrf_exempt # OK, JS envia JSON
@transaction.atomic
def pontuacao_salvar_todos(request, comp_id):
    if request.method == 'POST':
        try:
            comp = get_object_or_404(Competicao, id=comp_id); data = json.loads(request.body); scores_data = data.get('scores', {})
            valid_criteria_ids = set(comp.modalidade.criterios.values_list('id', flat=True)); valid_equipe_ids = set(comp.equipes_participantes.values_list('id', flat=True))
            pontuacoes_para_atualizar = []; pontuacoes_para_criar = []; ids_existentes_processados = set()
            pontuacoes_existentes = {(p.rodada, p.equipe_id, p.criterio_id): p for p in Pontuacao.objects.filter(competicao=comp)}
            for rodada_str, equipes_scores in scores_data.items():
                try: rodada = int(rodada_str)
                except ValueError: continue
                for equipe_id_str, criterios_scores in equipes_scores.items():
                    try: equipe_id = int(equipe_id_str)
                    except ValueError: continue
                    if equipe_id not in valid_equipe_ids: continue
                    for criterio_id_str, valor_str in criterios_scores.items():
                        try: criterio_id = int(criterio_id_str)
                        except ValueError: continue
                        if criterio_id not in valid_criteria_ids: continue
                        try: valor = int(valor_str) if valor_str is not None and valor_str != '' else 0
                        except (ValueError, TypeError): valor = 0
                        chave = (rodada, equipe_id, criterio_id)
                        if chave in pontuacoes_existentes:
                            pontuacao_obj = pontuacoes_existentes[chave]
                            if pontuacao_obj.valor != valor: pontuacao_obj.valor = valor; pontuacoes_para_atualizar.append(pontuacao_obj)
                            ids_existentes_processados.add(pontuacao_obj.id)
                        elif valor != 0: pontuacoes_para_criar.append(Pontuacao(competicao=comp, equipe_id=equipe_id, criterio_id=criterio_id, rodada=rodada, valor=valor))
            if pontuacoes_para_atualizar: Pontuacao.objects.bulk_update(pontuacoes_para_atualizar, ['valor'])
            if pontuacoes_para_criar: Pontuacao.objects.bulk_create(pontuacoes_para_criar)
            ids_para_deletar = set(p.id for p in pontuacoes_existentes.values()) - ids_existentes_processados
            pontuacoes_a_deletar = Pontuacao.objects.none()
            for chave, pont_existente in pontuacoes_existentes.items():
                 rod, eq_id, crit_id = chave
                 valor_enviado_str = scores_data.get(str(rod),{}).get(str(eq_id),{}).get(str(crit_id), None)
                 if pont_existente.id in ids_existentes_processados: 
                     if valor_enviado_str in [None, '', 0, '0']:
                          pontuacoes_a_deletar |= Pontuacao.objects.filter(id=pont_existente.id)
                 elif pont_existente.id in ids_para_deletar:
                      pontuacoes_a_deletar |= Pontuacao.objects.filter(id=pont_existente.id)
            if pontuacoes_a_deletar: pontuacoes_a_deletar.delete()
            return JsonResponse({'status': 'sucesso', 'message': 'PontuaÃ§Ãµes salvas.'})
        except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'erro', 'message': 'MÃ©todo nÃ£o permitido'}, status=405)

@login_required(login_url='core:login')
@csrf_exempt # OK, JS envia JSON
def competicao_set_placar_status(request, comp_id):
    if request.method == 'POST':
        try:
            data = json.loads(request.body); is_active = data.get('is_active', False)
            with transaction.atomic():
                if is_active: Competicao.objects.exclude(id=comp_id).update(ativa_no_placar=False)
                comp = get_object_or_404(Competicao, id=comp_id); comp.ativa_no_placar = is_active; comp.save()
            return JsonResponse({'status': 'sucesso', 'active_comp_id': comp_id if is_active else None})
        except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'erro', 'message': 'MÃ©todo nÃ£o permitido'}, status=405)

@login_required(login_url='core:login')
@csrf_exempt # OK, JS envia JSON
def competicao_set_placar_rodada(request, comp_id):
    if request.method == 'POST':
        try:
            data = json.loads(request.body); rodada = data.get('rodada')
            if rodada is None: return JsonResponse({'status': 'erro', 'message': 'Rodada nÃ£o fornecida.'}, status=400)
            comp = get_object_or_404(Competicao, id=comp_id); num_rodadas_modalidade = comp.modalidade.num_rodadas if comp.modalidade else 1
            try: rodada_int = int(rodada); assert 1 <= rodada_int <= num_rodadas_modalidade
            except (ValueError, TypeError, AssertionError): return JsonResponse({'status': 'erro', 'message': 'Rodada invÃ¡lida.'}, status=400)
            comp.rodada_atual_placar = rodada_int; comp.save()
            return JsonResponse({'status': 'sucesso', 'message': f'Rodada {rodada_int} definida.'})
        except Exception as e: return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'erro', 'message': 'MÃ©todo nÃ£o permitido'}, status=405)


# --- API PÃBLICA (PLACAR) ---
@csrf_exempt
def api_dados_placar_publico(request):
    try:
        competicao_ativa = Competicao.objects.select_related('modalidade') \
                                         .prefetch_related('modalidade__criterios', 'equipes_participantes') \
                                         .get(ativa_no_placar=True)
        
        rodada_atual = competicao_ativa.rodada_atual_placar
        criterios = list(competicao_ativa.modalidade.criterios.values('id', 'nome'))
        
        ranking = []
        for equipe in competicao_ativa.equipes_participantes.all():
            pontuacao_total = Pontuacao.objects.filter(
                competicao=competicao_ativa,
                equipe=equipe,
                rodada__lte=rodada_atual
            ).aggregate(total=Sum('valor'))['total'] or 0
            
            ranking.append({
                'id': equipe.id,
                'nome': equipe.nome,
                'pontuacao_total': pontuacao_total
            })
            
        ranking_ordenado = sorted(ranking, key=lambda e: e['pontuacao_total'], reverse=True)
        
        equipe_a = ranking_ordenado[0] if len(ranking_ordenado) > 0 else {'nome': 'Equipe A', 'pontuacao_total': 0}
        equipe_b = ranking_ordenado[1] if len(ranking_ordenado) > 1 else {'nome': 'Equipe B', 'pontuacao_total': 0}

        # Pega os dados de votaÃ§Ã£o (NOVO)
        votos_contados = VotoPublico.objects.filter(competicao=competicao_ativa) \
                                        .values('equipe__nome') \
                                        .annotate(total_votos=Count('id')) \
                                        .order_by('-total_votos')
                                        
        votos_formatados = [{'nome': voto['equipe__nome'], 'votos': voto['total_votos']} for voto in votos_contados]

        dados = {
            'competicao': competicao_ativa.nome,
            'modalidade': competicao_ativa.modalidade.nome,
            'rodada_atual': rodada_atual,
            'confronto_telao': {
                'equipeA': equipe_a['nome'],
                'scoreA': equipe_a['pontuacao_total'],
                'equipeB': equipe_b['nome'],
                'scoreB': equipe_b['pontuacao_total'],
            },
            'ranking_geral': ranking_ordenado,
            'criterios_modalidade': criterios,
            'dados_votacao': votos_formatados # NOVO
        }
        
        return JsonResponse({'status': 'sucesso', 'dados': dados})

    except Competicao.DoesNotExist:
        return JsonResponse({'status': 'erro', 'message': 'Nenhuma competiÃ§Ã£o ativa no placar.'}, status=404)
    except Exception as e:
        return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)

# --- API PÃBLICA (VOTAÃÃO) ---

@csrf_exempt # API pÃºblica de leitura
def api_dados_votacao(request):
    try:
        competicao_ativa = Competicao.objects.get(ativa_no_placar=True)
        # Retorna apenas as equipes que estÃ£o participando da competiÃ§Ã£o ativa
        equipes = list(competicao_ativa.equipes_participantes.values('id', 'nome'))
        
        # LÃ³gica de disputa (ex: todos contra todos, ou apenas os 2 do placar)
        # Para simplificar, vamos permitir votar em qualquer equipe da competiÃ§Ã£o
        disputas = [{
            'id_competicao': competicao_ativa.id,
            'nome_competicao': competicao_ativa.nome,
            'equipes': equipes
        }]

        return JsonResponse({'status': 'sucesso', 'disputas': disputas})
    except Competicao.DoesNotExist:
        return JsonResponse({'status': 'erro', 'message': 'Nenhuma competiÃ§Ã£o ativa para votaÃ§Ã£o.'}, status=404)
    except Exception as e:
        return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)

@csrf_exempt # API pÃºblica de escrita
def api_registrar_voto(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            competicao_id = data.get('competicao_id')
            equipe_id = data.get('equipe_id')

            if not competicao_id or not equipe_id:
                return JsonResponse({'status': 'erro', 'message': 'Dados incompletos.'}, status=400)

            # Verifica se a competiÃ§Ã£o e equipe existem e estÃ£o ativas
            competicao = get_object_or_404(Competicao, id=competicao_id, ativa_no_placar=True)
            equipe = get_object_or_404(Equipe, id=equipe_id)

            # Verifica se a equipe estÃ¡ realmente participando desta competiÃ§Ã£o
            if not competicao.equipes_participantes.filter(id=equipe_id).exists():
                return JsonResponse({'status': 'erro', 'message': 'Equipe nÃ£o participa desta competiÃ§Ã£o.'}, status=403)

            # Cria o voto
            VotoPublico.objects.create(competicao=competicao, equipe=equipe)
            
            return JsonResponse({'status': 'sucesso', 'message': f'Voto para {equipe.nome} registrado!'})

        except Competicao.DoesNotExist:
            return JsonResponse({'status': 'erro', 'message': 'CompetiÃ§Ã£o nÃ£o estÃ¡ ativa para votos.'}, status=404)
        except Equipe.DoesNotExist:
            return JsonResponse({'status': 'erro', 'message': 'Equipe nÃ£o encontrada.'}, status=404)
        except Exception as e:
            return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)
    
    return JsonResponse({'status': 'erro', 'message': 'MÃ©todo nÃ£o permitido'}, status=405)


# --- VIEWS DE CRUD InstituiÃ§Ã£o (Fase 1) ---
@login_required(login_url='core:login')
@ensure_csrf_cookie
def view_gerenciar_instituicoes(request):
    lista_de_instituicoes = Instituicao.objects.all().order_by('nome')
    context = {'instituicoes': lista_de_instituicoes}
    return render(request, 'instituicoes.html', context)

@login_required(login_url='core:login')
def instituicao_criar(request):
    if request.method == 'POST':
        nome = request.POST.get('nome')
        tipo = request.POST.get('tipo')
        endereco = request.POST.get('endereco')
        
        if not nome:
            messages.error(request, 'Erro: Nome da instituiÃ§Ã£o Ã© obrigatÃ³rio.')
            return redirect('core:gerenciar_instituicoes')
            
        try:
            nova_inst = Instituicao.objects.create(nome=nome, tipo=tipo, endereco=endereco)
            messages.success(request, f'InstituiÃ§Ã£o "{nova_inst.nome}" criada com sucesso!')
            return redirect('core:gerenciar_instituicoes')
        except Exception as e:
            messages.error(request, f'Erro ao criar instituiÃ§Ã£o: {e}')
            return redirect('core:gerenciar_instituicoes')
    return redirect('core:gerenciar_instituicoes')

@login_required(login_url='core:login')
def instituicao_detalhes(request, inst_id):
    try:
        inst = get_object_or_404(Instituicao, id=inst_id)
        data = {
            'id': inst.id,
            'nome': inst.nome,
            'tipo': inst.tipo,
            'endereco': inst.endereco,
            'cidade': inst.cidade,
            'estado': inst.estado
        }
        return JsonResponse({'status': 'sucesso', 'instituicao': data})
    except Exception as e:
        return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)

@login_required(login_url='core:login')
def instituicao_editar(request, inst_id):
    if request.method == 'POST':
        try:
            inst = get_object_or_404(Instituicao, id=inst_id)
            nome = request.POST.get('nome')
            tipo = request.POST.get('tipo')
            endereco = request.POST.get('endereco')
            
            if not nome:
                 messages.error(request, 'Erro: Nome da instituiÃ§Ã£o Ã© obrigatÃ³rio.')
                 return redirect('core:gerenciar_instituicoes')

            inst.nome = nome
            inst.tipo = tipo
            inst.endereco = endereco
            inst.save()
            
            messages.success(request, f'InstituiÃ§Ã£o "{inst.nome}" atualizada com sucesso!')
            return redirect('core:gerenciar_instituicoes')
        except Exception as e:
            messages.error(request, f'Erro ao editar instituiÃ§Ã£o: {e}')
            return redirect('core:gerenciar_instituicoes')
    return redirect('core:gerenciar_instituicoes')

@login_required(login_url='core:login')
def instituicao_deletar(request, inst_id):
    if request.method == 'POST':
        try:
            inst = get_object_or_404(Instituicao, id=inst_id)
            nome_inst = inst.nome
            if inst.equipes.exists():
                 messages.error(request, f'Erro: A instituiÃ§Ã£o "{inst.nome}" possui equipes vinculadas.')
                 return redirect('core:gerenciar_instituicoes')
            
            inst.delete()
            messages.success(request, f'InstituiÃ§Ã£o "{nome_inst}" excluÃ­da com sucesso!')
            return redirect('core:gerenciar_instituicoes')
        except Exception as e:
            messages.error(request, f'Erro ao deletar instituiÃ§Ã£o: {e}')
            return redirect('core:gerenciar_instituicoes')
    return redirect('core:gerenciar_instituicoes')

# --- VIEWS DE CHAVES (Fase 2) ---
@login_required(login_url='core:login')
@ensure_csrf_cookie
def view_gerenciar_chaves(request, comp_id):
    competicao = get_object_or_404(Competicao, id=comp_id)
    return render(request, 'chaves.html', {'competicao': competicao})

@login_required(login_url='core:login')
def competicao_gerar_chaves(request, comp_id):
    if request.method == 'POST':
        try:
            from .services.brackets import gerar_chaves
            competicao = get_object_or_404(Competicao, id=comp_id)
            
            # Verificar se tem equipes
            if not competicao.equipes_participantes.exists():
                messages.error(request, 'Erro: A competiÃ§Ã£o nÃ£o possui equipes participantes.')
                return redirect('core:gerenciar_chaves', comp_id=comp_id)
                
            resultado = gerar_chaves(competicao)
            
            if 'error' in resultado:
                messages.error(request, f"Erro ao gerar chaves: {resultado['error']}")
            else:
                messages.success(request, 'Chaves geradas com sucesso!')
                
            return redirect('core:gerenciar_chaves', comp_id=comp_id)
        except Exception as e:
            messages.error(request, f'Erro interno: {e}')
            return redirect('core:gerenciar_chaves', comp_id=comp_id)
    return redirect('core:gerenciar_chaves', comp_id=comp_id)

@login_required(login_url='core:login')
def api_chaves_detalhes(request, comp_id):
    try:
        competicao = get_object_or_404(Competicao, id=comp_id)
        partidas = Partida.objects.filter(competicao=competicao).select_related('equipe_a', 'equipe_b', 'vencedor').prefetch_related('penalidades', 'penalidades__equipe').order_by('rodada', 'numero_partida')
        
        matches_data = []
        for p in partidas:
            matches_data.append({
                'id': p.id,
                'rodada': p.rodada,
                'numero': p.numero_partida,
                'status': p.status,
                'equipe_a': {'id': p.equipe_a.id, 'nome': p.equipe_a.nome} if p.equipe_a else None,
                'equipe_b': {'id': p.equipe_b.id, 'nome': p.equipe_b.nome} if p.equipe_b else None,
                'vencedor_id': p.vencedor.id if p.vencedor else None,
                'detalhes_resultado': p.detalhes_resultado,
                'penalidades': [{
                    'id': pen.id,
                    'tipo': pen.get_tipo_display(),
                    'equipe_nome': pen.equipe.nome,
                    'valor': pen.valor_pontos,
                    'motivo': pen.motivo
                } for pen in p.penalidades.all()]
            })
            
        return JsonResponse({'status': 'sucesso', 'matches': matches_data})
    except Exception as e:
        return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)

# --- API FINALIZAÇÃO PARTIDA E PENALIDADES (Fase 2 - Frontend) ---

@login_required(login_url='core:login')
@csrf_exempt
def api_partida_resultado(request, partida_id):
    if request.method != 'POST':
        return JsonResponse({'status': 'erro', 'message': 'Método não permitido'}, status=405)
    
    try:
        partida = get_object_or_404(Partida, id=partida_id)
        data = json.loads(request.body)
        
        vencedor_id = data.get('vencedor_id')
        status = data.get('status', 'finalizada')
        detalhes = data.get('detalhes_resultado', '') # JSON string ou texto
        
        # Atualizar partida atual
        if vencedor_id:
            vencedor = get_object_or_404(Equipe, id=vencedor_id)
            partida.vencedor = vencedor
        else:
            partida.vencedor = None
            
        partida.status = status
        partida.detalhes_resultado = detalhes
        partida.finalizada_em = timezone.now() if status == 'finalizada' else None
        partida.save()
        
        # Lógica de Avanço (Bracket)
        if partida.vencedor and partida.proxima_partida:
            proxima = partida.proxima_partida
            # Identificar slot (A ou B)
            # Regra: Ordenar partidas de origem pelo numero_partida. 
            # Menor -> A, Maior -> B
            feeders = proxima.partidas_origem.all().order_by('numero_partida')
            
            if len(feeders) >= 1 and feeders[0] == partida:
                proxima.equipe_a = partida.vencedor
            elif len(feeders) >= 2 and feeders[1] == partida:
                proxima.equipe_b = partida.vencedor
            # Fallback se só tiver 1 feeder (ex: algum bye estranho) ou lógica falhar
            elif not proxima.equipe_a:
                proxima.equipe_a = partida.vencedor
            elif not proxima.equipe_b:
                proxima.equipe_b = partida.vencedor
                
            proxima.save()
            
        return JsonResponse({'status': 'sucesso', 'message': 'Resultado salvo com sucesso'})
        
    except Exception as e:
        return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)

@login_required(login_url='core:login')
@csrf_exempt
def api_partida_penalidade(request, partida_id):
    if request.method != 'POST':
        return JsonResponse({'status': 'erro', 'message': 'Método não permitido'}, status=405)
        
    try:
        partida = get_object_or_404(Partida, id=partida_id)
        data = json.loads(request.body)
        
        equipe_id = data.get('equipe_id')
        tipo = data.get('tipo', 'advertencia')
        motivo = data.get('motivo', '')
        valor = data.get('valor_pontos', 0)
        
        if not equipe_id:
             return JsonResponse({'status': 'erro', 'message': 'Equipe não informada'}, status=400)
             
        equipe = get_object_or_404(Equipe, id=equipe_id)
        
        Penalidade.objects.create(
            competicao=partida.competicao,
            partida=partida,
            equipe=equipe,
            tipo=tipo,
            motivo=motivo,
            valor_pontos=valor
        )
        
        return JsonResponse({'status': 'sucesso', 'message': 'Penalidade registrada'})
        
    except Exception as e:
        return JsonResponse({'status': 'erro', 'message': str(e)}, status=500)


# --- VIEWS MOCKS PARA MANUAL (RFs) ---

@login_required(login_url='core:login')
def view_mock_inspecao(request):
    return render(request, 'mocks/inspecao.html')

@login_required(login_url='core:login')
def view_mock_desafios(request):
    return render(request, 'mocks/desafios.html')

@login_required(login_url='core:login')
def view_mock_streaming(request):
    return render(request, 'mocks/streaming.html')

@login_required(login_url='core:login')
def view_mock_palpites(request):
    return render(request, 'mocks/palpites.html')

@login_required(login_url='core:login')
def view_mock_certificados(request):
    return render(request, 'mocks/certificados.html')

@login_required(login_url='core:login')
def view_mock_patrocinadores(request):
    return render(request, 'mocks/patrocinadores.html')

@login_required(login_url='core:login')
def view_mock_marketplace(request):
    return render(request, 'mocks/marketplace.html')

@login_required(login_url='core:login')
def view_mock_relatorios(request):
    return render(request, 'relatorios.html')

@login_required(login_url='core:login')
def view_mock_radar(request):
    return render(request, 'radar_chart.html')

# --- NOVAS VIEWS PÚBLICAS PARA TEMPLATES ---

def view_marketplace(request):
    return render(request, 'marketplace.html')

def view_palpites(request):
    return render(request, 'palpites.html')

def view_desafios(request):
    return render(request, 'desafios.html')

def view_relatorios(request):
    return render(request, 'relatorios.html')

def view_mapa(request):
    return render(request, 'mapa.html')

def view_radar_chart(request):
    return render(request, 'radar_chart.html')

@login_required(login_url='core:login')
def view_sumula(request, partida_id):
    partida = get_object_or_404(Partida, id=partida_id)
    return render(request, 'sumula.html', {'partida': partida})
