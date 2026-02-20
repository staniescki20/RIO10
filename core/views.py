from django.contrib.auth import login, logout
from django.contrib import messages
from .forms import CustomAuthenticationForm, CadastroForm, ComplementoAtletaForm, ComplementoTreinadorForm, ComplementoClubeForm, EdicaoCadastroForm, TreinoAtletaForm, JogoAtletaForm
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Perfil, Atleta, Treinador, Clube, ResetToken, Jogo, Treino, SolicitacaoEdicaoCadastro, DadosReais_Jogo
from django.db.models import Q
from functools import reduce
from . import forms
from operator import or_
from datetime import datetime
from datetime import date
from django.db import IntegrityError
from django.http import JsonResponse
from django.core.mail import send_mail
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.contrib.auth import get_user_model
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordResetForm, SetPasswordForm, PasswordChangeForm
from django.template.loader import render_to_string
import json
from django.db.models import Count, Avg, Sum
from datetime import timedelta
import re
from urllib.parse import quote
from django.conf import settings
from django.utils import timezone
from decimal import Decimal
import logging
import csv
from django.http import HttpResponse

# View que renderiza a página inicial do sistema.
def index(request):
    return render(request, 'index.html')

# View que renderiza a página de cadastro do sistema, com seus condicionais para validar se foi cadastrado com sucesso ou não, tendo também sido configurado as questões de redirecionamento para a página de login e de cadastro.
def cadastro(request):
    if request.method == 'POST':
        form = CadastroForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                user = form.save(commit=False)
                user.username = form.cleaned_data['email']
                user.save()

                perfil = user.perfil
                perfil.tipo_cadastro = form.cleaned_data['tipo_cadastro']
                perfil.foto_perfil = form.cleaned_data['foto_perfil']
                perfil.save()

                messages.success(request, 'Cadastro realizado com sucesso!')
                return redirect('login')
            except IntegrityError as e:
                if 'auth_user.username' in str(e):
                    messages.error(request, 'E-mail já cadastrado. Por favor, insira outro endereço.')
                else:
                    messages.error(request, 'Erro ao processar o cadastro. Por favor, tente novamente.')
        else:
            if 'password2' in form.errors:
                messages.error(request, 'Revise os campos da senha.')
    else:
        form = CadastroForm()

    return render(request, 'cadastro.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, 'Login realizado com sucesso!')
            return redirect('minha_area')
        else:
            messages.error(request, 'Erro ao fazer login. Verifique suas credenciais.')
            if 'success' in request.POST:
                return redirect('success')
            else:
                return redirect('error')
    else:
        form = CustomAuthenticationForm()
    
    return render(request, 'login.html', {'form': form})

def calcular_idade(data_nascimento):
    # Calcule a idade a partir da data de nascimento
    hoje = datetime.now()
    return hoje.year - data_nascimento.year - ((hoje.month, hoje.day) < (data_nascimento.month, data_nascimento.day))

@login_required
def minha_area(request):
    perfil = request.user.perfil
    tem_complemento = False
    complemento_info = None
    idade = None
    historico_atleta = None  
    atleta = None  
    clube = None 

    if perfil.tipo_cadastro == 'atleta' and hasattr(perfil, 'atleta_profile'):
        tem_complemento = True
        complemento_info = perfil.atleta_profile
        idade = calcular_idade(complemento_info.data_nascimento)

        # Adicione o histórico do atleta à variável contexto
        historico_atleta = complemento_info.historicos.all()

        # Atualize a variável atleta
        atleta = complemento_info

        # Processar e formatar a característica
        caracteristicas_raw = complemento_info.caracteristica
        # Substituir underscores por espaços
        caracteristicas_raw = caracteristicas_raw.replace('_', ' ')
        # Converter a string para lista usando JSON
        caracteristicas_list = json.loads(caracteristicas_raw.replace("'", "\""))
        # Capitalizar cada item na lista
        caracteristicas_str = ", ".join([item.title() for item in caracteristicas_list])
        # Atualizar a variável complemento_info.caracteristica
        complemento_info.caracteristica = caracteristicas_str

        # Processar e formatar a posição
        posicoes_raw = complemento_info.posicao
        # Substituir underscores por espaços e capitalizar cada palavra
        posicoes_formatadas = posicoes_raw.replace('_', ' ')
        # Adicionar letra maiuscula a cada palavra
        posicoes_formatadas = posicoes_formatadas.title()
        # Atualizar a variável complemento_info.posicao
        complemento_info.posicao = posicoes_formatadas
        # Agora você pode adicionar um print para verificar a posição após a atualização
        print(f'Posição final: {complemento_info.posicao}')

    
        # Calcular KPIs de Treinos
        complemento_info.treinos_count = Treino.objects.filter(atleta=complemento_info).count()
        complemento_info.total_tempo_treinado = complemento_info.treino.aggregate(Sum('tempo'))['tempo__sum']
        # Calcular a média de tempo treinado em horas, minutos e segundos
        if complemento_info.treinos_count > 0:
            total_seconds = complemento_info.total_tempo_treinado.total_seconds()
            total_seconds_rounded = round(total_seconds / complemento_info.treinos_count)
            complemento_info.media_tempo_treinado = timedelta(seconds=total_seconds_rounded)
        else:
            complemento_info.media_tempo_treinado = timedelta(0)
            
        # Calcular o principal fundamento treinado
        fundamentos_raw = Treino.objects.filter(atleta=complemento_info).values_list('fundamento', flat=True)
        fundamentos_list = [re.split(r',\s*|\s+', fundamento) for fundamento in fundamentos_raw]
        flattened_fundamentos = [item.lower() for sublist in fundamentos_list for item in sublist if item]
        # Mapeamento dos valores brutos para os valores formatados
        fundamento_mapping = {
            'drible': 'Drible',
            'passe': 'Passe',
            'chute': 'Chute',
            'cabeceio': 'Cabeceio',
            'controle_bola': 'Controle de bola',
            'marcacao': 'Marcação',
            'posicionamento_tatico': 'Posicionamento tático',
            'condicionamento': 'Condicionamento físico',
            'jogada_ensaiada': 'Jogada Ensaiada',
            'bola_parada': 'Bola Parada',
        }
        formatted_fundamentos = [fundamento_mapping.get(item, item) for item in flattened_fundamentos]
        if formatted_fundamentos:
            complemento_info.principal_fundamento_treinado = max(set(formatted_fundamentos), key=formatted_fundamentos.count)
        else:
            complemento_info.principal_fundamento_treinado = None  # Ou outro valor padrão desejado


        # Calcular KPIs de Jogos
        complemento_info.partidas_count = Jogo.objects.filter(atleta=complemento_info).count() 
        complemento_info.media_minutagem = complemento_info.jogo.aggregate(Avg('minutagem'))['minutagem__avg']
        complemento_info.media_gols_por_jogo = complemento_info.jogo.aggregate(Avg('gols'))['gols__avg']
        complemento_info.media_assistencias_por_jogo = complemento_info.jogo.aggregate(Avg('assistencias'))['assistencias__avg']
        complemento_info.media_cartoes_amarelos_por_jogo = complemento_info.jogo.aggregate(Avg('cartao_amarelo'))['cartao_amarelo__avg']
        complemento_info.media_cartoes_vermelhos_por_jogo = complemento_info.jogo.aggregate(Avg('cartao_vermelho'))['cartao_vermelho__avg']
        complemento_info.principal_fundamento_treinado = complemento_info.principal_fundamento_treinado if complemento_info.principal_fundamento_treinado else None

        # Verificar e corrigir valores None nas médias
        if complemento_info.media_minutagem is None:
            complemento_info.media_minutagem = 0
        if complemento_info.media_gols_por_jogo is None:
            complemento_info.media_gols_por_jogo = 0
        if complemento_info.media_assistencias_por_jogo is None:
            complemento_info.media_assistencias_por_jogo = 0
        if complemento_info.media_cartoes_amarelos_por_jogo is None:
            complemento_info.media_cartoes_amarelos_por_jogo = 0
        if complemento_info.media_cartoes_vermelhos_por_jogo is None:
            complemento_info.media_cartoes_vermelhos_por_jogo = 0

    # Adicionar KPIs da resultado_pesquisa
    dados_jogo = DadosReais_Jogo.objects.filter(atleta=complemento_info)
    if dados_jogo.exists():
        primeiro_registro = dados_jogo.first()
        complemento_info.partidas_count += primeiro_registro.Total_partidas
        complemento_info.media_minutagem += round(primeiro_registro.Total_minutagem / primeiro_registro.Total_partidas, 2) if primeiro_registro.Total_partidas > 0 else 0
        complemento_info.media_gols_por_jogo += primeiro_registro.Total_gols / primeiro_registro.Total_partidas if primeiro_registro.Total_partidas > 0 else 0
        complemento_info.media_assistencias_por_jogo += primeiro_registro.Total_assistencias / primeiro_registro.Total_partidas if primeiro_registro.Total_partidas > 0 else 0
        complemento_info.media_cartoes_amarelos_por_jogo += primeiro_registro.Total_cartao_amarelo / primeiro_registro.Total_partidas if primeiro_registro.Total_partidas > 0 else 0
        complemento_info.media_cartoes_vermelhos_por_jogo += primeiro_registro.Total_cartao_vermelho / primeiro_registro.Total_partidas if primeiro_registro.Total_partidas >= 0 else 0

        
    elif perfil.tipo_cadastro == 'treinador' and hasattr(perfil, 'treinador_profile'):
        tem_complemento = True
        complemento_info = perfil.treinador_profile
        idade = calcular_idade(complemento_info.data_nascimento)

    elif perfil.tipo_cadastro == 'clube' and hasattr(perfil, 'clube_profile'):
        tem_complemento = True
        complemento_info = perfil.clube_profile
        clube = perfil.clube_profile
        
        # Processar e formatar os campeonatos que disputa
        campeonatos_raw = complemento_info.campeonato_que_disputa
        print(f'Campeonatos brutos: {campeonatos_raw}')
        # Substituir underscores por espaços e capitalizar cada palavra
        campeonatos_formatados = campeonatos_raw.replace('_', ' ')
        # Adicionar letra maiuscula a cada palavra
        campeonatos_formatados = campeonatos_formatados.title()
        # Atualizar a variável complemento_info.campeonato_que_disputa
        complemento_info.campeonato_que_disputa = campeonatos_formatados
        # Buscar os jogadores do clube
    if perfil.tipo_cadastro == 'clube':    
        jogadores = Atleta.objects.filter(clube_atual=clube)
    else:
        jogadores = None
    return render(request, 'minha_area.html',
                  {'tem_complemento': tem_complemento, 'complemento_info': complemento_info, 'perfil': perfil,
                   'idade': idade, 'historico_atleta': historico_atleta, 'atleta': atleta, 'jogadores': jogadores})

# View que é responsável pelo logout no sistema, e redireciona para a index/home.
@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'Logout realizado com sucesso!')
    return redirect('index')

