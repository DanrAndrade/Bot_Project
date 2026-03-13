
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
