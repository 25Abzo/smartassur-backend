from datetime import timedelta
from decimal import Decimal
from io import BytesIO

from django.db.models import Sum
from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.platypus.paragraph import Paragraph

from apps.clients.models import Client
from apps.contrats.models import Contrat
from apps.paiements.models import Paiement

NAVY = colors.HexColor('#0F2D52')
BLUE = colors.HexColor('#1D5FA6')
WHITE = colors.white
GREY_TEXT = colors.HexColor('#333333')
LIGHT_BG = colors.HexColor('#F0F4F8')

MOIS_FR = [
    '', 'Janvier', 'Fevrier', 'Mars', 'Avril', 'Mai', 'Juin',
    'Juillet', 'Aout', 'Septembre', 'Octobre', 'Novembre', 'Decembre',
]


def _format_montant(montant):
    return f"{int(montant):,} FCFA".replace(',', ' ')


def _header_style():
    return ParagraphStyle(
        'Header', fontName='Helvetica-Bold', fontSize=18,
        textColor=WHITE, alignment=1, spaceAfter=2 * mm,
    )


def _section_title():
    return ParagraphStyle(
        'SectionTitle', fontName='Helvetica-Bold', fontSize=13,
        textColor=NAVY, spaceBefore=6 * mm, spaceAfter=3 * mm,
    )


def _kpi_style():
    return ParagraphStyle(
        'KPI', fontName='Helvetica', fontSize=10,
        textColor=GREY_TEXT, spaceAfter=1.5 * mm, leftIndent=5 * mm,
    )


def _build_data_table(header, rows, col_widths=None):
    data = [header] + rows
    if col_widths is None:
        col_widths = [17 * cm / len(header)] * len(header)
    table = Table(data, colWidths=col_widths)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('TEXTCOLOR', (0, 1), (-1, -1), GREY_TEXT),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, LIGHT_BG]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CCCCCC')),
        ('TOPPADDING', (0, 0), (-1, -1), 2 * mm),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2 * mm),
        ('LEFTPADDING', (0, 0), (-1, -1), 2 * mm),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    return table


def _niveau_risque(score):
    if score <= 30:
        return 'Sain'
    if score <= 60:
        return 'A surveiller'
    if score <= 74:
        return 'A risque'
    return 'Critique'


