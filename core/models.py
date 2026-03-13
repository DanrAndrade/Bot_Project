from django.db import models
from django.contrib.auth.models import User # Vamos usar o User padrão do Django para o login

# Modelo baseado em modalidades.js
# (Modalidade: Sumô, Seguidor de Linha, etc.)
class Modalidade(models.Model):
    STATUS_CHOICES = (
        ('active', 'Ativa'),
        ('inactive', 'Inativa'),
    )

    nome = models.CharField(max_length=100, unique=True)
    descricao = models.TextField(blank=True, null=True)
    regras = models.TextField(blank=True, null=True)
    manual_pdf = models.FileField(upload_to='manuais/', blank=True, null=True, help_text='Manual de regras (PDF)')
    num_rodadas = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')

    def __str__(self):
        return self.nome

# Modelo baseado no array 'criteria' dentro de modalidades.js
# (Critério: "Pontos", "Vitórias", "KOs", etc.)
class Criterio(models.Model):
    modalidade = models.ForeignKey(Modalidade, related_name='criterios', on_delete=models.CASCADE)
    nome = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.modalidade.nome} - {self.nome}"

# --- NOVOS MODELOS (Fase 1) ---

class Instituicao(models.Model):
    TIPO_CHOICES = (
        ('escola', 'Escola'),
        ('universidade', 'Universidade'),
        ('clube', 'Clube de Robótica'),
        ('independente', 'Equipe Independente'),
    )
    nome = models.CharField(max_length=200, unique=True)
    endereco = models.TextField(blank=True, null=True)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='escola')
    cidade = models.CharField(max_length=100, blank=True, null=True)
    estado = models.CharField(max_length=2, blank=True, null=True)

    def __str__(self):
        return self.nome

class PerfilUsuario(models.Model):
    TIPO_USUARIO_CHOICES = (
        ('admin', 'Administrador do Sistema'),
        ('organizador', 'Organizador de Competição'),
        ('representante', 'Representante de Escola/Equipe'),
        ('juiz', 'Juiz/Arbitro'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    tipo_usuario = models.CharField(max_length=20, choices=TIPO_USUARIO_CHOICES, default='representante')
    instituicao = models.ForeignKey(Instituicao, on_delete=models.SET_NULL, null=True, blank=True, related_name='usuarios')
    telefone = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.get_tipo_usuario_display()}"


# Modelo baseado em equipes.js
class Equipe(models.Model):
    STATUS_CHOICES = (
        ('active', 'Ativa'),
        ('inactive', 'Inativa'),
    )

    nome = models.CharField(max_length=200, unique=True)
    lider = models.CharField(max_length=200, blank=True, null=True)
    descricao = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    
    # FK para Instituição (Restaura vinculo)
    instituicao = models.ForeignKey(Instituicao, on_delete=models.SET_NULL, null=True, blank=True, related_name='equipes')

    # Substitui 'associatedModalities'
    modalidades = models.ManyToManyField(Modalidade, blank=True, related_name='equipes')

    def __str__(self):
        return self.nome

# Modelo baseado no array 'members' dentro de equipes.js
class Integrante(models.Model):
    STATUS_CHOICES = (
        ('ativo', 'Ativo'),
        ('suspenso', 'Suspenso'),
    )
    equipe = models.ForeignKey(Equipe, related_name='integrantes', on_delete=models.CASCADE)
    nome = models.CharField(max_length=200)
    matricula_id = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ativo')

    def __str__(self):
        return f"{self.nome} ({self.equipe.nome})"

# Modelo baseado em competicoes.js
class Competicao(models.Model):
    STATUS_CHOICES = (
        ('active', 'Ativa'),
        ('inactive', 'Inativa'),
    )

    nome = models.CharField(max_length=200)
    data = models.DateField()
    descricao = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='inactive')
    
    # Substitui 'params.modalityName'
    modalidade = models.ForeignKey(Modalidade, on_delete=models.PROTECT, null=True, blank=True)
    
    # Substitui 'params.participatingTeams'
    equipes_participantes = models.ManyToManyField(Equipe, blank=True, related_name='competicoes')

    # Campos que estavam em 'params'
    regras_descricao_extra = models.TextField(blank=True, null=True)
    tipo_pontuacao = models.CharField(max_length=100, blank=True, null=True)
    max_equipes = models.PositiveIntegerField(null=True, blank=True)
    
    # Configuração de Chaves (Bracket)
    TIPO_CHAVE_CHOICES = (
        ('mata_mata', 'Eliminatória Simples (Mata-Mata)'),
        ('pontos_corridos', 'Pontos Corridos (Todos contra Todos)'),
        ('grupos_mata_mata', 'Grupos + Mata-Mata'),
    )
    tipo_chave = models.CharField(max_length=30, choices=TIPO_CHAVE_CHOICES, default='mata_mata')
    url_transmissao = models.URLField(blank=True, null=True, help_text='Link para YouTube/Twitch')

    # Campos para controlar o Placar (baseado em pontos.js)
    ativa_no_placar = models.BooleanField(default=False)
    rodada_atual_placar = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.nome