@login_required
def complemento_cadastro(request):
    perfil = request.user.perfil

    if request.method == 'POST':
        if perfil.tipo_cadastro == 'atleta':
            form = ComplementoAtletaForm(request.POST)
        elif perfil.tipo_cadastro == 'treinador':
            form = ComplementoTreinadorForm(request.POST)
        elif perfil.tipo_cadastro == 'clube':
            form = ComplementoClubeForm(request.POST)
        else:
            form = None

        if form and form.is_valid():
            print("Formulário válido. Salvando...")
            novo_objeto = form.save(user=request.user)
            tipo_cadastro = {
                'atleta': 'Atleta',
                'treinador': 'Treinador',
                'clube': 'Clube',
            }.get(perfil.tipo_cadastro, 'Usuário')

            messages.success(request, f'Cadastro de {tipo_cadastro} realizado com sucesso!')
            return redirect('minha_area')
        else:
            print("Formulário inválido. Erros:")
            print(form.errors)
    else:
        if perfil.tipo_cadastro == 'atleta':
            form = ComplementoAtletaForm()
        elif perfil.tipo_cadastro == 'treinador':
            form = ComplementoTreinadorForm()
        elif perfil.tipo_cadastro == 'clube':
            form = ComplementoClubeForm()
        else:
            form = None

    if form:
        return render(request, 'complemento_cadastro.html', {'form': form, 'perfil': perfil.tipo_cadastro})
    else:
        messages.error(request, 'Tipo de cadastro não reconhecido.')
        return redirect('minha_area')
    
