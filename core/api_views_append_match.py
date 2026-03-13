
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
            # Lógica simples: Se for a primeira vaga, vai pra A, se A ja tem, vai pra B?
            # Ou o chaveamento já define de onde vem?
            # Vamos assumir que o chaveamento define Slots fixos, mas aqui estamos só movendo o time.
            # Preciso saber se o vencedor vai ser A ou B na próxima.
            # Por enquanto, preenche o primeiro slot vazio.
            if not prox.equipe_a:
                prox.equipe_a = vencedor
            elif not prox.equipe_b:
                prox.equipe_b = vencedor
            else:
                 # Se ambos cheios, algo de errado não está certo, ou é update.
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
