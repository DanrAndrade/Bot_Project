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
    
    # Substitui 'associatedModalities'
    modalidades = models.ManyToManyField(Modalidade, blank=True, related_name='equipes')

    def __str__(self):
        return self.nome

# Modelo baseado no array 'members' dentro de equipes.js
class Integrante(models.Model):
    equipe = models.ForeignKey(Equipe, related_name='integrantes', on_delete=models.CASCADE)
    nome = models.CharField(max_length=200)
    matricula_id = models.CharField(max_length=100, blank=True, null=True)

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