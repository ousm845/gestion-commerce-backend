"""
Générateur de PDF pour les bulletins de paie
"""
import io
from datetime import datetime
from decimal import Decimal
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT


def generate_bulletin_pdf(bulletin):
    """
    Génère un PDF pour un bulletin de paie
    
    Args:
        bulletin: Objet BulletinPaie avec les données du bulletin
        
    Returns:
        bytes: Contenu du PDF
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=20*mm, bottomMargin=20*mm)
    
    # Contenu du document
    story = []
    styles = getSampleStyleSheet()
    
    # Styles personnalisés
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=18,
        alignment=TA_CENTER,
        spaceAfter=10
    )
    
    header_style = ParagraphStyle(
        'Header',
        parent=styles['Normal'],
        fontSize=12,
        alignment=TA_CENTER,
        spaceAfter=20
    )
    
    section_style = ParagraphStyle(
        'Section',
        parent=styles['Heading3'],
        fontSize=11,
        spaceBefore=10,
        spaceAfter=5
    )
    
    # En-tête
    story.append(Paragraph("BULLETIN DE PAIE", title_style))
    story.append(Paragraph(f"Période du {bulletin.periode_debut.strftime('%d/%m/%Y')} au {bulletin.periode_fin.strftime('%d/%m/%Y')}", header_style))
    story.append(Spacer(1, 10))
    
    # Informations employé
    salarie = bulletin.salarie
    user = salarie.user
    
    info_data = [
        ['Nom et Prénom:', user.get_full_name() or f"{user.last_name} {user.first_name}".strip()],
        ['Matricule:', f"EMP-{salarie.id:05d}"],
        ['Fonction:', getattr(salarie, 'poste', '') or salarie.type_contrat.nom if salarie.type_contrat else ''],
        ['Date d\'embauche:', salarie.date_embauche.strftime('%d/%m/%Y') if salarie.date_embauche else ''],
        ['Type de contrat:', salarie.type_contrat.nom if salarie.type_contrat else 'CDI'],
    ]
    
    info_table = Table(info_data, colWidths=[50*mm, 120*mm])
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 15))
    
    # Salaire
    story.append(Paragraph("Éléments du salaire", section_style))
    
    def format_montant(val):
        """Formate un montant en FCA"""
        if val is None:
            return "0"
        return f"{float(val):,.0f}".replace(",", " ")
    
    salaire_data = [
        ['Désignation', 'Base', 'Taux', 'Montant'],
        ['Salaire de base', '1', '', format_montant(bulletin.salaire_base)],
    ]
    
    if bulletin.heures_supplementaires and bulletin.heures_supplementaires > 0:
        salaire_data.append([
            'Heures supplémentaires',
            str(bulletin.heures_supplementaires),
            format_montant(bulletin.taux_heure_sup),
            format_montant(bulletin.heures_supplementaires * bulletin.taux_heure_sup)
        ])
    
    if bulletin.prime and bulletin.prime > 0:
        salaire_data.append(['Prime', '', '', format_montant(bulletin.prime)])
    
    if bulletin.prime_anciennete and bulletin.prime_anciennete > 0:
        salaire_data.append(['Prime d\'ancienneté', '', '', format_montant(bulletin.prime_anciennete)])
    
    if bulletin.indemnite_transport and bulletin.indemnite_transport > 0:
        salaire_data.append(['Indemnité transport', '', '', format_montant(bulletin.indemnite_transport)])
    
    if bulletin.indemnite_logement and bulletin.indemnite_logement > 0:
        salaire_data.append(['Indemnité logement', '', '', format_montant(bulletin.indemnite_logement)])
    
    # Total brut
    salaire_data.append(['', '', 'SALAIRE BRUT:', format_montant(bulletin.salaire_brut)])
    
    salaire_table = Table(salaire_data, colWidths=[70*mm, 25*mm, 25*mm, 40*mm])
    salaire_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('GRID', (0, 0), (-1, 0), 0.5, colors.black),
        ('LINEBELOW', (0, -1), (-1, -1), 1, colors.black),
    ]))
    story.append(salaire_table)
    story.append(Spacer(1, 10))
    
    # Retenues
    story.append(Paragraph("Retenues", section_style))
    
    retenues_data = [
        ['Désignation', 'Base', 'Taux', 'Montant'],
    ]
    
    if bulletin.cnps_employee and bulletin.cnps_employee > 0:
        taux_cnps = "5.6%"
        retenues_data.append(['CNPS - Employee', '', taux_cnps, format_montant(bulletin.cnps_employee)])
    
    if bulletin.impots_salaire and bulletin.impots_salaire > 0:
        retenues_data.append(['Impôt sur salaire', '', '', format_montant(bulletin.impots_salaire)])
    
    if bulletin.autres_retenues and bulletin.autres_retenues > 0:
        retenues_data.append(['Autres retenues', '', '', format_montant(bulletin.autres_retenues)])
    
    total_retenues = bulletin.cnps_employee + bulletin.impots_salaire + bulletin.autres_retenues
    retenues_data.append(['', '', 'TOTAL RETENUES:', format_montant(total_retenues)])
    
    retenues_table = Table(retenues_data, colWidths=[70*mm, 25*mm, 25*mm, 40*mm])
    retenues_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('GRID', (0, 0), (-1, 0), 0.5, colors.black),
        ('LINEBELOW', (0, -1), (-1, -1), 1, colors.black),
    ]))
    story.append(retenues_table)
    story.append(Spacer(1, 15))
    
    # Net à payer
    net_data = [
        ['', '', 'NET A PAYER:', format_montant(bulletin.net_a_payer) + ' FCA'],
    ]
    net_table = Table(net_data, colWidths=[120*mm, 40*mm])
    net_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('BACKGROUND', (0, 0), (-1, -1), colors.green),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(net_table)
    story.append(Spacer(1, 20))
    
    # Informations supplémentaires
    info_sup_data = [
        ['Date de paiement:', bulletin.date_paie.strftime('%d/%m/%Y') if bulletin.date_paie else ''],
        ['Statut:', bulletin.get_statut_display()],
    ]
    
    if bulletin.source_paiement:
        info_sup_data.append(['Source de paiement:', bulletin.source_paiement.nom])
    
    info_sup_table = Table(info_sup_data, colWidths=[50*mm, 120*mm])
    info_sup_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(info_sup_table)
    story.append(Spacer(1, 30))
    
    # Pied de page
    story.append(Paragraph(f"Document généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", 
                          ParagraphStyle('Footer', fontSize=8, alignment=TA_CENTER, textColor=colors.grey)))
    story.append(Paragraph("SyliDigit - Gestion Intégrée", 
                          ParagraphStyle('Footer', fontSize=8, alignment=TA_CENTER, textColor=colors.grey)))
    
    # Génération du PDF
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def send_bulletin_email(bulletin, email_to):
    """
    Envoie le bulletin de paie par email
    
    Args:
        bulletin: Objet BulletinPaie
        email_to: Adresse email du destinataire
        
    Returns:
        bool: True si l'email a été envoyé avec succès
    """
    from django.core.mail import send_mail
    from django.conf import settings
    from django.template.loader import render_to_string
    
    # Générer le PDF
    pdf_content = generate_bulletin_pdf(bulletin)
    
    # Préparer l'email
    salarie = bulletin.salarie
    user = salarie.user
    
    subject = f"Bulletin de paie - {bulletin.periode_fin.strftime('%B %Y')}"
    
    message = f"""Bonjour {user.get_full_name() or user.first_name},

Veuillez trouver ci-joint votre bulletin de paie pour la période du {bulletin.periode_debut.strftime('%d/%m/%Y')} au {bulletin.periode_fin.strftime('%d/%m/%Y')}.

Montant net à payer: {float(bulletin.net_a_payer):,.0f} FCA

Ce bulletin est également disponible sur votre espace personnel.

Cordialement,
La Direction
"""
    
    # Envoyer l'email avec le PDF en pièce jointe
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@sylidigit.com',
            recipient_list=[email_to],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Erreur lors de l'envoi de l'email: {e}")
        return False

