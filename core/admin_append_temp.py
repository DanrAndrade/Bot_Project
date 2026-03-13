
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
