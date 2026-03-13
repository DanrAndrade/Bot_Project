from django.contrib import admin
from .models import (
    Modalidade, Criterio, Equipe, 
    Integrante, Competicao, Pontuacao, VotoPublico,
    Instituicao, PerfilUsuario, Partida, Penalidade
)

# Inline para Criterio (para aparecer dentro de Modalidade)
class CriterioInline(admin.TabularInline):
    model = Criterio
    extra = 1 # Quantos campos em branco mostrar
    verbose_name = "Critério de Pontuação"
    verbose_name_plural = "Critérios de Pontuação"


@admin.register(Modalidade)
class ModalidadeAdmin(admin.ModelAdmin):
    list_display = ('nome', 'status', 'num_rodadas')
    inlines = [CriterioInline] # Adiciona Criterios dentro de Modalidade
    search_fields = ('nome',)


# Inline para Integrante (para aparecer dentro de Equipe)
class IntegranteInline(admin.TabularInline):
    model = Integrante
    extra = 1
    verbose_name = "Integrante"
    verbose_name_plural = "Integrantes da Equipe"


@admin.register(Equipe)
class EquipeAdmin(admin.ModelAdmin):
    list_display = ('nome', 'lider', 'status')
    inlines = [IntegranteInline] # Adiciona Integrantes dentro de Equipe
    filter_horizontal = ('modalidades',) # UI melhor para ManyToMany
    search_fields = ('nome', 'lider')


@admin.register(Competicao)
class CompeticaoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'modalidade', 'data', 'status', 'ativa_no_placar')
    list_filter = ('status', 'data', 'modalidade', 'ativa_no_placar')
    filter_horizontal = ('equipes_participantes',) # UI melhor
    search_fields = ('nome', 'modalidade__nome')
    fieldsets = (
        (None, {
            'fields': ('nome', 'data', 'status', 'descricao')
        }),
        ('Configuração da Competição', {
            'fields': ('modalidade', 'equipes_participantes', 'regras_descricao_extra', 'tipo_pontuacao', 'max_equipes')
        }),
        ('Controle do Placar Público', {
            'fields': ('ativa_no_placar', 'rodada_atual_placar')
        }),
    )


# Registros simples para os modelos de "dados"
@admin.register(Pontuacao)
class PontuacaoAdmin(admin.ModelAdmin):
    list_display = ('competicao', 'equipe', 'criterio', 'rodada', 'valor')
    list_filter = ('competicao', 'rodada', 'equipe')
    search_fields = ('competicao__nome', 'equipe__nome', 'criterio__nome')


@admin.register(VotoPublico)
class VotoPublicoAdmin(admin.ModelAdmin): # <-- AQUI ESTAVA O ERRO
    list_display = ('competicao', 'equipe', 'timestamp')
    list_filter = ('competicao', 'equipe')


@admin.register(Instituicao)
class InstituicaoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'tipo', 'cidade', 'estado')
    list_filter = ('tipo', 'estado')
    search_fields = ('nome', 'cidade')


@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    list_display = ('user', 'tipo_usuario', 'instituicao')
    list_filter = ('tipo_usuario', 'instituicao')
    search_fields = ('user__username', 'user__email')


@admin.register(Partida)
class PartidaAdmin(admin.ModelAdmin):
    list_display = ('competicao', 'rodada', 'numero_partida', 'equipe_a', 'equipe_b', 'vencedor', 'status')
    list_filter = ('competicao', 'rodada', 'status')
    search_fields = ('competicao__nome', 'equipe_a__nome', 'equipe_b__nome')


@admin.register(Penalidade)
class PenalidadeAdmin(admin.ModelAdmin):
    list_display = ('equipe', 'tipo', 'valor_pontos', 'competicao', 'motivo')
    list_filter = ('competicao', 'tipo', 'equipe')
    search_fields = ('equipe__nome', 'motivo')