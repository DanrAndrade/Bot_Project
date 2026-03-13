# Arquivo: core/api_views.py

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db.models import Sum, Count, Q
from django.shortcuts import get_object_or_404

from .models import (
    Modalidade, Criterio, Equipe, Integrante, Competicao, Pontuacao, VotoPublico,
    Instituicao, PerfilUsuario, Partida, Penalidade,
    Sumula, ItemSumula, AuditLog,
    AnuncioMarketplace,
    Palpite, Desafio, Patrocinador,
    Certificado
)
from .serializers import (
    UserSerializer, ModalidadeSerializer, ModalidadeListSerializer,
    PontuacaoSerializer, VotoPublicoSerializer, RegisterSerializer,
    InstituicaoSerializer, PartidaSerializer, PenalidadeSerializer,
    SumulaSerializer, ItemSumulaSerializer, AuditLogSerializer,
    AnuncioMarketplaceSerializer,
    PalpiteSerializer,
    DesafioSerializer, PatrocinadorSerializer,
    CertificadoSerializer
)
from .permissions import IsOrganizerOrAdmin


class LoginAPIView(APIView):
    """
    API de login que retorna tokens JWT
    POST: {"username": "user", "password": "pass"}
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response(
                {'error': 'Username e password são obrigatórios'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = authenticate(username=username, password=password)
        
        if user is not None:
            refresh = RefreshToken.for_user(user)
            user_data = UserSerializer(user).data
            
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': user_data
            }, status=status.HTTP_200_OK)
        else:
            return Response(
                {'error': 'Credenciais inválidas'},
                status=status.HTTP_401_UNAUTHORIZED
            )

@api_view(['POST'])
@permission_classes([AllowAny])
def custom_login_view(request):
    """Wrapper funcional para LoginAPIView"""
    return LoginAPIView.as_view()(request)

@api_view(['POST'])
def custom_logout_view(request):
    """Logout simples para API"""
    return Response({'message': 'Logout realizado com sucesso.'}, status=status.HTTP_200_OK)


class RegisterAPIView(APIView):
    """
    API de registro de novos usuários
    POST: {"username": "user", "email": "email@example.com", "password": "pass", "password2": "pass"}
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'message': 'Usuário criado com sucesso',
                'user': UserSerializer(user).data,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ModalidadeViewSet(viewsets.ModelViewSet):
    """
    ViewSet para CRUD de Modalidades
    GET /api/mobile/modalidades/ - Listar todas
    POST /api/mobile/modalidades/ - Criar nova
    GET /api/mobile/modalidades/{id}/ - Detalhes
    PUT /api/mobile/modalidades/{id}/ - Atualizar
    DELETE /api/mobile/modalidades/{id}/ - Deletar
    """
    queryset = Modalidade.objects.all().prefetch_related('criterios')
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ModalidadeListSerializer
        return ModalidadeSerializer
    
    def update(self, request, *args, **kwargs):
        """RN-003: Alterações nas regras não devem impactar retroativamente (Bloquear edição se usada)"""
        modalidade = self.get_object()
        # Se houver competições FINALIZADAS usando esta modalidade, bloquear alteração de regras
        # (Status 'inactive' na competição geralmente indica finalizada ou não iniciada, 
        # mas vamos assumir que se tem partida finalizada, conta como histórico)
        comp_finalizadas = Competicao.objects.filter(
            modalidade=modalidade, 
            status='inactive', # Assumindo inactive como finalizada/arquivada para este contexto
            partidas__status='finalizada'
        ).distinct()
        
        if comp_finalizadas.exists():
            # Permite alterar apenas campos 'seguros' se necessário, ou bloquear tudo
            # Aqui bloqueamos tudo para garantir a integridade total do histórico
            return Response(
                {'error': 'RN-003: Não é possível alterar regras de modalidade utilizada em competições finalizadas.'},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        """Impede exclusão se houver competições associadas"""
        modalidade = self.get_object()
        if Competicao.objects.filter(modalidade=modalidade).exists():
            return Response(
                {'error': 'Não é possível deletar modalidade em uso por competições'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().destroy(request, *args, **kwargs)
    
    @action(detail=True, methods=['get'])
    def criterios(self, request, pk=None):
        """Retorna critérios de uma modalidade"""
        modalidade = self.get_object()
        criterios = modalidade.criterios.all()
        serializer = CriterioSerializer(criterios, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def adicionar_criterio(self, request, pk=None):
        """Adiciona um critério à modalidade"""
        modalidade = self.get_object()
        nome = request.data.get('nome')
        
        if not nome:
            return Response(
                {'error': 'Nome do critério é obrigatório'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        criterio = Criterio.objects.create(modalidade=modalidade, nome=nome)
        serializer = CriterioSerializer(criterio)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class EquipeViewSet(viewsets.ModelViewSet):
    """
    ViewSet para CRUD de Equipes
    GET /api/mobile/equipes/ - Listar todas
    POST /api/mobile/equipes/ - Criar nova
    GET /api/mobile/equipes/{id}/ - Detalhes
    PUT /api/mobile/equipes/{id}/ - Atualizar
    DELETE /api/mobile/equipes/{id}/ - Deletar
    """
    queryset = Equipe.objects.all().prefetch_related('integrantes', 'modalidades')
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return EquipeListSerializer
        return EquipeSerializer
    
    def destroy(self, request, *args, **kwargs):
        """Impede exclusão se participar de competições"""
        equipe = self.get_object()
        if Competicao.objects.filter(equipes_participantes=equipe).exists():
            return Response(
                {'error': 'Não é possível deletar equipe que participa de competições'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().destroy(request, *args, **kwargs)
    
    @action(detail=True, methods=['get'])
    def integrantes(self, request, pk=None):
        """Retorna integrantes de uma equipe"""
        equipe = self.get_object()
        integrantes = equipe.integrantes.all()
        serializer = IntegranteSerializer(integrantes, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def adicionar_integrante(self, request, pk=None):
        """Adiciona um integrante à equipe"""
        equipe = self.get_object()
        nome = request.data.get('nome')
        matricula_id = request.data.get('matricula_id', '')
        
        if not nome:
            return Response(
                {'error': 'Nome do integrante é obrigatório'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        integrante = Integrante.objects.create(
            equipe=equipe,
            nome=nome,
            matricula_id=matricula_id
        )
        serializer = IntegranteSerializer(integrante)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['delete'])
    def remover_integrante(self, request, pk=None):
        """Remove um integrante da equipe"""
        equipe = self.get_object()
        integrante_id = request.data.get('integrante_id')
        
        if not integrante_id:
            return Response(
                {'error': 'ID do integrante é obrigatório'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            integrante = Integrante.objects.get(id=integrante_id, equipe=equipe)
            integrante.delete()
            return Response({'message': 'Integrante removido com sucesso'})
        except Integrante.DoesNotExist:
            return Response(
                {'error': 'Integrante não encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )


class CompeticaoViewSet(viewsets.ModelViewSet):
    """
    ViewSet para CRUD de Competições
    GET /api/mobile/competicoes/ - Listar todas
    POST /api/mobile/competicoes/ - Criar nova
    GET /api/mobile/competicoes/{id}/ - Detalhes
    PUT /api/mobile/competicoes/{id}/ - Atualizar
    DELETE /api/mobile/competicoes/{id}/ - Deletar
    """
    queryset = Competicao.objects.all().select_related('modalidade').prefetch_related('equipes_participantes')
    queryset = Competicao.objects.all().select_related('modalidade').prefetch_related('equipes_participantes')
    
    def get_permissions(self):
        """
        RN-002: Criação restrita a Organizadores/Admins
        Demais ações: IsAuthenticated (ou apenas leitura para publico, se quiser)
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy', 'gerar_chaves', 'ativar_placar']:
            return [IsOrganizerOrAdmin()]
        return [IsAuthenticated()]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return CompeticaoListSerializer
        return CompeticaoSerializer
    
    def get_queryset(self):
        """Permite filtrar por status"""
        queryset = super().get_queryset()
        status_filter = self.request.query_params.get('status', None)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        return queryset.order_by('-data')
    
    @action(detail=True, methods=['post'])
    def toggle_status(self, request, pk=None):
        """Alterna status entre ativo/inativo"""
        competicao = self.get_object()
        competicao.status = 'inactive' if competicao.status == 'active' else 'active'
        competicao.save()
        
        return Response({
            'message': 'Status atualizado',
            'status': competicao.status
        })
    
    @action(detail=True, methods=['post'])
    def ativar_placar(self, request, pk=None):
        """Ativa competição no placar (desativa outras)"""
        competicao = self.get_object()
        
        # Desativa todas as outras
        Competicao.objects.exclude(id=competicao.id).update(ativa_no_placar=False)
        
        # Ativa esta
        competicao.ativa_no_placar = True
        competicao.save()
        
        return Response({'message': 'Competição ativada no placar'})
    
    @action(detail=True, methods=['post'])
    def desativar_placar(self, request, pk=None):
        """Desativa competição do placar"""
        competicao = self.get_object()
        competicao.ativa_no_placar = False
        competicao.save()
        
        return Response({'message': 'Competição desativada do placar'})
    
    @action(detail=True, methods=['post'])
    def set_rodada(self, request, pk=None):
        """Define rodada atual do placar"""
        competicao = self.get_object()
        rodada = request.data.get('rodada')
        
        if not rodada:
            return Response(
                {'error': 'Rodada é obrigatória'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            rodada = int(rodada)
            num_rodadas = competicao.modalidade.num_rodadas if competicao.modalidade else 1
            
            if rodada < 1 or rodada > num_rodadas:
                return Response(
                    {'error': f'Rodada deve estar entre 1 e {num_rodadas}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            competicao.rodada_atual_placar = rodada
            competicao.save()
            
            return Response({'message': f'Rodada {rodada} definida'})
        except ValueError:
            return Response(
                {'error': 'Rodada inválida'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['get'])
    def ranking(self, request, pk=None):
        """Retorna ranking da competição (RN-008: Critérios de Desempate)"""
        competicao = self.get_object()
        rodada_atual = competicao.rodada_atual_placar
        
        # Agrupa pontuações por equipe e critério
        # Estrutura: { equipe_id: { 'total': 0, 'criterios': { 'vitorias': 10, 'pontos': 50 ... } } }
        ranking_data = {}
        
        equipes = competicao.equipes_participantes.all()
        pontuacoes = Pontuacao.objects.filter(
            competicao=competicao,
            rodada__lte=rodada_atual
        ).select_related('criterio', 'equipe')
        
        for equipe in equipes:
            ranking_data[equipe.id] = {
                'equipe_id': equipe.id,
                'equipe_nome': equipe.nome,
                'pontuacao_total': 0,
                'detalhes_criterios': {}
            }
            
        for pont in pontuacoes:
            eid = pont.equipe.id
            if eid not in ranking_data:
                continue
                
            ranking_data[eid]['pontuacao_total'] += pont.valor
            
            criterio_nome = pont.criterio.nome
            if criterio_nome not in ranking_data[eid]['detalhes_criterios']:
                ranking_data[eid]['detalhes_criterios'][criterio_nome] = 0
            ranking_data[eid]['detalhes_criterios'][criterio_nome] += pont.valor

        ranking_lista = list(ranking_data.values())
        
        # Ordenação baseada em critérios (RN-008)
        # Se houver critérios definidos na Modalidade, usa a ordem deles como desempate
        if competicao.modalidade:
            criterios_ordem = list(competicao.modalidade.criterios.all().values_list('nome', flat=True))
            # Se não tiver critérios, usa apenas pontuação total
            
            def sort_key(item):
                # Chave primária: Total
                chave = [item['pontuacao_total']]
                # Chaves secundárias: Valores de cada critério na ordem definida
                for crit_nome in criterios_ordem:
                    val = item['detalhes_criterios'].get(crit_nome, 0)
                    chave.append(val)
                return tuple(chave)
            
            ranking_ordenado = sorted(ranking_lista, key=sort_key, reverse=True)
        else:
            ranking_ordenado = sorted(ranking_lista, key=lambda x: x['pontuacao_total'], reverse=True)
        
        return Response({
            'competicao': competicao.nome,
            'rodada_atual': rodada_atual,
            'ranking': ranking_ordenado
        })

    @action(detail=True, methods=['post'])
    def gerar_chaves(self, request, pk=None):
        """Gera o chaveamento da competição"""
        from .services.brackets import gerar_chaves
        competicao = self.get_object()
        
        if not competicao.equipes_participantes.exists():
            return Response({'error': 'Competição não tem equipes participantes'}, status=status.HTTP_400_BAD_REQUEST)
            
        resultado = gerar_chaves(competicao)
        
        if "error" in resultado:
            return Response(resultado, status=status.HTTP_400_BAD_REQUEST)
            
        return Response(resultado)


class PontuacaoViewSet(viewsets.ModelViewSet):
    """
    ViewSet para lançamento de pontuações
    GET /api/mobile/pontuacoes/ - Listar todas
    POST /api/mobile/pontuacoes/ - Lançar pontuação
    GET /api/mobile/pontuacoes/{id}/ - Detalhes
    PUT /api/mobile/pontuacoes/{id}/ - Atualizar
    DELETE /api/mobile/pontuacoes/{id}/ - Deletar
    """
    queryset = Pontuacao.objects.all().select_related('competicao', 'equipe', 'criterio')
    serializer_class = PontuacaoSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Permite filtrar por competição, equipe ou rodada"""
        queryset = super().get_queryset()
        
        competicao_id = self.request.query_params.get('competicao', None)
        equipe_id = self.request.query_params.get('equipe', None)
        rodada = self.request.query_params.get('rodada', None)
        
        if competicao_id:
            queryset = queryset.filter(competicao_id=competicao_id)
        if equipe_id:
            queryset = queryset.filter(equipe_id=equipe_id)
        if rodada:
            queryset = queryset.filter(rodada=rodada)
        
        return queryset.order_by('-id')
    
    @action(detail=False, methods=['post'])
    def lancar_multiplos(self, request):
        """Lança múltiplas pontuações de uma vez"""
        pontuacoes_data = request.data.get('pontuacoes', [])
        
        if not pontuacoes_data:
            return Response(
                {'error': 'Lista de pontuações é obrigatória'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        criadas = []
        erros = []
        
        for pont_data in pontuacoes_data:
            serializer = PontuacaoSerializer(data=pont_data)
            if serializer.is_valid():
                serializer.save()
                criadas.append(serializer.data)
            else:
                erros.append({
                    'data': pont_data,
                    'errors': serializer.errors
                })
        
        return Response({
            'criadas': len(criadas),
            'erros': len(erros),
            'pontuacoes': criadas,
            'detalhes_erros': erros
        }, status=status.HTTP_201_CREATED if criadas else status.HTTP_400_BAD_REQUEST)


class VotoPublicoViewSet(viewsets.ModelViewSet):
    """
    ViewSet para votação pública
    POST /api/mobile/votos/ - Registrar voto (público)
    GET /api/mobile/votos/ - Listar votos (requer autenticação)
    """
    queryset = VotoPublico.objects.all().select_related('competicao', 'equipe')
    serializer_class = VotoPublicoSerializer
    
    def get_permissions(self):
        """Permite POST sem autenticação, mas GET requer autenticação"""
        if self.action == 'create':
            return [AllowAny()]
        return [IsAuthenticated()]
    
    def get_queryset(self):
        """Permite filtrar por competição"""
        queryset = super().get_queryset()
        competicao_id = self.request.query_params.get('competicao', None)
        
        if competicao_id:
            queryset = queryset.filter(competicao_id=competicao_id)
        
        return queryset.order_by('-timestamp')
    
    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def contagem(self, request):
        """Retorna contagem de votos por equipe"""
        competicao_id = request.query_params.get('competicao', None)
        
        if not competicao_id:
            return Response(
                {'error': 'ID da competição é obrigatório'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        votos = VotoPublico.objects.filter(competicao_id=competicao_id) \
            .values('equipe__id', 'equipe__nome') \
            .annotate(total_votos=Count('id')) \
            .order_by('-total_votos')
        
        return Response({
            'competicao_id': competicao_id,
            'votos': list(votos)
        })


class DashboardAPIView(APIView):
    """
    API que retorna dados agregados para dashboard
    GET /api/mobile/dashboard/
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        # Estatísticas gerais
        total_modalidades = Modalidade.objects.filter(status='active').count()
        total_equipes = Equipe.objects.filter(status='active').count()
        total_competicoes = Competicao.objects.count()
        competicoes_ativas = Competicao.objects.filter(status='active').count()
        
        # Competição ativa no placar
        competicao_placar = Competicao.objects.filter(ativa_no_placar=True).first()
        competicao_placar_data = None
        
        if competicao_placar:
            competicao_placar_data = CompeticaoListSerializer(competicao_placar).data
        
        # Próximas competições
        from datetime import date
        proximas_competicoes = Competicao.objects.filter(
            data__gte=date.today()
        ).order_by('data')[:5]
        
        return Response({
            'estatisticas': {
                'total_modalidades': total_modalidades,
                'total_equipes': total_equipes,
                'total_competicoes': total_competicoes,
                'competicoes_ativas': competicoes_ativas,
            },
            'competicao_placar': competicao_placar_data,
            'proximas_competicoes': CompeticaoListSerializer(proximas_competicoes, many=True).data
        })


class InstituicaoViewSet(viewsets.ModelViewSet):
    """
    ViewSet para CRUD de Instituições
    GET /api/mobile/instituicoes/ - Listar todas
    POST /api/mobile/instituicoes/ - Criar nova
    GET /api/mobile/instituicoes/{id}/ - Detalhes
    PUT /api/mobile/instituicoes/{id}/ - Atualizar
    DELETE /api/mobile/instituicoes/{id}/ - Deletar
    """
    queryset = Instituicao.objects.all()
    serializer_class = InstituicaoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Permite filtrar por tipo e estado"""
        queryset = super().get_queryset()
        tipo = self.request.query_params.get('tipo', None)
        estado = self.request.query_params.get('estado', None)
        
        if tipo:
            queryset = queryset.filter(tipo=tipo)
        if estado:
            queryset = queryset.filter(estado=estado)
            
        return queryset.order_by('nome')


class PartidaViewSet(viewsets.ModelViewSet):
    """
    ViewSet para CRUD de Partidas
    GET /api/mobile/partidas/ - Listar
    POST /api/mobile/partidas/ - Criar (Manual)
    PUT /api/mobile/partidas/{id}/ - Atualizar (Resultado)
    """
    queryset = Partida.objects.all().select_related('competicao', 'equipe_a', 'equipe_b', 'vencedor')
    serializer_class = PartidaSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        competicao_id = self.request.query_params.get('competicao', None)
        rodada = self.request.query_params.get('rodada', None)
        status_filter = self.request.query_params.get('status', None)
        
        if competicao_id:
            queryset = queryset.filter(competicao_id=competicao_id)
        if rodada:
            queryset = queryset.filter(rodada=rodada)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
            
        return queryset.order_by('rodada', 'numero_partida')
    
    @action(detail=True, methods=['post'])
    def registrar_resultado(self, request, pk=None):
        """
        Registra o vencedor e detalhes da partida.
        Se houver proxima_partida, avança o vencedor.
        """
        partida = self.get_object()
        vencedor_id = request.data.get('vencedor_id')
        detalhes = request.data.get('detalhes', '')
        
        if not vencedor_id:
            return Response({'error': 'ID do vencedor é obrigatório'}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            vencedor = Equipe.objects.get(id=vencedor_id)
            if vencedor != partida.equipe_a and vencedor != partida.equipe_b:
                 return Response({'error': 'Equipe vencedora não participa desta partida'}, status=status.HTTP_400_BAD_REQUEST)
        except Equipe.DoesNotExist:
            return Response({'error': 'Equipe não encontrada'}, status=status.HTTP_404_NOT_FOUND)
            
        partida.vencedor = vencedor
        partida.detalhes_resultado = detalhes
        partida.status = 'finalizada'
        from django.utils import timezone
        partida.finalizada_em = timezone.now()
        partida.save()
        
        # Avançar vencedor na chave
        if partida.proxima_partida:
            prox = partida.proxima_partida
            if not prox.equipe_a:
                prox.equipe_a = vencedor
            elif not prox.equipe_b:
                prox.equipe_b = vencedor
            else:
                 # Se ambos cheios, assume que é uma correção ou algo manual
                 pass
            prox.save()
            
        return Response(PartidaSerializer(partida).data)


class PenalidadeViewSet(viewsets.ModelViewSet):
    """
    ViewSet para aplicar penalidades
    """
    queryset = Penalidade.objects.all().select_related('equipe', 'competicao', 'partida')
    serializer_class = PenalidadeSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        competicao_id = self.request.query_params.get('competicao', None)
        equipe_id = self.request.query_params.get('equipe', None)
        
        if competicao_id:
            queryset = queryset.filter(competicao_id=competicao_id)
        if equipe_id:
            queryset = queryset.filter(equipe_id=equipe_id)
            
        return queryset.order_by('-registrado_em')
        return queryset.order_by('-registrado_em')


class SumulaViewSet(viewsets.ModelViewSet):
    """
    ViewSet para Súmula Digital (RF-012)
    """
    queryset = Sumula.objects.all().select_related('partida', 'juiz', 'validada_por')
    serializer_class = SumulaSerializer
    permission_classes = [IsAuthenticated]
    
    def get_permissions(self):
        # Validação (update status para validada) deveria ser restrita
        # Vou deixar todos autenticados por enquanto e validar na lógica se for preciso
        return super().get_permissions()
    
    @action(detail=True, methods=['post'])
    def validar(self, request, pk=None):
        """Valida a súmula, tornando-a imutável (RN-007)"""
        sumula = self.get_object()
        
        # Lógica de permissão: Apenas Organizador ou o próprio Juiz (se permitido regra)
        # Vamos assumir que qualquer Auth pode por enquanto, ou restringir:
        # if not IsOrganizerOrAdmin().has_permission(request, self): ...
        
        sumula.status = 'validada'
        sumula.validada_por = request.user.perfil if hasattr(request.user, 'perfil') else None
        
        from django.utils import timezone
        sumula.validada_em = timezone.now()
        sumula.save()
        
        # Gerar Log de Auditoria
        AuditLog.objects.create(
            usuario=request.user,
            acao='VALIDATE',
            modelo='Sumula',
            objeto_id=str(sumula.id),
            descricao=f"Súmula {sumula.id} validada."
        )
        
        return Response({'message': 'Súmula validada com sucesso.'})


class AnuncioMarketplaceViewSet(viewsets.ModelViewSet):
    """
    ViewSet para Marketplace (RF-022)
    """
    queryset = AnuncioMarketplace.objects.all().select_related('equipe')
    serializer_class = AnuncioMarketplaceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        tipo = self.request.query_params.get('tipo', None)
        status_filter = self.request.query_params.get('status', 'ativo') # Padrão apenas ativos no feed
        
        if tipo:
            queryset = queryset.filter(tipo=tipo)
        if status_filter != 'todos':
            queryset = queryset.filter(status=status_filter)
            
        return queryset.order_by('-criado_em')
    
    def perform_create(self, serializer):
        # Garante que o usuário só pode criar anúncio para equipe que ele lidera
        # Simplificação: User deve ser 'representante' da equipe (checar perfil/instituição seria ideal)
        # Por enquanto, confia no ID enviado, mas em prod: verificar request.user -> equipe
        serializer.save()


class PalpiteViewSet(viewsets.ModelViewSet):
    """
    ViewSet para Palpites/Bolão (RF-018)
    """
    queryset = Palpite.objects.all().select_related('partida', 'vencedor_apostado')
    serializer_class = PalpiteSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        # Associa o usuário logado ao palpite
        usuario = self.request.user.perfil if hasattr(self.request.user, 'perfil') else None
        serializer.save(usuario=usuario)
        
    @action(detail=False, methods=['get'])
    def meus_palpites(self, request):
        usuario = request.user.perfil
        qs = Palpite.objects.filter(usuario=usuario)
        return Response(PalpiteSerializer(qs, many=True).data)


class DesafioViewSet(viewsets.ModelViewSet):
    """
    ViewSet para Desafios (RF-004)
    """
    queryset = Desafio.objects.all()
    serializer_class = DesafioSerializer
    permission_classes = [IsAuthenticated]


class PatrocinadorViewSet(viewsets.ModelViewSet):
    """
    ViewSet para Patrocinadores (RF-021)
    """
    queryset = Patrocinador.objects.all()
    serializer_class = PatrocinadorSerializer
    permission_classes = [IsOrganizerOrAdmin] # Apenas admin pode gerenciar


class CertificadoViewSet(viewsets.ModelViewSet):
    """
    ViewSet para Certificados (RF-023)
    """
    queryset = Certificado.objects.all()
    serializer_class = CertificadoSerializer
    permission_classes = [IsOrganizerOrAdmin]