# Configurar logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

@login_required
def resultado_pesquisa(request):
    nome = request.GET.get('nome', '')
    nacionalidade = request.GET.get('nacionalidade', '')
    ano_nascimento_min = request.GET.get('ano_nascimento_min', '1900')
    ano_nascimento_max = request.GET.get('ano_nascimento_max', '2024')
    altura_min = request.GET.get('altura_min', '')
    altura_max = request.GET.get('altura_max', '')
    peso_min = request.GET.get('peso_min', '')
    peso_max = request.GET.get('peso_max', '')
    posicao = request.GET.get('posicao', '')
    caracteristica = request.GET.get('caracteristica', '')

    logger.debug(f"Dados recebidos: nome={nome}, nacionalidade={nacionalidade}, ano_nascimento_min={ano_nascimento_min}, ano_nascimento_max={ano_nascimento_max}, altura_min={altura_min}, altura_max={altura_max}, peso_min={peso_min}, peso_max={peso_max}, posicao={posicao}, caracteristica={caracteristica}")

    condicoes_atletas = []
    if nome:
        condicoes_atletas.append(Q(perfil__user__first_name__icontains=nome) | Q(perfil__user__last_name__icontains=nome))
    if nacionalidade:
        condicoes_atletas.append(Q(nacionalidade__icontains=nacionalidade))
    if ano_nascimento_min or ano_nascimento_max:
        try:
            ano_min = date(int(ano_nascimento_min), 1, 1)
            ano_max = date(int(ano_nascimento_max), 12, 31)
            condicoes_atletas.append(Q(data_nascimento__gte=ano_min) & Q(data_nascimento__lte=ano_max))
        except ValueError:
            logger.error(f"Erro ao converter anos de nascimento: {ano_nascimento_min} - {ano_nascimento_max}")
    if altura_min:
        try:
            altura_min_decimal = Decimal(altura_min) / 100  # Convertendo para metros
            condicoes_atletas.append(Q(altura__gte=altura_min_decimal))
        except Decimal.InvalidOperation:
            logger.error(f"Erro ao converter altura_min: {altura_min}")
    if altura_max:
        try:
            altura_max_decimal = Decimal(altura_max) / 100  # Convertendo para metros
            condicoes_atletas.append(Q(altura__lte=altura_max_decimal))
        except Decimal.InvalidOperation:
            logger.error(f"Erro ao converter altura_max: {altura_max}")
    if peso_min:
        try:
            peso_min_decimal = Decimal(peso_min)
            condicoes_atletas.append(Q(peso__gte=peso_min_decimal))
        except Decimal.InvalidOperation:
            logger.error(f"Erro ao converter peso_min: {peso_min}")
    if peso_max:
        try:
            peso_max_decimal = Decimal(peso_max)
            condicoes_atletas.append(Q(peso__lte=peso_max_decimal))
        except Decimal.InvalidOperation:
            logger.error(f"Erro ao converter peso_max: {peso_max}")
    if posicao:
        condicoes_atletas.append(Q(posicao__icontains=posicao))
    if caracteristica:
        condicoes_atletas.append(Q(caracteristica__icontains=caracteristica))

    logger.debug(f"Condições geradas: {condicoes_atletas}")

    # Combine as condições usando operador AND
    if condicoes_atletas:
        resultados_atletas = Atleta.objects.filter(reduce(lambda x, y: x & y, condicoes_atletas))
        logger.debug(f"Consulta gerada: {resultados_atletas.query}")
    else:
        resultados_atletas = Atleta.objects.all()
        logger.debug("Nenhuma condição, retornando todos os atletas.")

    # Junte todos os resultados
    resultados_totais = list(resultados_atletas)
    logger.debug(f"Total de resultados: {len(resultados_totais)}")

    # Processamento adicional de resultados
    for resultado in resultados_totais:
        if resultado.perfil.tipo_cadastro == 'atleta':
            dados_jogo = Jogo.objects.filter(atleta=resultado)
            if dados_jogo.exists():
                primeiro_registro = dados_jogo.first()
                resultado.partidas_count = dados_jogo.count()
                resultado.media_minutagem = dados_jogo.aggregate(Avg('minutagem'))['minutagem__avg'] or 0
                resultado.media_gols_por_jogo = dados_jogo.aggregate(Avg('gols'))['gols__avg'] or 0
                resultado.media_assistencias_por_jogo = dados_jogo.aggregate(Avg('assistencias'))['assistencias__avg'] or 0
                resultado.media_cartoes_amarelos_por_jogo = dados_jogo.aggregate(Avg('cartao_amarelo'))['cartao_amarelo__avg'] or 0
                resultado.media_cartoes_vermelhos_por_jogo = dados_jogo.aggregate(Avg('cartao_vermelho'))['cartao_vermelho__avg'] or 0
            else:
                resultado.partidas_count = 0
                resultado.media_minutagem = 0
                resultado.media_gols_por_jogo = 0
                resultado.media_assistencias_por_jogo = 0
                resultado.media_cartoes_amarelos_por_jogo = 0
                resultado.media_cartoes_vermelhos_por_jogo = 0

    # Obter as opções para os campos de seleção
    posicoes = [('atacante', 'Atacante'), ('meio_campo', 'Meio-Campo'), ('defensor', 'Defensor'), ('goleiro', 'Goleiro'), 
                ('volante', 'Volante'), ('zagueiro', 'Zagueiro'), ('meia', 'Meia'), ('meia_atacante', 'Meia-Atacante'), 
                ('centroavante', 'Centroavante'), ('ponta_esquerda', 'Ponta-Esquerda'), ('ponta_direita', 'Ponta-Direita'), 
                ('meia_esquerda', 'Meia-Esquerda'), ('meia_direita', 'Meia-Direita'), ('segundo_volante', 'Segundo-Volante'), 
                ('segundo_atacante', 'Segundo-Atacante'), ('lateral_direito', 'Lateral-Direito'), ('lateral_esquerdo', 'Lateral-Esquerdo')]
    caracteristicas = [('rapido', 'Rápido'), ('driblador', 'Driblador'), ('bom_passe', 'Bom Passe'), ('bom_chute', 'Bom Chute'), 
                       ('bom_jogo_aereo', 'Bom Jogo Aéreo'), ('tatico', 'Tático'), ('forte', 'Forte'), ('resistente', 'Resistente'),
                       ('agil', 'Ágil'), ('habilidoso', 'Habilidoso'), ('defensivo', 'Defensivo'), ('marcador', 'Marcador'), 
                       ('inteligente', 'Inteligente'), ('disciplinado', 'Disciplinado'), ('lider', 'Líder'), ('resiliente', 'Resiliente'), 
                       ('colaborativo', 'Colaborativo'), ('adaptavel', 'Adaptável')]

    return render(request, 'resultado_pesquisa.html', {
        'resultados': resultados_totais,
        'pesquisa_realizada': f"{nome}".title(),
        'perfil': request.user.perfil.tipo_cadastro,
        'current_year': 2024,
        'posicoes': posicoes,
        'caracteristicas': caracteristicas,
        'nome': nome,
        'nacionalidade': nacionalidade,
        'ano_nascimento_min': ano_nascimento_min,
        'ano_nascimento_max': ano_nascimento_max,
        'altura_min': altura_min,
        'altura_max': altura_max, 
        'peso_min': peso_min,
        'peso_max': peso_max,
        'posicao': posicao,
        'caracteristica': caracteristica,
    })