# Modelo baseado em pontos.js (recordedScores) e placar.js (mockData)
class Pontuacao(models.Model):
    competicao = models.ForeignKey(Competicao, on_delete=models.CASCADE, related_name='pontuacoes')
    equipe = models.ForeignKey(Equipe, on_delete=models.CASCADE, related_name='pontuacoes')
    criterio = models.ForeignKey(Criterio, on_delete=models.CASCADE, related_name='pontuacoes')
    rodada = models.PositiveIntegerField()
    valor = models.IntegerField(default=0) # Ou FloatField se precisar de decimais

    class Meta:
        # Garante que não haja pontuação duplicada
        unique_together = ('competicao', 'equipe', 'criterio', 'rodada') 
    
    def __str__(self):
        return f"[{self.competicao.nome}] R{self.rodada}: {self.equipe.nome} - {self.criterio.nome}: {self.valor}"

# Modelo baseado em voto.js e placar.js (mockVotos)
class VotoPublico(models.Model):
    competicao = models.ForeignKey(Competicao, on_delete=models.CASCADE, related_name='votos')
    equipe = models.ForeignKey(Equipe, on_delete=models.CASCADE, related_name='votos')
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Voto para {self.equipe.nome} em {self.competicao.nome}"


# --- MODELOS DE COMPETIÇÃO E PARTIDAS (Fase 2) ---

class Partida(models.Model):
    STATUS_CHOICES = (
        ('agendada', 'Agendada'),
        ('andamento', 'Em Andamento'),
        ('finalizada', 'Finalizada'),
    )

    competicao = models.ForeignKey(Competicao, on_delete=models.CASCADE, related_name='partidas')
    rodada = models.PositiveIntegerField()
    numero_partida = models.PositiveIntegerField()
    
    equipe_a = models.ForeignKey(Equipe, on_delete=models.SET_NULL, null=True, blank=True, related_name='partidas_a')
    equipe_b = models.ForeignKey(Equipe, on_delete=models.SET_NULL, null=True, blank=True, related_name='partidas_b')
    
    vencedor = models.ForeignKey(Equipe, on_delete=models.SET_NULL, null=True, blank=True, related_name='vitorias')
    
    # Campo para chaveamento: Quem vencer esta, vai para onde?
    proxima_partida = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='partidas_origem')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='agendada')
    detalhes_resultado = models.TextField(blank=True, null=True) # JSON ou texto livre
    
    # Campos RNF-015 e RF-012
    observacoes_privadas_juiz = models.TextField(blank=True, null=True)
    finalizada_em = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['rodada', 'numero_partida']

    def __str__(self):
        ea = self.equipe_a.nome if self.equipe_a else "TBD"
        eb = self.equipe_b.nome if self.equipe_b else "TBD"
        return f"Partida {self.numero_partida} (R{self.rodada}): {ea} vs {eb}"


