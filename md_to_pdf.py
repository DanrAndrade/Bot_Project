import os
import re
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, Table
from reportlab.lib.units import cm, inch
import urllib.parse
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY

def md_to_html(text):
    text = text.replace('&', '&amp;')
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
    return text

def create_pdf(input_md, output_pdf):
    # ABNT Margins: Top 3, Left 3, Bottom 2, Right 2
    doc = SimpleDocTemplate(output_pdf, pagesize=A4, 
                            rightMargin=2*cm, leftMargin=3*cm, 
                            topMargin=3*cm, bottomMargin=2*cm)
    
    styles = getSampleStyleSheet()
    
    # Text Body (ABNT: Arial/Helvetica 12, Spacing 1.5)
    styles.add(ParagraphStyle(name='ABNT_Body', parent=styles['Normal'], 
                             fontName='Helvetica', fontSize=12, 
                             leading=18, alignment=TA_JUSTIFY, spaceAfter=8))
    
    styles.add(ParagraphStyle(name='ABNT_Title', parent=styles['Normal'], 
                             fontName='Helvetica-Bold', fontSize=16, 
                             leading=22, alignment=TA_CENTER, spaceAfter=20, spaceBefore=40))
    
    styles.add(ParagraphStyle(name='ABNT_Section', parent=styles['Normal'], 
                             fontName='Helvetica-Bold', fontSize=14, 
                             leading=18, alignment=TA_JUSTIFY, spaceBefore=15, spaceAfter=10))

    styles.add(ParagraphStyle(name='ABNT_SubSection', parent=styles['Normal'], 
                             fontName='Helvetica-Bold', fontSize=12, 
                             leading=16, alignment=TA_JUSTIFY, spaceBefore=10, spaceAfter=5))
    
    styles.add(ParagraphStyle(name='ABNT_Caption', parent=styles['Normal'], 
                             fontName='Helvetica-Oblique', fontSize=10, 
                             leading=12, alignment=TA_CENTER, spaceBefore=5, spaceAfter=10))

    # List Styles
    styles.add(ParagraphStyle(name='ABNT_Bullet', parent=styles['ABNT_Body'], leftIndent=20))
    styles.add(ParagraphStyle(name='ABNT_Numbered', parent=styles['ABNT_Body'], leftIndent=20))

    story = []

    # Cover Page (Manual)
    story.append(Spacer(1, 2*cm))
    story.append(Paragraph("INSTITUTO FEDERAL DA BAHIA - CAMPUS EUNÁPOLIS", styles['ABNT_Title']))
    story.append(Spacer(1, 4*cm))
    story.append(Paragraph("<b>MANUAL DO USUÁRIO: PLATAFORMA BOTSCORE</b>", styles['ABNT_Title']))
    story.append(Spacer(1, 1*cm))
    story.append(Paragraph("Gestão de Competições de Robótica", styles['ABNT_Title']))
    story.append(Spacer(1, 10*cm))
    story.append(Paragraph("Eunápolis - BA <br/> 2025", styles['ABNT_Title']))
    story.append(PageBreak())

    with open(input_md, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    for line in lines:
        line = line.strip()
        if not line:
            story.append(Spacer(1, 0.2 * inch))
            continue


        # Image parsing: ![alt](file:///path)
        img_match = re.match(r'!\[(.*?)\]\((.*?)\)', line)
        if img_match:
            alt_text = img_match.group(1)
            raw_path = img_match.group(2).replace('file:///', '').replace('/', os.sep)
            img_path = urllib.parse.unquote(raw_path)
            if os.path.exists(img_path):
                img = Image(img_path, width=15*cm, height=10*cm, kind='proportional')
                story.append(img)
            else:
                story.append(Paragraph(f"[Imagem não encontrada: {img_path}]", styles['ABNT_Body']))
            continue

        # Basic Markdown Parsing
        if line.startswith('# '):
            story.append(Paragraph(md_to_html(line[2:]).upper(), styles['ABNT_Title']))
        elif line.startswith('## '):
            story.append(Paragraph(md_to_html(line[3:]), styles['ABNT_Section']))
        elif line.startswith('### '):
            story.append(Paragraph(md_to_html(line[4:]), styles['ABNT_SubSection']))
        elif line.startswith('---'):
            story.append(PageBreak())
        elif line.startswith('*') and line.endswith('*'):
            # Caption parsing
            story.append(Paragraph(md_to_html(line[1:-1]), styles['ABNT_Caption']))
        elif line.startswith('- ') or line.startswith('● '):
            text = md_to_html(line[2:])
            story.append(Paragraph(f"• {text}", styles['ABNT_Bullet']))
        elif re.match(r'^\d+\.', line):
            text = re.sub(r'^\d+\.\s*', '', line)
            num = line.split('.')[0]
            story.append(Paragraph(f"{num}. {md_to_html(text)}", styles['ABNT_Numbered']))
        else:
            story.append(Paragraph(md_to_html(line), styles['ABNT_Body']))

    doc.build(story)
    print(f"PDF ABNT criado com sucesso: {output_pdf}")

if __name__ == "__main__":
    md_path = r'c:\Users\Gabriel_Asafe\Desktop\PI FINAL\manual_usuario_botscore.md'
    pdf_path = r'c:\Users\Gabriel_Asafe\Desktop\PI FINAL\manual_usuario_botscore.pdf'
    create_pdf(md_path, pdf_path)