# Configurar logging
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


@login_required
def download_resultados(request):
    nome = request.GET.get('nome', '')
    nacionalidade = request.GET.get('nacionalidade', '')
    ano_nascimento_min = request.GET.get('ano_nascimento_min', '1900')
    ano_nascimento_max = request.GET.get('ano_nascimento_max', '2024')
    altura_min = request.GET.get('altura_min', '')
    altura_max = request.GET.get('altura_max', '')
    peso_min = request.GET.get('peso_min', '')
    peso_max = request.GET.get('peso_max', '')
    posicao = request.GET.get('posicao', '')
    caracteristica = request.GET.get('caracteristica', '')

    condicoes_atletas = []
    if nome:
        condicoes_atletas.append(Q(perfil__user__first_name__icontains=nome) | Q(perfil__user__last_name__icontains=nome))
    if nacionalidade:
        condicoes_atletas.append(Q(nacionalidade__icontains=nacionalidade))
    if ano_nascimento_min or ano_nascimento_max:
        try:
            ano_min = date(int(ano_nascimento_min), 1, 1)
            ano_max = date(int(ano_nascimento_max), 12, 31)
            condicoes_atletas.append(Q(data_nascimento__gte=ano_min) & Q(data_nascimento__lte=ano_max))
        except ValueError:
            logger.error(f"Erro ao converter anos de nascimento: {ano_nascimento_min} - {ano_nascimento_max}")
    if altura_min:
        try:
            altura_min_decimal = Decimal(altura_min) / 100  # Convertendo para metros
            condicoes_atletas.append(Q(altura__gte=altura_min_decimal))
        except Decimal.InvalidOperation:
            logger.error(f"Erro ao converter altura_min: {altura_min}")
    if altura_max:
        try:
            altura_max_decimal = Decimal(altura_max) / 100  # Convertendo para metros
            condicoes_atletas.append(Q(altura__lte=altura_max_decimal))
        except Decimal.InvalidOperation:
            logger.error(f"Erro ao converter altura_max: {altura_max}")
    if peso_min:
        try:
            peso_min_decimal = Decimal(peso_min)
            condicoes_atletas.append(Q(peso__gte=peso_min_decimal))
        except Decimal.InvalidOperation:
            logger.error(f"Erro ao converter peso_min: {peso_min}")
    if peso_max:
        try:
            peso_max_decimal = Decimal(peso_max)
            condicoes_atletas.append(Q(peso__lte=peso_max_decimal))
        except Decimal.InvalidOperation:
            logger.error(f"Erro ao converter peso_max: {peso_max}")
    if posicao:
        condicoes_atletas.append(Q(posicao__icontains=posicao))
    if caracteristica:
        condicoes_atletas.append(Q(caracteristica__icontains=caracteristica))

    if condicoes_atletas:
        resultados_atletas = Atleta.objects.filter(reduce(lambda x, y: x & y, condicoes_atletas))
    else:
        resultados_atletas = Atleta.objects.all()

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="resultados.csv"'

    writer = csv.writer(response)
    writer.writerow(['Nome', 'Partidas Jogadas', 'Média de Minutagem', 'Média de Gols', 'Média de Assistências', 'Média de Cartões Amarelos', 'Média de Cartões Vermelhos'])

    for resultado in resultados_atletas:
        if resultado.perfil.tipo_cadastro == 'atleta':
            dados_jogo = DadosReais_Jogo.objects.filter(atleta=resultado).first()
            if dados_jogo:
                partidas_count = dados_jogo.Total_partidas
                media_minutagem = round(dados_jogo.Total_minutagem / partidas_count, 2) if partidas_count > 0 else 0
                media_gols_por_jogo = round(dados_jogo.Total_gols / partidas_count, 3) if partidas_count > 0 else 0
                media_assistencias_por_jogo = round(dados_jogo.Total_assistencias / partidas_count, 3) if partidas_count > 0 else 0
                media_cartoes_amarelos_por_jogo = round(dados_jogo.Total_cartao_amarelo / partidas_count, 3) if partidas_count > 0 else 0
                media_cartoes_vermelhos_por_jogo = round(dados_jogo.Total_cartao_vermelho / partidas_count, 3) if partidas_count > 0 else 0
            else:
                partidas_count = 0
                media_minutagem = 0
                media_gols_por_jogo = 0
                media_assistencias_por_jogo = 0
                media_cartoes_amarelos_por_jogo = 0
                media_cartoes_vermelhos_por_jogo = 0

            writer.writerow([
                resultado.perfil.user.first_name,
                partidas_count,
                media_minutagem,
                media_gols_por_jogo,
                media_assistencias_por_jogo,
                media_cartoes_amarelos_por_jogo,
                media_cartoes_vermelhos_por_jogo,
            ])

    return response 