class Penalidade(models.Model):
    TIPO_CHOICES = (
        ('advertencia', 'Advertência'),
        ('perda_pontos', 'Perda de Pontos'),
        ('desclassificacao', 'Desclassificação'),
    )
    
    equipe = models.ForeignKey(Equipe, on_delete=models.CASCADE, related_name='penalidades')
    competicao = models.ForeignKey(Competicao, on_delete=models.CASCADE, related_name='penalidades_aplicadas', null=True) # Adicionado link direto
    partida = models.ForeignKey(Partida, on_delete=models.CASCADE, related_name='penalidades', null=True, blank=True)
    
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='advertencia')
    valor_pontos = models.IntegerField(default=0, help_text='Quantos pontos devem ser deduzidos (se aplicável)')
    motivo = models.TextField()
    registrado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.equipe.nome}"


class InspecaoTecnica(models.Model):
    """
    Checklist de Inspeção Técnica (RF-011)
    Controla se a equipe está apta a competir (RN-006)
    """
    competicao = models.ForeignKey(Competicao, on_delete=models.CASCADE, related_name='inspecoes')
    equipe = models.ForeignKey(Equipe, on_delete=models.CASCADE, related_name='inspecoes')
    
    # Checklist básico (pode ser expandido conforme necessidade)
    peso_ok = models.BooleanField(default=False, verbose_name="Peso dentro do limite")
    dimensoes_ok = models.BooleanField(default=False, verbose_name="Dimensões dentro do limite")
    seguranca_ok = models.BooleanField(default=False, verbose_name="Itens de segurança ok")
    
    observacoes = models.TextField(blank=True, null=True)
    aprovado = models.BooleanField(default=False, help_text="Se True, equipe pode entrar na chave (RN-006)")
    realizada_em = models.DateTimeField(auto_now=True)
    realizada_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        unique_together = ('competicao', 'equipe')

    def __str__(self):
        status = "APROVADO" if self.aprovado else "PENDENTE"
        return f"Inspeção {self.equipe.nome} - {status}"


# --- RF-012: MODELOS PARA SÚMULA DIGITAL ---

class Sumula(models.Model):
    STATUS_CHOICES = (
        ('rascunho', 'Rascunho'),
        ('validada', 'Validada'),
    )
    
    partida = models.OneToOneField(Partida, on_delete=models.CASCADE, related_name='sumula')
    juiz = models.ForeignKey(PerfilUsuario, on_delete=models.SET_NULL, null=True, related_name='sumulas_julgadas')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='rascunho')
    
    inicio_real = models.DateTimeField(blank=True, null=True)
    termino_real = models.DateTimeField(blank=True, null=True)
    observacoes_gerais = models.TextField(blank=True, null=True)
    
    criada_em = models.DateTimeField(auto_now_add=True)
    atualizada_em = models.DateTimeField(auto_now=True)
    
    validada_em = models.DateTimeField(blank=True, null=True)
    validada_por = models.ForeignKey(PerfilUsuario, on_delete=models.SET_NULL, null=True, blank=True, related_name='sumulas_validadas')

    def __str__(self):
        return f"Súmula Partida {self.partida.numero_partida}"


class ItemSumula(models.Model):
    sumula = models.ForeignKey(Sumula, on_delete=models.CASCADE, related_name='itens')
    equipe = models.ForeignKey(Equipe, on_delete=models.CASCADE)
    criterio = models.ForeignKey(Criterio, on_delete=models.CASCADE)
    
    valor = models.IntegerField(default=0)
    timestamp = models.DateTimeField(auto_now_add=True) # Momento exato do ponto
    observacao = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.equipe.nome} - {self.criterio.nome}: {self.valor}"


# --- RN-007: LOG DE AUDITORIA ---

