# Arquivo: core/serializers.py

from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Modalidade, Criterio, Equipe, Integrante, Competicao, Pontuacao, VotoPublico,
    Instituicao, PerfilUsuario, Partida, Penalidade,
    Sumula, ItemSumula, AuditLog,
    AnuncioMarketplace,
    Palpite, Desafio, Patrocinador,
    Certificado
)


class UserSerializer(serializers.ModelSerializer):
    """Serializer para usuários"""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class CriterioSerializer(serializers.ModelSerializer):
    """Serializer para critérios de avaliação"""
    class Meta:
        model = Criterio
        fields = ['id', 'nome', 'modalidade']
        read_only_fields = ['id']


class ModalidadeSerializer(serializers.ModelSerializer):
    """Serializer completo para modalidades com critérios"""
    criterios = CriterioSerializer(many=True, read_only=True)
    
    class Meta:
        model = Modalidade
        fields = ['id', 'nome', 'descricao', 'regras', 'num_rodadas', 'status', 'criterios']
        read_only_fields = ['id']


class ModalidadeListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listagem de modalidades"""
    criterios = CriterioSerializer(many=True, read_only=True)
    
    class Meta:
        model = Modalidade
        fields = ['id', 'nome', 'descricao', 'num_rodadas', 'status', 'criterios']
        read_only_fields = ['id']


class IntegranteSerializer(serializers.ModelSerializer):
    """Serializer para integrantes de equipes"""
    class Meta:
        model = Integrante
        fields = ['id', 'nome', 'matricula_id', 'equipe']
        read_only_fields = ['id']


class EquipeSerializer(serializers.ModelSerializer):
    """Serializer completo para equipes com integrantes"""
    integrantes = IntegranteSerializer(many=True, read_only=True)
    modalidades = ModalidadeListSerializer(many=True, read_only=True)
    
    # RN-004: Validação simples de unicidade do líder (nome)
    def validate_lider(self, value):
        if value:
            # Verifica se já existe outra equipe ativa com esse líder (nome exato)
            # Idealmente seria um FK para User, mas mantendo string conforme DB atual
            qs = Equipe.objects.filter(lider__iexact=value, status='active')
            if self.instance:
                qs = qs.exclude(id=self.instance.id)
            if qs.exists():
                raise serializers.ValidationError("Este Capitão já lidera outra equipe ativa (RN-004).")
        return value

    modalidades = ModalidadeListSerializer(many=True, read_only=True)
    modalidades_ids = serializers.PrimaryKeyRelatedField(
        many=True, 
        queryset=Modalidade.objects.all(), 
        source='modalidades',
        write_only=True,
        required=False
    )
    
    class Meta:
        model = Equipe
        fields = ['id', 'nome', 'lider', 'descricao', 'status', 'integrantes', 'modalidades', 'modalidades_ids']
        read_only_fields = ['id']


class EquipeListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listagem de equipes"""
    num_integrantes = serializers.SerializerMethodField()
    
    class Meta:
        model = Equipe
        fields = ['id', 'nome', 'lider', 'status', 'num_integrantes']
        read_only_fields = ['id']
    
    def get_num_integrantes(self, obj):
        return obj.integrantes.count()


class CompeticaoSerializer(serializers.ModelSerializer):
    """Serializer completo para competições"""
    modalidade_detalhes = ModalidadeListSerializer(source='modalidade', read_only=True)
    equipes_detalhes = EquipeListSerializer(source='equipes_participantes', many=True, read_only=True)
    equipes_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Equipe.objects.all(),
        source='equipes_participantes',
        write_only=True,
        required=False
    )
    
    class Meta:
        model = Competicao
        fields = [
            'id', 'nome', 'data', 'descricao', 'status',
            'modalidade', 'modalidade_detalhes',
            'equipes_participantes', 'equipes_detalhes', 'equipes_ids',
            'regras_descricao_extra', 'tipo_pontuacao', 'max_equipes',
            'ativa_no_placar', 'rodada_atual_placar'
        ]
        read_only_fields = ['id']


class CompeticaoListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listagem de competições"""
    modalidade_nome = serializers.CharField(source='modalidade.nome', read_only=True)
    num_equipes = serializers.SerializerMethodField()
    
    class Meta:
        model = Competicao
        fields = [
            'id', 'nome', 'data', 'status', 
            'modalidade', 'modalidade_nome', 
            'equipes_participantes',
            'num_equipes', 'ativa_no_placar', 'rodada_atual_placar',
            'tipo_chave', 'url_transmissao', 'regras_descricao_extra', 'tipo_pontuacao', 'max_equipes'
        ]
        read_only_fields = ['id', 'modalidade_nome']
    
    def get_num_equipes(self, obj):
        return obj.equipes_participantes.count()


class PontuacaoSerializer(serializers.ModelSerializer):
    """Serializer para pontuações"""
    equipe_nome = serializers.CharField(source='equipe.nome', read_only=True)
    criterio_nome = serializers.CharField(source='criterio.nome', read_only=True)
    competicao_nome = serializers.CharField(source='competicao.nome', read_only=True)
    
    class Meta:
        model = Pontuacao
        fields = [
            'id', 'competicao', 'competicao_nome',
            'equipe', 'equipe_nome',
            'criterio', 'criterio_nome',
            'rodada', 'valor'
        ]
        read_only_fields = ['id']
    
    def validate(self, data):
        """Validação customizada"""
        # Verifica se a equipe participa da competição
        if data['equipe'] not in data['competicao'].equipes_participantes.all():
            raise serializers.ValidationError("A equipe não participa desta competição.")
        
        # Verifica se o critério pertence à modalidade da competição
        if data['criterio'].modalidade != data['competicao'].modalidade:
            raise serializers.ValidationError("O critério não pertence à modalidade desta competição.")
        
        # Verifica se a rodada é válida
        if data['rodada'] < 1 or data['rodada'] > data['competicao'].modalidade.num_rodadas:
            raise serializers.ValidationError(f"Rodada inválida. Deve estar entre 1 e {data['competicao'].modalidade.num_rodadas}.")
        
        return data


class VotoPublicoSerializer(serializers.ModelSerializer):
    """Serializer para votos públicos"""
    equipe_nome = serializers.CharField(source='equipe.nome', read_only=True)
    competicao_nome = serializers.CharField(source='competicao.nome', read_only=True)
    
    class Meta:
        model = VotoPublico
        fields = ['id', 'competicao', 'competicao_nome', 'equipe', 'equipe_nome', 'timestamp']
        read_only_fields = ['id', 'timestamp']
    
    def validate(self, data):
        """Validação customizada"""
        # Verifica se a competição está ativa no placar
        if not data['competicao'].ativa_no_placar:
            raise serializers.ValidationError("Esta competição não está ativa para votação.")
        
        # Verifica se a equipe participa da competição
        if data['equipe'] not in data['competicao'].equipes_participantes.all():
            raise serializers.ValidationError("A equipe não participa desta competição.")
        
        return data


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer para registro de novos usuários com perfil"""
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    password2 = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'}, label='Confirmar senha')
    
    # Campos para o Perfil
    instituicao_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    tipo_usuario = serializers.ChoiceField(choices=PerfilUsuario.TIPO_USUARIO_CHOICES, default='representante', write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2', 'first_name', 'last_name', 'instituicao_id', 'tipo_usuario']
    
    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({"password": "As senhas não coincidem."})
        return data
    
    def create(self, validated_data):
        validated_data.pop('password2')
        instituicao_id = validated_data.pop('instituicao_id', None)
        tipo_usuario = validated_data.pop('tipo_usuario', 'representante')
        
        user = User.objects.create_user(**validated_data)
        
        # Cria o perfil vinculado
        instituicao = None
        if instituicao_id:
            try:
                instituicao = Instituicao.objects.get(id=instituicao_id)
            except Instituicao.DoesNotExist:
                pass # Ou lançar erro, mas por segurança vamos deixar sem instituição
                
        PerfilUsuario.objects.create(user=user, tipo_usuario=tipo_usuario, instituicao=instituicao)

        return user


# --- Novos Serializers para Funcionalidades Pendentes ---
# Os serializers abaixo estão comentados porque os modelos ainda não foram criados

class InstituicaoSerializer(serializers.ModelSerializer):
    """Serializer para instituições"""
    num_equipes = serializers.SerializerMethodField()
    
    class Meta:
        model = Instituicao
        fields = ['id', 'nome', 'endereco', 'tipo', 'num_equipes', 
                  'cidade', 'estado'] # Latitude/Longitude removidos pois não estão no model
        read_only_fields = ['id']
    
    def get_num_equipes(self, obj):
        return obj.equipes.count()


class PartidaSerializer(serializers.ModelSerializer):
    """Serializer para partidas/confrontos"""
    equipe_a_nome = serializers.CharField(source='equipe_a.nome', read_only=True)
    equipe_b_nome = serializers.CharField(source='equipe_b.nome', read_only=True)
    vencedor_nome = serializers.CharField(source='vencedor.nome', read_only=True)
    competicao_nome = serializers.CharField(source='competicao.nome', read_only=True)
    
    class Meta:
        model = Partida
        fields = ['id', 'competicao', 'competicao_nome', 'rodada', 'numero_partida',
                  'equipe_a', 'equipe_a_nome', 'equipe_b', 'equipe_b_nome',
                  'vencedor', 'vencedor_nome', 'proxima_partida', 'status',
                  'detalhes_resultado', 'observacoes_privadas_juiz', 'finalizada_em']
        read_only_fields = ['id']


class PenalidadeSerializer(serializers.ModelSerializer):
    """Serializer para penalidades"""
    equipe_nome = serializers.CharField(source='equipe.nome', read_only=True)
    
    class Meta:
        model = Penalidade
        fields = ['id', 'equipe', 'equipe_nome', 'competicao', 'partida', 
                  'tipo', 'valor_pontos', 'motivo', 'registrado_em']
        read_only_fields = ['id', 'registrado_em']
#         fields = [
#             'id', 'competicao', 'competicao_nome',
#             'equipe_a', 'equipe_a_nome',
#             'equipe_b', 'equipe_b_nome',
#             'vencedor', 'vencedor_nome',
#             'rodada', 'numero_partida', 'status',
#             'detalhes_resultado', 'observacoes_privadas_juiz',
#             'finalizada_em', 'proxima_partida'
#         ]
#         read_only_fields = ['id', 'finalizada_em']


# class PenalidadeSerializer(serializers.ModelSerializer):
#     """Serializer para penalidades (RF-014)"""
#     equipe_nome = serializers.CharField(source='equipe.nome', read_only=True)
#     partida_detalhes = serializers.SerializerMethodField()
#     
#     class Meta:
#         model = Penalidade
#         fields = [
#             'id', 'partida', 'partida_detalhes',
#             'equipe', 'equipe_nome',
#             'tipo', 'valor_pontos', 'motivo',
#             'registrado_em'
#         ]
#         read_only_fields = ['id', 'registrado_em']
#     
#     def get_partida_detalhes(self, obj):
#         return f"Partida {obj.partida.numero_partida} - R{obj.partida.rodada}"
#     
#     def validate(self, data):
#         """Validação customizada"""
#         # Verifica se a equipe participa da partida
#         partida = data['partida']
#         equipe = data['equipe']
#         
#         if equipe not in [partida.equipe_a, partida.equipe_b]:
#             raise serializers.ValidationError("A equipe não participa desta partida.")
#         
#         # Verifica se valor_pontos é necessário para tipo 'perda_pontos'
#         if data['tipo'] == 'perda_pontos' and data.get('valor_pontos', 0) <= 0:
#             raise serializers.ValidationError("Penalidade de perda de pontos deve ter valor maior que zero.")
#         
#         return data


class PalpiteSerializer(serializers.ModelSerializer):
    """Serializer para palpites/bolão (RF-018/RF-019)"""
    usuario_nome = serializers.CharField(source='usuario.user.username', read_only=True)
    partida_detalhes = serializers.SerializerMethodField()
    vencedor_apostado_nome = serializers.CharField(source='vencedor_apostado.nome', read_only=True)
    
    class Meta:
        model = Palpite
        fields = [
            'id', 'usuario', 'usuario_nome',
            'partida', 'partida_detalhes',
            'vencedor_apostado', 'vencedor_apostado_nome',
            'acertou', 'registrado_em'
        ]
        read_only_fields = ['id', 'acertou', 'registrado_em']
    
    def get_partida_detalhes(self, obj):
        p = obj.partida
        return {
            'numero': p.numero_partida,
            'rodada': p.rodada,
            'equipe_a': p.equipe_a.nome if p.equipe_a else None,
            'equipe_b': p.equipe_b.nome if p.equipe_b else None,
            'status': p.status
        }
    
    def validate(self, data):
        """Validação customizada"""
        partida = data['partida']
        vencedor = data['vencedor_apostado']
        
        # Não permite palpite em partida já iniciada ou finalizada
        if partida.status != 'agendada':
            raise serializers.ValidationError("Não é possível fazer palpites em partidas já iniciadas ou finalizadas.")
        
        # Verifica se o vencedor apostado participa da partida
        if vencedor not in [partida.equipe_a, partida.equipe_b]:
            raise serializers.ValidationError("A equipe apostada não participa desta partida.")
        
        return data


class DesafioSerializer(serializers.ModelSerializer):
    """Serializer para desafios entre instituições (RF-004)"""
    instituicao_origem_nome = serializers.CharField(source='instituicao_origem.nome', read_only=True)
    instituicao_destino_nome = serializers.CharField(source='instituicao_destino.nome', read_only=True)
    
    class Meta:
        model = Desafio
        fields = [
            'id', 
            'instituicao_origem', 'instituicao_origem_nome',
            'instituicao_destino', 'instituicao_destino_nome',
            'mensagem', 'status', 'criado_em'
        ]
        read_only_fields = ['id', 'criado_em', 'status']
    
    def validate(self, data):
        """Validação customizada"""
        if data['instituicao_origem'] == data['instituicao_destino']:
            raise serializers.ValidationError("Uma instituição não pode desafiar a si mesma.")
        
        return data


class PatrocinadorSerializer(serializers.ModelSerializer):
    """Serializer para patrocinadores (RF-021)"""
    competicao_nome = serializers.CharField(source='competicao.nome', read_only=True)
    eh_global = serializers.SerializerMethodField()
    
    class Meta:
        model = Patrocinador
        fields = ['id', 'nome', 'logo', 'competicao', 'competicao_nome', 'eh_global']
        read_only_fields = ['id']
    
    def get_eh_global(self, obj):
        return obj.competicao is None


# --- RF-012: Serializers para Súmula Digital ---

class ItemSumulaSerializer(serializers.ModelSerializer):
    """Serializer para itens da súmula"""
    equipe_nome = serializers.CharField(source='equipe.nome', read_only=True)
    criterio_nome = serializers.CharField(source='criterio.nome', read_only=True)
    
    class Meta:
        model = ItemSumula
        fields = ['id', 'equipe', 'equipe_nome', 'criterio', 'criterio_nome', 
                  'valor', 'timestamp', 'observacao']
        read_only_fields = ['id', 'timestamp']


class SumulaSerializer(serializers.ModelSerializer):
    """Serializer para súmula digital (RF-012)"""
    partida_detalhes = serializers.SerializerMethodField()
    juiz_nome = serializers.CharField(source='juiz.user.username', read_only=True)
    validada_por_nome = serializers.CharField(source='validada_por.user.username', read_only=True)
    itens = ItemSumulaSerializer(many=True, read_only=True)
    
    class Meta:
        model = Sumula
        fields = [
            'id', 'partida', 'partida_detalhes', 
            'juiz', 'juiz_nome', 'status',
            'inicio_real', 'termino_real', 'observacoes_gerais',
            'criada_em', 'atualizada_em', 
            'validada_em', 'validada_por', 'validada_por_nome',
            'itens'
        ]
        read_only_fields = ['id', 'criada_em', 'atualizada_em', 'validada_em']
    
    def get_partida_detalhes(self, obj):
        p = obj.partida
        return {
            'id': p.id,
            'numero': p.numero_partida,
            'rodada': p.rodada,
            'equipe_a': p.equipe_a.nome if p.equipe_a else None,
            'equipe_b': p.equipe_b.nome if p.equipe_b else None,
            'competicao': p.competicao.nome
        }
    
    def validate(self, data):
        """Validação: Súmulas validadas são imutáveis (RN-007)"""
        # Se for update
        if self.instance and self.instance.status == 'validada':
             # Tenta verificar se o usuário está tentando alterar algo
             # RN-007: Súmulas com status "Validada" tornam-se imutáveis
             raise serializers.ValidationError(
                 "Súmulas validadas não podem ser editadas. Isso viola RN-007."
             )
        return data


# --- RN-007: Serializer para Log de Auditoria ---

class AuditLogSerializer(serializers.ModelSerializer):
    """Serializer para log de auditoria"""
    usuario_nome = serializers.CharField(source='usuario.username', read_only=True)
    
    class Meta:
        model = AuditLog
        fields = [
            'id', 'usuario', 'usuario_nome', 'acao', 'modelo', 'objeto_id',
            'descricao', 'dados_anteriores', 'dados_novos', 
            'timestamp', 'ip_address'
        ]
        read_only_fields = ['id', 'timestamp']


# --- RF-023: Serializer para Certificados ---

class CertificadoSerializer(serializers.ModelSerializer):
    """Serializer para certificados automáticos (RF-023)"""
    competicao_nome = serializers.CharField(source='competicao.nome', read_only=True)
    equipe_nome = serializers.CharField(source='equipe.nome', read_only=True)
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)
    
    class Meta:
        model = Certificado
        fields = [
            'id', 'competicao', 'competicao_nome',
            'equipe', 'equipe_nome',
            'tipo', 'tipo_display', 'descricao_adicional',
            'arquivo_pdf', 'gerado_em', 
            'enviado_email', 'enviado_em'
        ]
        read_only_fields = ['id', 'gerado_em', 'arquivo_pdf']


# --- RF-022: Serializer para Marketplace ---

class AnuncioMarketplaceSerializer(serializers.ModelSerializer):
    """Serializer para anúncios de marketplace (RF-022)"""
    equipe_nome = serializers.CharField(source='equipe.nome', read_only=True)
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = AnuncioMarketplace
        fields = [
            'id', 'equipe', 'equipe_nome',
            'titulo', 'descricao', 'tipo', 'tipo_display',
            'preco', 'imagem_principal',
            'status', 'status_display',
            'contato_nome', 'contato_email', 'contato_telefone',
            'criado_em', 'atualizado_em'
        ]
        read_only_fields = ['id', 'criado_em', 'atualizado_em']
    
    def validate(self, data):
        # RN-009: LGPD - Validar se deseja expor contato
        # (Nesta implementação simplificada, apenas garantimos que equipe pertence ao user logado na view)
        return data