@login_required
def perfil_atleta(request, pk):
    perfil = get_object_or_404(Perfil, pk=pk)
    complemento_info = perfil.atleta_profile
    idade = calcular_idade(complemento_info.data_nascimento)

    # Adicione o histórico do atleta à variável contexto
    historico_atleta = complemento_info.historicos.all()
    historico_treino = complemento_info.treino.all()
    historico_jogo = complemento_info.jogo.all()

    # Processar e formatar a característica
    caracteristicas_raw = complemento_info.caracteristica

    # Verificar se a string está no formato JSON válido
    try:
        caracteristicas_list = json.loads(caracteristicas_raw.replace("'", "\""))
        caracteristicas_list = [item.title() for item in caracteristicas_list]  # Capitalizar cada item na lista
    except json.JSONDecodeError:
        caracteristicas_list = []
    # Capitalizar cada item na lista
    caracteristicas_str = ", ".join([item.title() for item in caracteristicas_list])
    # Atualizar a variável complemento_info.caracteristica
    complemento_info.caracteristica = caracteristicas_str

    # Processar e formatar a posição
    posicoes_raw = complemento_info.posicao
    # Substituir underscores por espaços e capitalizar cada palavra
    posicoes_formatadas = posicoes_raw.replace('_', ' ')
    # Adicionar letra maiuscula a cada palavra
    posicoes_formatadas = posicoes_formatadas.title()
    # Atualizar a variável complemento_info.posicao
    complemento_info.posicao = posicoes_formatadas
    # Agora você pode adicionar um print para verificar a posição após a atualização
    print(f'Posição final: {complemento_info.posicao}')

    # Calcular KPIs de Treinos
    complemento_info.treinos_count = Treino.objects.filter(atleta=complemento_info).count()
    complemento_info.total_tempo_treinado = complemento_info.treino.aggregate(Sum('tempo'))['tempo__sum']
    # Calcular a média de tempo treinado em horas, minutos e segundos
    if complemento_info.treinos_count > 0:
        total_seconds = complemento_info.total_tempo_treinado.total_seconds()
        total_seconds_rounded = round(total_seconds / complemento_info.treinos_count)
        complemento_info.media_tempo_treinado = timedelta(seconds=total_seconds_rounded)
    else:
        complemento_info.media_tempo_treinado = timedelta(0)
    
    # Calcular o principal fundamento treinado
    fundamentos_raw = Treino.objects.filter(atleta=complemento_info).values_list('fundamento', flat=True)
    fundamentos_list = [re.split(r',\s*|\s+', fundamento) for fundamento in fundamentos_raw]
    flattened_fundamentos = [item.lower() for sublist in fundamentos_list for item in sublist if item]
    # Mapeamento dos valores brutos para os valores formatados
    fundamento_mapping = {
        'drible': 'Drible',
        'passe': 'Passe',
        'chute': 'Chute',
        'cabeceio': 'Cabeceio',
        'controle_bola': 'Controle de bola',
        'marcacao': 'Marcação',
        'posicionamento_tatico': 'Posicionamento tático',
        'condicionamento': 'Condicionamento físico',
        'jogada_ensaiada': 'Jogada Ensaiada',
        'bola_parada': 'Bola Parada',
    }
    formatted_fundamentos = [fundamento_mapping.get(item, item) for item in flattened_fundamentos]
    if formatted_fundamentos:
        complemento_info.principal_fundamento_treinado = max(set(formatted_fundamentos), key=formatted_fundamentos.count)
    else:
        complemento_info.principal_fundamento_treinado = None  # Ou outro valor padrão desejado

    # Calcular KPIs de Jogos
    complemento_info.partidas_count = Jogo.objects.filter(atleta=complemento_info).count() 
    complemento_info.media_minutagem = Jogo.objects.filter(atleta=complemento_info).aggregate(Avg('minutagem'))['minutagem__avg']
    complemento_info.media_gols_por_jogo = Jogo.objects.filter(atleta=complemento_info).aggregate(Avg('gols'))['gols__avg']
    complemento_info.media_assistencias_por_jogo = Jogo.objects.filter(atleta=complemento_info).aggregate(Avg('assistencias'))['assistencias__avg']
    complemento_info.media_cartoes_amarelos_por_jogo = Jogo.objects.filter(atleta=complemento_info).aggregate(Avg('cartao_amarelo'))['cartao_amarelo__avg']
    complemento_info.media_cartoes_vermelhos_por_jogo = Jogo.objects.filter(atleta=complemento_info).aggregate(Avg('cartao_vermelho'))['cartao_vermelho__avg']
    complemento_info.principal_fundamento_treinado = complemento_info.principal_fundamento_treinado if complemento_info.principal_fundamento_treinado else None

    # Verificar e corrigir valores None nas médias
    if complemento_info.media_minutagem is None:
        complemento_info.media_minutagem = 0
    if complemento_info.media_gols_por_jogo is None:
        complemento_info.media_gols_por_jogo = 0
    if complemento_info.media_assistencias_por_jogo is None:
        complemento_info.media_assistencias_por_jogo = 0
    if complemento_info.media_cartoes_amarelos_por_jogo is None:
        complemento_info.media_cartoes_amarelos_por_jogo = 0
    if complemento_info.media_cartoes_vermelhos_por_jogo is None:
        complemento_info.media_cartoes_vermelhos_por_jogo = 0

    # Adicionar KPIs da resultado_pesquisa
    dados_jogo = DadosReais_Jogo.objects.filter(atleta=complemento_info)
    if dados_jogo.exists():
        primeiro_registro = dados_jogo.first()
        complemento_info.partidas_count += primeiro_registro.Total_partidas
        complemento_info.media_minutagem += round(primeiro_registro.Total_minutagem / primeiro_registro.Total_partidas, 2) if primeiro_registro.Total_partidas > 0 else 0
        complemento_info.media_gols_por_jogo += primeiro_registro.Total_gols / primeiro_registro.Total_partidas if primeiro_registro.Total_partidas > 0 else 0
        complemento_info.media_assistencias_por_jogo += primeiro_registro.Total_assistencias / primeiro_registro.Total_partidas if primeiro_registro.Total_partidas > 0 else 0
        complemento_info.media_cartoes_amarelos_por_jogo += primeiro_registro.Total_cartao_amarelo / primeiro_registro.Total_partidas if primeiro_registro.Total_partidas > 0 else 0
        complemento_info.media_cartoes_vermelhos_por_jogo += primeiro_registro.Total_cartao_vermelho / primeiro_registro.Total_partidas if primeiro_registro.Total_partidas >= 0 else 0

    contexto = {
        'user': complemento_info.perfil.user,
        'perfil': complemento_info,
        'foto_perfil': complemento_info.perfil.foto_perfil,
        'idade': idade,
        'historico_atleta': historico_atleta,
        'historico_treino': historico_treino,
        'historico_jogo': historico_jogo,
        'treinos_count': complemento_info.treinos_count,
        'total_tempo_treinado': complemento_info.total_tempo_treinado,
        'media_tempo_treinado': complemento_info.media_tempo_treinado,
        'principal_fundamento_treinado': complemento_info.principal_fundamento_treinado,
        'partidas_count': complemento_info.partidas_count,
        'media_minutagem': complemento_info.media_minutagem,
        'media_gols_por_jogo': complemento_info.media_gols_por_jogo,
        'media_assistencias_por_jogo': complemento_info.media_assistencias_por_jogo,
        'media_cartoes_amarelos_por_jogo': complemento_info.media_cartoes_amarelos_por_jogo,
        'media_cartoes_vermelhos_por_jogo': complemento_info.media_cartoes_vermelhos_por_jogo,
    }

    return render(request, 'perfil_atleta.html', contexto)


