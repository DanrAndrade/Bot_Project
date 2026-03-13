"""
Serviço de geração de certificados em PDF (RF-023)
Utiliza ReportLab para criar certificados personalizados
"""
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from django.core.files.base import ContentFile
from django.core.mail import EmailMessage
from django.conf import settings
import io
from datetime import datetime


class CertificateGenerator:
    """Gerador de certificados PDF"""
    
    @staticmethod
    def gerar_certificado(certificado):
        """
        Gera o PDF do certificado
        
        Args:
            certificado: Instância do modelo Certificado
        """
        # Criar buffer para o PDF
        buffer = io.BytesIO()
        
        # Criar canvas em paisagem (landscape)
        p = canvas.Canvas(buffer, pagesize=landscape(A4))
        width, height = landscape(A4)
        
        # Configurar fonte
        p.setFont("Helvetica-Bold", 36)
        
        # Título
        p.drawCentredString(width/2, height - 4*cm, "CERTIFICADO")
        
        # Subtítulo
        p.setFont("Helvetica", 18)
        tipo_display = certificado.get_tipo_display()
        p.drawCentredString(width/2, height - 6*cm, f"de {tipo_display}")
        
        # Texto principal
        p.setFont("Helvetica", 14)
        texto = f"Certificamos que a equipe"
        p.drawCentredString(width/2, height - 9*cm, texto)
        
        # Nome da equipe (destaque)
        p.setFont("Helvetica-Bold", 24)
        p.drawCentredString(width/2, height - 11*cm, certificado.equipe.nome)
        
        # Continuação do texto
        p.setFont("Helvetica", 14)
        if certificado.tipo == 'participacao':
            texto2 = f"participou da competição"
        elif certificado.tipo in ['1_lugar', '2_lugar', '3_lugar']:
            texto2 = f"conquistou o {tipo_display} na competição"
        else:
            texto2 = f"recebeu o prêmio de {tipo_display} na competição"
        
        p.drawCentredString(width/2, height - 13*cm, texto2)
        
        # Nome da competição
        p.setFont("Helvetica-Bold", 18)
        p.drawCentredString(width/2, height - 15*cm, certificado.competicao.nome)
        
        # Data
        p.setFont("Helvetica", 12)
        data_competicao = certificado.competicao.data.strftime("%d de %B de %Y")
        p.drawCentredString(width/2, height - 17*cm, f"realizada em {data_competicao}")
        
        # Descrição adicional (se houver)
        if certificado.descricao_adicional:
            p.setFont("Helvetica-Oblique", 11)
            p.drawCentredString(width/2, height - 18.5*cm, certificado.descricao_adicional)
        
        # Rodapé com logos de patrocinadores (se houver)
        from core.models import Patrocinador
        patrocinadores = Patrocinador.objects.filter(
            competicao=certificado.competicao
        ) | Patrocinador.objects.filter(competicao__isnull=True)
        
        if patrocinadores.exists():
            p.setFont("Helvetica", 10)
            p.drawCentredString(width/2, 3*cm, "Patrocinadores:")
            # Aqui você pode adicionar logos dos patrocinadores
        
        # Data de emissão
        p.setFont("Helvetica", 9)
        data_emissao = datetime.now().strftime("%d/%m/%Y")
        p.drawString(2*cm, 1*cm, f"Emitido em: {data_emissao}")
        
        # Finalizar PDF
        p.showPage()
        p.save()
        
        # Salvar no modelo
        buffer.seek(0)
        filename = f"certificado_{certificado.equipe.nome.replace(' ', '_')}_{certificado.tipo}.pdf"
        certificado.arquivo_pdf.save(filename, ContentFile(buffer.read()), save=True)
        
        buffer.close()
        
        return certificado
    
    @staticmethod
    def enviar_por_email(certificado):
        """
        Envia o certificado por email para os membros da equipe
        
        Args:
            certificado: Instância do modelo Certificado
        """
        if not certificado.arquivo_pdf:
            raise ValueError("Certificado não possui PDF gerado")
        
        # Coletar emails dos integrantes da equipe
        emails = []
        for integrante in certificado.equipe.integrantes.all():
            if integrante.email:
                emails.append(integrante.email)
        
        if not emails:
            raise ValueError("Nenhum email encontrado para os integrantes da equipe")
        
        # Preparar email
        assunto = f"Certificado - {certificado.competicao.nome}"
        mensagem = f"""
Olá, equipe {certificado.equipe.nome}!

Segue em anexo o certificado de {certificado.get_tipo_display()} 
referente à competição {certificado.competicao.nome}.

Parabéns pela participação!

Atenciosamente,
Equipe BotScore
        """
        
        email = EmailMessage(
            subject=assunto,
            body=mensagem,
            from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@botscore.com',
            to=emails
        )
        
        # Anexar PDF
        certificado.arquivo_pdf.seek(0)
        email.attach(
            certificado.arquivo_pdf.name,
            certificado.arquivo_pdf.read(),
            'application/pdf'
        )
        
        # Enviar
        email.send()
        
        return True