class AuditLog(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    acao = models.CharField(max_length=50) # 'CREATE', 'UPDATE', 'DELETE'
    modelo = models.CharField(max_length=100)
    objeto_id = models.CharField(max_length=100)
    
    descricao = models.TextField(blank=True, null=True)
    dados_anteriores = models.JSONField(blank=True, null=True) # Requer DB compativel ou Django 3.1+
    dados_novos = models.JSONField(blank=True, null=True)
    
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)

    def __str__(self):
        return f"Audit {self.acao} {self.modelo} at {self.timestamp}"

# --- RF-018 e RF-019: Palpites ---

class Palpite(models.Model):
    usuario = models.ForeignKey(PerfilUsuario, on_delete=models.CASCADE, related_name='palpites')
    partida = models.ForeignKey(Partida, on_delete=models.CASCADE, related_name='palpites')
    vencedor_apostado = models.ForeignKey(Equipe, on_delete=models.CASCADE)
    acertou = models.BooleanField(null=True, blank=True)
    registrado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.usuario} - {self.partida}"


# --- RF-004: Desafios entre Instituições ---

class Desafio(models.Model):
    STATUS_CHOICES = (
        ('pendente', 'Pendente'),
        ('aceito', 'Aceito'),
        ('recusado', 'Recusado'),
        ('concluido', 'Concluído'),
    )
    instituicao_origem = models.ForeignKey(Instituicao, on_delete=models.CASCADE, related_name='desafios_enviados')
    instituicao_destino = models.ForeignKey(Instituicao, on_delete=models.CASCADE, related_name='desafios_recebidos')
    mensagem = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pendente')
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Desafio de {self.instituicao_origem} para {self.instituicao_destino}"


# --- RF-021: Patrocinadores Rotativos ---

class Patrocinador(models.Model):
    nome = models.CharField(max_length=200)
    logo = models.ImageField(upload_to='patrocinadores/')
    competicao = models.ForeignKey(Competicao, on_delete=models.CASCADE, null=True, blank=True, related_name='patrocinadores', help_text="Se vazio, é Patrocinador Global")
    
    def __str__(self):
        return self.nome


# --- RF-023: Certificados Automáticos ---

class Certificado(models.Model):
    TIPO_CHOICES = (
        ('participacao', 'Participação'),
        ('vencedor', 'Vencedor'),
        ('destaque', 'Destaque'),
    )
    competicao = models.ForeignKey(Competicao, on_delete=models.CASCADE, related_name='certificados')
    equipe = models.ForeignKey(Equipe, on_delete=models.CASCADE, related_name='certificados')
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='participacao')
    descricao_adicional = models.CharField(max_length=255, blank=True, null=True)
    
    arquivo_pdf = models.FileField(upload_to='certificados/', null=True, blank=True)
    gerado_em = models.DateTimeField(auto_now_add=True)
    
    enviado_email = models.BooleanField(default=False)
    enviado_em = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Certificado {self.get_tipo_display()} - {self.equipe.nome}"


# --- RF-022: MARKETPLACE ---

class AnuncioMarketplace(models.Model):
    TIPO_CHOICES = (
        ('venda', 'Venda'),
        ('troca', 'Troca'),
        ('procura', 'Procura'),
    )
    STATUS_CHOICES = (
        ('ativo', 'Ativo'),
        ('pausado', 'Pausado'),
        ('finalizado', 'Finalizado'),
    )
    
    equipe = models.ForeignKey(Equipe, on_delete=models.CASCADE, related_name='anuncios')
    titulo = models.CharField(max_length=200)
    descricao = models.TextField()
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='venda')
    
    preco = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Preço estimado (se venda)")
    imagem_principal = models.ImageField(upload_to='marketplace/', null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ativo')
    
    # Contato (RN-009: Opcional expor dados pessoais)
    contato_nome = models.CharField(max_length=200)
    contato_email = models.EmailField(blank=True, null=True)
    contato_telefone = models.CharField(max_length=20, blank=True, null=True)
    
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"[{self.get_tipo_display()}] {self.titulo} - {self.equipe.nome}"