# View que é responsável por renderizar o perfil do treinador, sendo que é possível ver as informações complementares do perfil, e também é possível ver o perfil do usuário associado.
@login_required
def perfil_treinador(request, pk):
    perfil = get_object_or_404(Perfil, pk=pk)
    treinador = perfil.treinador_profile  # Obtém o perfil do treinador associado
    return render(request, 'perfil_treinador.html', {'user': treinador.perfil.user, 'perfil': treinador, 'foto_perfil': treinador.perfil.foto_perfil})

#View que é responsável por renderizar o perfil do clube, sendo que é possível ver as informações complementares do perfil, e também é possível ver o perfil do usuário associado.
@login_required
def perfil_clube(request, pk):
    perfil = get_object_or_404(Perfil, pk=pk)
    clube = perfil.clube_profile
    complemento_info = perfil.clube_profile

    # Processar e formatar os campeonatos que disputa
    campeonatos_raw = complemento_info.campeonato_que_disputa
    print(f'Campeonatos brutos: {campeonatos_raw}')

    # Substituir underscores por espaços e capitalizar cada palavra
    campeonatos_formatados = campeonatos_raw.replace('_', ' ')
    
    # Adicionar letra maiúscula a cada palavra
    campeonatos_formatados = campeonatos_formatados.title()
    
    # Atualizar a variável complemento_info.campeonato_que_disputa
    complemento_info.campeonato_que_disputa = campeonatos_formatados

    # Buscar os jogadores do clube
    jogadores = Atleta.objects.filter(clube_atual=clube)

    # Processar e formatar a posição para cada jogador
    for jogador in jogadores:
        # Substituir underscores por espaços e capitalizar cada palavra
        posicoes_raw = jogador.posicao
        posicoes_formatadas = posicoes_raw.replace('_', ' ')
        
        # Adicionar letra maiúscula a cada palavra
        posicoes_formatadas = posicoes_formatadas.title()
        
        # Atualizar a variável jogador.posicao
        jogador.posicao = posicoes_formatadas


    return render(request, 'perfil_clube.html', {'user': clube.perfil.user, 'perfil': clube, 'foto_perfil': clube.perfil.foto_perfil, 'jogadores': jogadores})

@login_required
def pesquisa_dinamica_view(request):
    return render(request, 'pesquisa_dinamica.html')

@login_required
def upload_profile_picture(request):
    if request.method == 'POST' and request.FILES.get('image'):
        image = request.FILES['image']
        request.user.perfil.foto_perfil = image
        request.user.perfil.save()
        return JsonResponse({'success': True, 'image_url': request.user.perfil.foto_perfil.url})
    return JsonResponse({'success': False})