def generate_rapport_mensuel(annee, mois):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=1.5 * cm, bottomMargin=1.5 * cm,
    )

    now = timezone.now()
    debut_mois = now.replace(year=annee, month=mois, day=1, hour=0, minute=0, second=0, microsecond=0)
    if mois == 12:
        fin_mois = debut_mois.replace(year=annee + 1, month=1)
    else:
        fin_mois = debut_mois.replace(month=mois + 1)

    elements = []
    section_title = _section_title()
    kpi = _kpi_style()

    # Header
    header_data = [[Paragraph("SmartAssur - Rapport Mensuel", _header_style())]]
    header_table = Table(header_data, colWidths=[17 * cm])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), NAVY),
        ('TOPPADDING', (0, 0), (-1, -1), 8 * mm),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8 * mm),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 3 * mm))

    # Subtitle
    subtitle = ParagraphStyle(
        'Sub', fontName='Helvetica-Bold', fontSize=14,
        textColor=BLUE, alignment=1, spaceAfter=5 * mm,
    )
    elements.append(Paragraph(f"{MOIS_FR[mois]} {annee}", subtitle))

    # --- RESUME EXECUTIF ---
    elements.append(Paragraph("RESUME EXECUTIF", section_title))

    nouveaux_clients = Client.objects.filter(
        date_inscription__gte=debut_mois, date_inscription__lt=fin_mois,
    ).count()
    contrats_actifs = Contrat.objects.filter(statut='actif').count()

    paiements_mois = Paiement.objects.filter(
        date_paiement__gte=debut_mois, date_paiement__lt=fin_mois,
    )
    ca_mois = (
        paiements_mois.filter(statut='validé')
        .aggregate(total=Sum('montant_verse'))['total']
        or Decimal('0')
    )
    total_p = paiements_mois.count()
    en_attente_p = paiements_mois.filter(statut='en_attente').count()
    taux_impayes = round(en_attente_p / total_p * 100, 1) if total_p > 0 else 0
    clients_critiques = Client.objects.filter(score_risque__gte=75).count()

    for line in [
        f"\u2022  Nouveaux clients    : {nouveaux_clients}",
        f"\u2022  Contrats actifs     : {contrats_actifs}",
        f"\u2022  CA du mois          : {_format_montant(ca_mois)}",
        f"\u2022  Taux impayes        : {taux_impayes}%",
        f"\u2022  Clients critiques   : {clients_critiques}",
    ]:
        elements.append(Paragraph(line, kpi))

    # --- REPARTITION PAR RISQUE ---
    elements.append(Paragraph("REPARTITION PAR RISQUE", section_title))

    all_clients = Client.objects.all()
    total_clients = all_clients.count()
    sain = all_clients.filter(score_risque__lte=30).count()
    surveiller = all_clients.filter(score_risque__gt=30, score_risque__lte=60).count()
    risque = all_clients.filter(score_risque__gt=60, score_risque__lte=74).count()
    critique = all_clients.filter(score_risque__gt=74).count()

    for label, count in [
        ('Sain', sain), ('A surveiller', surveiller),
        ('A risque', risque), ('Critique', critique),
    ]:
        pct = round(count / total_clients * 100, 1) if total_clients > 0 else 0
        elements.append(Paragraph(
            f"{label:<18s} : {count} clients ({pct}%)", kpi,
        ))

    # --- TOP 5 CLIENTS A RISQUE ---
    elements.append(Paragraph("TOP 5 CLIENTS A RISQUE", section_title))

    top_clients = (
        Client.objects
        .select_related('user')
        .filter(score_risque__gte=50)
        .order_by('-score_risque')[:5]
    )
    top_rows = []
    for c in top_clients:
        nb_contrats = c.contrats.filter(statut='actif').count()
        dette = (
            Paiement.objects
            .filter(contrat__client=c, statut='en_attente')
            .aggregate(total=Sum('montant_verse'))['total']
            or Decimal('0')
        )
        top_rows.append([
            c.user.first_name + " " + c.user.last_name,
            str(c.score_risque),
            str(nb_contrats),
            _format_montant(dette),
        ])

    if top_rows:
        elements.append(_build_data_table(
            ['Nom', 'Score', 'Contrats', 'Dette'],
            top_rows,
            col_widths=[6 * cm, 3 * cm, 3 * cm, 5 * cm],
        ))
    else:
        elements.append(Paragraph("Aucun client a risque.", kpi))

    # --- PAIEMENTS DU MOIS ---
    elements.append(Paragraph("PAIEMENTS DU MOIS", section_title))

    paiements = (
        paiements_mois
        .select_related('contrat__client__user')
        .order_by('-date_paiement')[:20]
    )
    p_rows = []
    for p in paiements:
        p_rows.append([
            p.date_paiement.strftime('%d/%m/%Y'),
            p.contrat.client.user.first_name + " " + p.contrat.client.user.last_name,
            _format_montant(p.montant_verse),
            p.get_methode_display(),
            p.get_statut_display(),
        ])

    if p_rows:
        elements.append(_build_data_table(
            ['Date', 'Client', 'Montant', 'Methode', 'Statut'],
            p_rows,
            col_widths=[3 * cm, 4.5 * cm, 3.5 * cm, 3 * cm, 3 * cm],
        ))
    else:
        elements.append(Paragraph("Aucun paiement ce mois.", kpi))

    # Footer
    elements.append(Spacer(1, 10 * mm))
    footer = ParagraphStyle(
        'Footer', fontName='Helvetica', fontSize=8,
        textColor=colors.HexColor('#999999'), alignment=1,
    )
    elements.append(Paragraph(
        f"Genere le {now.strftime('%d/%m/%Y')}  |  SmartAssur \u00a9 {now.year} - Force N",
        footer,
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer
