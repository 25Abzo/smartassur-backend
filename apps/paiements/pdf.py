from io import BytesIO

from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.platypus import SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.platypus.paragraph import Paragraph
from reportlab.lib.styles import ParagraphStyle

NAVY = colors.HexColor('#0F2D52')
BLUE = colors.HexColor('#1D5FA6')
LIGHT_BG = colors.HexColor('#F0F4F8')
WHITE = colors.white


def _format_montant(montant):
    return f"{int(montant):,} FCFA".replace(',', ' ')


def _niveau_risque(score):
    if score <= 30:
        return 'Sain'
    if score <= 60:
        return 'A surveiller'
    if score <= 74:
        return 'A risque'
    return 'Critique'


def _header_style():
    return ParagraphStyle(
        'Header', fontName='Helvetica-Bold', fontSize=18,
        textColor=WHITE, alignment=1, spaceAfter=2 * mm,
    )


def _section_title_style():
    return ParagraphStyle(
        'SectionTitle', fontName='Helvetica-Bold', fontSize=11,
        textColor=NAVY, spaceBefore=4 * mm, spaceAfter=2 * mm,
    )


def _normal_style():
    return ParagraphStyle(
        'Normal', fontName='Helvetica', fontSize=10,
        textColor=colors.HexColor('#333333'), spaceAfter=1.5 * mm,
    )


def _build_section_table(rows):
    table = Table(rows, colWidths=[5 * cm, 10 * cm])
    table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), NAVY),
        ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#333333')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3 * mm),
        ('TOPPADDING', (0, 0), (-1, -1), 1 * mm),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    return table


def generate_recu_paiement(paiement):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=1.5 * cm, bottomMargin=1.5 * cm,
    )

    contrat = paiement.contrat
    client = contrat.client
    user = client.user
    now = timezone.now()
    numero_recu = f"REC-{now.year}-{paiement.id:05d}"

    elements = []

    # Header
    header_data = [[Paragraph("SmartAssur - Force N", _header_style())]]
    header_table = Table(header_data, colWidths=[17 * cm])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), NAVY),
        ('TOPPADDING', (0, 0), (-1, -1), 8 * mm),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8 * mm),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 5 * mm))

    # Title
    title_style = ParagraphStyle(
        'Title', fontName='Helvetica-Bold', fontSize=16,
        textColor=BLUE, alignment=1, spaceAfter=2 * mm,
    )
    elements.append(Paragraph("RECU DE PAIEMENT", title_style))

    subtitle_style = ParagraphStyle(
        'Subtitle', fontName='Helvetica', fontSize=10,
        textColor=colors.HexColor('#666666'), alignment=1, spaceAfter=4 * mm,
    )
    date_str = now.strftime('%d/%m/%Y')
    elements.append(Paragraph(f"N\u00b0 : {numero_recu}  |  Date : {date_str}", subtitle_style))

    # Separator
    sep_data = [['', '']]
    sep_table = Table(sep_data, colWidths=[17 * cm])
    sep_table.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, -1), 1, BLUE),
    ]))
    elements.append(sep_table)
    elements.append(Spacer(1, 3 * mm))

    section_title = _section_title_style()
    normal = _normal_style()

    # Client
    elements.append(Paragraph("CLIENT", section_title))
    elements.append(_build_section_table([
        ['Nom', f"{user.first_name} {user.last_name}"],
        ['Email', user.email],
        ['Telephone', client.telephone],
    ]))
    elements.append(Spacer(1, 2 * mm))

    # Contrat
    elements.append(Paragraph("CONTRAT", section_title))
    elements.append(_build_section_table([
        ['Numero', contrat.numero],
        ['Type', contrat.type_assurance.label],
        [
            'Periode',
            f"{contrat.date_debut.strftime('%d/%m/%Y')} -> {contrat.date_fin.strftime('%d/%m/%Y')}",
        ],
    ]))
    elements.append(Spacer(1, 2 * mm))

    # Paiement
    elements.append(Paragraph("PAIEMENT", section_title))
    statut_display = paiement.get_statut_display()
    if paiement.statut == 'validé':
        statut_display += ' \u2713'
    elements.append(_build_section_table([
        ['Montant verse', _format_montant(paiement.montant_verse)],
        ['Methode', paiement.get_methode_display()],
        ['Statut', statut_display],
    ]))
    elements.append(Spacer(1, 2 * mm))

    # Separator
    elements.append(sep_table)
    elements.append(Spacer(1, 3 * mm))

    # Score risque
    score = client.score_risque
    niveau = _niveau_risque(score)
    score_style = ParagraphStyle(
        'Score', fontName='Helvetica-Bold', fontSize=11,
        textColor=BLUE, alignment=1, spaceAfter=4 * mm,
    )
    elements.append(Paragraph(
        f"Score de risque client : {score} ({niveau})", score_style,
    ))

    # Footer
    elements.append(Spacer(1, 8 * mm))
    footer_style = ParagraphStyle(
        'Footer', fontName='Helvetica', fontSize=8,
        textColor=colors.HexColor('#999999'), alignment=1,
    )
    heure_str = now.strftime('%Hh%M')
    elements.append(Paragraph(
        f"Document genere le {date_str} a {heure_str}", footer_style,
    ))
    elements.append(Paragraph(
        f"SmartAssur \u00a9 {now.year} - Force N", footer_style,
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer
