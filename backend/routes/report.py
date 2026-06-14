import os
from flask import Blueprint, jsonify, send_file, current_app
from models import Scan
from extensions import db
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image as RLImage, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from datetime import datetime
import uuid

report_bp = Blueprint('report', __name__, url_prefix='/api')


def hex_color(h):
    h = h.lstrip('#')
    return colors.Color(*[int(h[i:i+2], 16)/255 for i in (0, 2, 4)])


BLUE_DARK = hex_color('#1e3a5f')
BLUE_MED = hex_color('#2563eb')
RED_ALERT = hex_color('#dc2626')
GREEN_OK = hex_color('#16a34a')
GRAY_LIGHT = hex_color('#f1f5f9')
GRAY_MED = hex_color('#64748b')
WHITE = colors.white


def generate_pdf_report(scan: Scan, save_path: str):
    doc = SimpleDocTemplate(
        save_path,
        pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )
    styles = getSampleStyleSheet()
    story = []
    W, H = A4

    # ── Header ──────────────────────────────────────────────
    header_style = ParagraphStyle(
        'Header', fontSize=22, fontName='Helvetica-Bold',
        textColor=WHITE, alignment=TA_CENTER, spaceAfter=2
    )
    sub_style = ParagraphStyle(
        'Sub', fontSize=10, fontName='Helvetica',
        textColor=WHITE, alignment=TA_CENTER
    )
    header_data = [
        [Paragraph('PneumoScan AI', header_style)],
        [Paragraph('Chest X-Ray Analysis Report', sub_style)],
    ]
    header_table = Table(header_data, colWidths=[W - 4*cm])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BLUE_DARK),
        ('ROUNDEDCORNERS', [8]),
        ('TOPPADDING', (0, 0), (-1, -1), 14),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 14),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 0.5*cm))

    # ── Report meta ─────────────────────────────────────────
    story.append(Paragraph(
        f"<b>Report Generated:</b> {datetime.utcnow().strftime('%d %B %Y, %I:%M %p UTC')}  |  "
        f"<b>Report ID:</b> RPT-{scan.id:05d}",
        ParagraphStyle('meta', fontSize=8, textColor=GRAY_MED,
                       alignment=TA_CENTER)
    ))
    story.append(HRFlowable(width="100%", thickness=1,
                 color=GRAY_MED, spaceAfter=8))

    # ── Patient info ─────────────────────────────────────────
    story.append(Paragraph("Patient Information", ParagraphStyle(
        'sec', fontSize=13, fontName='Helvetica-Bold', textColor=BLUE_DARK, spaceAfter=6
    )))
    patient_data = [
        ['Patient Name', scan.patient_name or 'N/A',
         'Scan Date', scan.scan_date.strftime('%d %B %Y')],
        ['Age',  str(scan.patient_age) + ' yrs' if scan.patient_age else 'N/A',
         'Gender', scan.patient_gender or 'N/A'],
        ['Scan ID', f'SCN-{scan.id:05d}', 'Status', 'Completed'],
    ]
    pt = Table(patient_data, colWidths=[4*cm, 7*cm, 3.5*cm, 3.5*cm])
    pt.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), GRAY_LIGHT),
        ('BACKGROUND', (2, 0), (2, -1), GRAY_LIGHT),
        ('FONTNAME',   (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME',   (2, 0), (2, -1), 'Helvetica-Bold'),
        ('FONTSIZE',   (0, 0), (-1, -1), 10),
        ('GRID',       (0, 0), (-1, -1), 0.5, GRAY_MED),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [WHITE, GRAY_LIGHT]),
        ('PADDING',    (0, 0), (-1, -1), 7),
        ('VALIGN',     (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(pt)
    story.append(Spacer(1, 0.4*cm))

    # ── Result box ───────────────────────────────────────────
    is_pneumonia = scan.prediction == 'PNEUMONIA'
    result_color = RED_ALERT if is_pneumonia else GREEN_OK
    result_label = 'PNEUMONIA DETECTED' if is_pneumonia else 'NORMAL'

    res_style = ParagraphStyle(
        'res', fontSize=20, fontName='Helvetica-Bold',
        textColor=WHITE, alignment=TA_CENTER
    )
    conf_style = ParagraphStyle(
        'conf', fontSize=13, fontName='Helvetica',
        textColor=WHITE, alignment=TA_CENTER
    )
    res_data = [
        [Paragraph('AI DIAGNOSIS RESULT', ParagraphStyle(
            'rl', fontSize=9, fontName='Helvetica', textColor=WHITE, alignment=TA_CENTER
        ))],
        [Paragraph(result_label, res_style)],
        [Paragraph(f'Confidence: {scan.confidence:.1f}%', conf_style)],
    ]
    rt = Table(res_data, colWidths=[W - 4*cm])
    rt.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), result_color),
        ('TOPPADDING',    (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(rt)
    story.append(Spacer(1, 0.4*cm))

    # ── Confidence breakdown ──────────────────────────────────
    story.append(Paragraph("Confidence Breakdown", ParagraphStyle(
        'sec', fontSize=13, fontName='Helvetica-Bold', textColor=BLUE_DARK, spaceAfter=6
    )))
    prob_data = [
        ['Finding', 'Probability', 'Status'],
        ['Normal',    f"{scan.normal_prob:.1f}%",
         'Clear' if not is_pneumonia else 'Low'],
        ['Pneumonia', f"{scan.pneumonia_prob:.1f}%",
         'Detected' if is_pneumonia else 'Not Detected'],
    ]
    probt = Table(prob_data, colWidths=[6*cm, 5*cm, 7*cm])
    probt.setStyle(TableStyle([
        ('BACKGROUND',  (0, 0), (-1, 0), BLUE_DARK),
        ('TEXTCOLOR',   (0, 0), (-1, 0), WHITE),
        ('FONTNAME',    (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE',    (0, 0), (-1, -1), 11),
        ('GRID',        (0, 0), (-1, -1), 0.5, GRAY_MED),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, GRAY_LIGHT]),
        ('ALIGN',       (0, 0), (-1, -1), 'CENTER'),
        ('PADDING',     (0, 0), (-1, -1), 8),
    ]))
    story.append(probt)
    story.append(Spacer(1, 0.4*cm))

    # ── X-Ray image + Grad-CAM ────────────────────────────────
    upload_dir = current_app.config['UPLOAD_FOLDER']
    img_path = os.path.join(upload_dir, scan.image_path)
    gc_path = os.path.join(
        upload_dir, scan.gradcam_path) if scan.gradcam_path else None

    images_row = []
    if os.path.exists(img_path):
        images_row.append([
            Paragraph('Original X-Ray', ParagraphStyle('ic', fontSize=9, fontName='Helvetica-Bold',
                                                       textColor=BLUE_DARK, alignment=TA_CENTER)),
            RLImage(img_path, width=8*cm, height=8*cm, kind='proportional')
        ])
    if gc_path and os.path.exists(gc_path):
        images_row.append([
            Paragraph('Grad-CAM Heatmap', ParagraphStyle('ic', fontSize=9, fontName='Helvetica-Bold',
                                                         textColor=BLUE_DARK, alignment=TA_CENTER)),
            RLImage(gc_path, width=8*cm, height=8*cm, kind='proportional')
        ])

    if images_row:
        story.append(Paragraph("Radiograph Analysis", ParagraphStyle(
            'sec', fontSize=13, fontName='Helvetica-Bold', textColor=BLUE_DARK, spaceAfter=6
        )))
        cols = len(images_row)
        cell_w = (W - 4*cm) / cols
        img_table_data = [[item[0] for item in images_row],
                          [item[1] for item in images_row]]
        img_table = Table(img_table_data, colWidths=[cell_w]*cols)
        img_table.setStyle(TableStyle([
            ('ALIGN',       (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN',      (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID',        (0, 0), (-1, -1), 0.3, GRAY_MED),
            ('BACKGROUND',  (0, 0), (-1, -1), GRAY_LIGHT),
            ('PADDING',     (0, 0), (-1, -1), 8),
        ]))
        story.append(img_table)
        story.append(Spacer(1, 0.4*cm))

    # ── AI Summary ───────────────────────────────────────────
    story.append(Paragraph("AI Medical Summary", ParagraphStyle(
        'sec', fontSize=13, fontName='Helvetica-Bold', textColor=BLUE_DARK, spaceAfter=6
    )))
    summary_para = Paragraph(
        scan.ai_summary or 'No summary available.',
        ParagraphStyle('sum', fontSize=11, leading=16, alignment=TA_JUSTIFY,
                       textColor=colors.black)
    )
    sum_table = Table([[summary_para]], colWidths=[W - 4*cm])
    sum_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), GRAY_LIGHT),
        ('LEFTPADDING',  (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING',   (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('BOX', (0, 0), (-1, -1), 1, BLUE_MED),
    ]))
    story.append(sum_table)
    story.append(Spacer(1, 0.3*cm))

    # ── Disclaimer ───────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=0.5, color=GRAY_MED))
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph(
        "<b>Disclaimer:</b> This report is generated by an AI system and is intended for "
        "informational purposes only. It does not replace professional medical advice, diagnosis, "
        "or treatment. Always seek the guidance of a qualified healthcare provider.",
        ParagraphStyle('disc', fontSize=8, textColor=GRAY_MED,
                       alignment=TA_JUSTIFY)
    ))

    doc.build(story)
    return save_path


@report_bp.route('/report/<int:scan_id>', methods=['GET'])
def download_report(scan_id):
    scan = Scan.query.get_or_404(scan_id)
    reports_dir = current_app.config['REPORTS_FOLDER']

    if scan.report_path and os.path.exists(os.path.join(reports_dir, scan.report_path)):
        return send_file(
            os.path.join(reports_dir, scan.report_path),
            as_attachment=True,
            download_name=f"PneumoScan_Report_{scan.patient_name}_{scan.scan_date.strftime('%Y%m%d')}.pdf"
        )

    # Generate fresh
    report_filename = f"report_{scan.id}_{uuid.uuid4().hex[:8]}.pdf"
    report_path = os.path.join(reports_dir, report_filename)

    try:
        generate_pdf_report(scan, report_path)
        scan.report_path = report_filename
        db.session.commit()
        return send_file(
            report_path, as_attachment=True,
            download_name=f"PneumoScan_Report_{scan.patient_name}_{scan.scan_date.strftime('%Y%m%d')}.pdf"
        )
    except Exception as e:
        return jsonify({'error': f'Report generation failed: {str(e)}'}), 500