def reset_password_view(request):
    if request.method == 'POST':
        email = request.POST.get('emailReset')

        # Use a classe PasswordResetForm de django.contrib.auth.forms
        form = PasswordResetForm({'email': email})

        if form.is_valid():
            # Obtenha o usuário associado ao e-mail fornecido
            users = User.objects.filter(email__iexact=form.cleaned_data['email'])
            if users.exists():
                user = users[0]

                # Corrija a linha de codificação para evitar o erro 'str' object has no attribute 'decode'
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                token = default_token_generator.make_token(user)

                subject = 'Redefinição de Senha'
                message = render_to_string('core/password_reset_email_custom.txt', {
                    'user': user,
                    'uidb64': uid,
                    'token': token,
                    'protocol': 'http',  # Altere para 'https' se estiver usando HTTPS
                    'domain': request.META.get('HTTP_HOST', 'localhost'),  # Usando 'localhost' como padrão se 'HTTP_HOST' não estiver definido
                })
                send_mail(
                    subject,
                    message,
                    'rio10devs@outlook.com.br',  # Substitua pelo seu endereço de e-mail
                    [email],
                    fail_silently=False,
                )

                messages.success(request, 'Um e-mail de redefinição de senha foi enviado.')
                return redirect('index')  # Redireciona para a página inicial ou outra página desejada após o envio do e-mail.
            else:
                messages.error(request, 'O e-mail fornecido não está registrado.')
                return redirect('reset_password')  # Redireciona de volta para a página de redefinição de senha

    return render(request, 'reset_password.html')

def reset_password_confirm(request, uidb64, token):
    UserModel = get_user_model()

    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = UserModel._default_manager.get(pk=uid)
    except (TypeError, ValueError, OverflowError, UserModel.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                reset_token, created = ResetToken.objects.get_or_create(user=user)
                reset_token.token = token
                reset_token.save()

                update_session_auth_hash(request, user)
                messages.success(request, 'Senha redefinida com sucesso. Faça login com sua nova senha.')
                return redirect('login')
            else:
                messages.error(request, 'Erro ao redefinir a senha. Certifique-se de preencher corretamente os campos.')
        else:
            form = SetPasswordForm(user)

        return render(request, 'reset_password_confirm.html', {'form': form, 'uidb64': uidb64, 'token': token})
    else:
        messages.error(request, 'Link de redefinição de senha inválido ou expirado.')
        return redirect('index')  # Ou outra página desejada após falha na confirmação
    
@login_required
def jogo_view(request):
    if request.method == 'POST':
        form = JogoAtletaForm(request.POST)
        if form.is_valid():
            # Certifique-se de que o usuário está autenticado
            if request.user.is_authenticated:
                # Converta o SimpleLazyObject (LazyUser) para um User
                user_instance = get_user_model().objects.get(pk=request.user.pk)
                
                # Obtenha ou crie a instância de Atleta associada ao usuário
                atleta_instance, created = Atleta.objects.get_or_create(perfil__user=user_instance)
                
                # O restante do código permanece o mesmo
                if atleta_instance:
                    form.save(atleta=atleta_instance)
                    messages.success(request, 'Jogo cadastrado com sucesso!')
                    return redirect('minha_area')  # Substitua 'minha_area' pela sua view principal
                else:
                    messages.error(request, 'Erro ao obter/criar instância de Atleta.')
            else:
                messages.error(request, 'Usuário não autenticado.')
        else:
            messages.error(request, 'Formulário inválido. Corrija os erros abaixo.')
    else:
        form = JogoAtletaForm()
    
    return render(request, 'cadastro_partida.html', {'form': form})

@login_required
def treino_view(request):
    if request.method == 'POST':
        form = TreinoAtletaForm(request.POST)
        if form.is_valid():
            # Certifique-se de que o usuário está autenticado
            if request.user.is_authenticated:
                # Converta o SimpleLazyObject (LazyUser) para um User
                user_instance = get_user_model().objects.get(pk=request.user.pk)
                
                # Obtenha ou crie a instância de Atleta associada ao usuário
                atleta_instance, created = Atleta.objects.get_or_create(perfil__user=user_instance)
                
                # O restante do código permanece o mesmo
                if atleta_instance:
                    form.save(atleta=atleta_instance)
                    messages.success(request, 'Treino cadastrado com sucesso!')
                    return redirect('minha_area')  # Substitua 'minha_area' pela sua view principal
                else:
                    messages.error(request, 'Erro ao obter/criar instância de Atleta.')
            else:
                messages.error(request, 'Usuário não autenticado.')
        else:
            messages.error(request, 'Formulário inválido. Corrija os erros abaixo.')
    else:
        form = TreinoAtletaForm()
    
    return render(request, 'cadastro_treino.html', {'form': form})

@login_required
def solicitar_edicao_cadastro(request):
    if request.method == 'POST':
        form = EdicaoCadastroForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                user = request.user
                perfil_do_usuario = user  # Certifique-se de que seu modelo Perfil tem um relacionamento com o modelo User

                # Salvando no banco de dados
                solicitacao = SolicitacaoEdicaoCadastro(
                    perfil=perfil_do_usuario,
                    campo_a_ser_editado=form.cleaned_data['campo_a_ser_editado'],
                    data=timezone.now()
                )
                solicitacao.save()

                # Configurando os detalhes do e-mail
                subject = f'Solicitação de Alteração de Cadastro - {user.first_name} - {user.username}'
                to_email = 'rio10suporte@outlook.com'

                # Construindo o corpo do e-mail usando um template externo
                email_body = render_to_string('core/solicitar_edicao_cadastro_email.txt', {
                    'user': user,
                    'campo_a_ser_editado_formulario': form.cleaned_data['campo_a_ser_editado'],

                })

                # Enviando o e-mail
                send_mail(subject, email_body, settings.EMAIL_HOST_USER, [to_email], fail_silently=False)

                # Mensagem de sucesso
                messages.success(request, 'Solicitação de Edição enviada com sucesso! Em até 48 horas iremos realizar a análise e seu perfil será atualizado.')

                # Redirecionando o usuário
                return redirect('minha_area')

            except Exception as e:
                messages.error(request, f'Erro ao processar a solicitação. Detalhes: {str(e)}')
        else:
            messages.error(request, 'Por favor, corrija os erros no formulário.')
    else:
        form = EdicaoCadastroForm()

    return render(request, 'solicitar_edicao_cadastro.html', {'form': form})

@login_required
def adicionar_historico(request, atleta_id):
    # Obtain the Atleta object based on the provided ID
    atleta = Atleta.objects.get(id=atleta_id)

    if request.method == 'POST':
        form = ComplementoAtletaForm(request.POST)
        print(form.errors)  # Adicione esta linha para verificar os erros no console do servidor.


        if form.is_valid():
            # Save the historical data
            historico = form.save_historico(atleta)

            # Redirect to the Atleta details page or another desired page
            messages.success(request, 'Histórico adicionado com sucesso!')
            return redirect('minha_area')
        else:
            # If the form is not valid, display an error message
            messages.error(request, 'Erro ao adicionar histórico. Por favor, corrija os erros no formulário.')
    else:
        form = ComplementoAtletaForm()
    
    return render(request, 'adicionar_historico.html', {'form': form, 'atleta': atleta})

@login_required
def reset_password_user_logged(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Senha alterada com sucesso.')
            return redirect('minha_area')
        else:
            errors = form.errors.as_json()
            print(errors)  # Isso imprimirá os erros de validação no console
            return JsonResponse({'errors': errors}, status=400)

    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'reset_password_user_logged.html', {'form': form})


#@login_required
#def editar_cadastro(request):
    perfil_info = get_object_or_404(Perfil, user=request.user)

    if request.method == 'POST':
        
        if perfil_info.tipo_cadastro == 'atleta':
            form = EditarComplementoAtletaForm(request.POST)
        elif perfil_info.tipo_cadastro == 'treinador':
            form = ComplementoTreinadorForm(request.POST)
        elif perfil_info.tipo_cadastro == 'clube':
            form = ComplementoClubeForm(request.POST)
        else:
            form = None
        if form.is_valid():

            if perfil_info.tipo_cadastro == 'atleta':
                perfil_info.atleta_profile.segunda_nacionalidade = form.cleaned_data['segunda_nacionalidade']
                perfil_info.atleta_profile.posicao = form.cleaned_data['posicao']
                perfil_info.atleta_profile.peso = form.cleaned_data['peso']
                perfil_info.atleta_profile.pe_bom = form.cleaned_data['pe_bom']
                perfil_info.atleta_profile.caracteristica = form.cleaned_data['caracteristica']
                perfil_info.atleta_profile.agente = form.cleaned_data['agente']
                perfil_info.atleta_profile.telefone = form.cleaned_data['telefone']
                perfil_info.atleta_profile.clube_atual = form.cleaned_data['clube_atual']
                perfil_info.atleta_profile.altura = form.cleaned_data['altura']
                perfil_info.atleta_profile.save()

            elif perfil_info.tipo_cadastro == 'treinador':
                perfil_info.treinador_profile.esquema_preferido = form.cleaned_data['esquema_preferido']
                perfil_info.treinador_profile.forma_jogo_preferido = form.cleaned_data['forma_jogo_preferido']
                perfil_info.treinador_profile.segunda_nacionalidade = form.cleaned_data['segunda_nacionalidade']
                perfil_info.treinador_profile.curriculo = form.cleaned_data['curriculo']
                perfil_info.treinador_profile.agente = form.cleaned_data['agente']
                perfil_info.treinador_profile.telefone = form.cleaned_data['telefone']
                perfil_info.treinador_profile.clube_atual = form.cleaned_data['clube_atual']
                perfil_info.treinador_profile.save()

            elif perfil_info.tipo_cadastro == 'clube':
                perfil_info.clube_profile.regiao = form.cleaned_data['regiao']
                perfil_info.clube_profile.cidade = form.cleaned_data['cidade']
                perfil_info.clube_profile.pais = form.cleaned_data['pais']
                perfil_info.clube_profile.telefone = form.cleaned_data['telefone']
                perfil_info.clube_profile.campeonato_que_disputa = form.cleaned_data['campeonato_que_disputa']
                perfil_info.clube_profile.save()

            return redirect('minha_area')  
    else:
        if perfil_info.tipo_cadastro == 'atleta':
            form = EditarComplementoAtletaForm(initial={
                'segunda_nacionalidade': perfil_info.atleta_profile.segunda_nacionalidade,
                'posicao': perfil_info.atleta_profile.posicao,
                'altura': perfil_info.atleta_profile.altura,
                'peso': perfil_info.atleta_profile.peso,
                'pe_bom': perfil_info.atleta_profile.pe_bom,
                'caracteristica': perfil_info.atleta_profile.caracteristica,
                'agente': perfil_info.atleta_profile.agente,
                'telefone': perfil_info.atleta_profile.telefone,
                'clube_atual': perfil_info.atleta_profile.clube_atual

            })
        elif perfil_info.tipo_cadastro == 'treinador':
            form = ComplementoTreinadorForm(initial={
                'esquema_preferido': perfil_info.treinador_profile.esquema_preferido,
                'forma_jogo_preferido': perfil_info.treinador_profile.forma_jogo_preferido,
                'segunda_nacionalidade': perfil_info.treinador_profile.segunda_nacionalidade,
                'curriculo': perfil_info.treinador_profile.curriculo,
                'agente': perfil_info.treinador_profile.agente,
                'telefone': perfil_info.treinador_profile.telefone,
                'clube_atual': perfil_info.treinador_profile.clube_atual

            })
        elif perfil_info.tipo_cadastro == 'clube':
            form = ComplementoClubeForm(initial={
                'regiao': perfil_info.clube_profile.regiao,
                'cidade': perfil_info.clube_profile.cidade,
                'pais': perfil_info.clube_profile.pais,
                'telefone': perfil_info.clube_profile.telefone,
                'campeonato_que_disputa': perfil_info.clube_profile.campeonato_que_disputa
            })
        else:
            form = None

    return render(request, 'editar_cadastro.html', {'form': form, 'tipo_perfil': perfil_info.tipo_cadastro})        


