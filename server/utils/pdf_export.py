"""
PDF export for exam results using ReportLab.
"""
import io
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER


def export_results_pdf(exam_name: str, records: list[dict]) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            topMargin=2*cm, bottomMargin=2*cm,
                            leftMargin=2*cm, rightMargin=2*cm)
    styles = getSampleStyleSheet()
    story = []

    title_style = ParagraphStyle('Title', parent=styles['Title'],
                                 fontSize=16, alignment=TA_CENTER, spaceAfter=12,
                                 textColor=colors.HexColor('#6366F1'))
    story.append(Paragraph(f'Exam Results: {exam_name}', title_style))
    story.append(Spacer(1, 0.5*cm))

    headers = ['No.', 'Student ID', 'Name', 'Obj. Score', 'Subj. Score', 'Total', 'Status']
    data = [headers]
    for i, r in enumerate(records, 1):
        data.append([
            str(i),
            r.get('student_no', ''),
            r.get('student_name', ''),
            str(r.get('objective_score', 0)),
            str(r.get('subjective_score', 0)),
            str(r.get('total_score', 0)),
            r.get('status', ''),
        ])

    col_widths = [1.2*cm, 3.5*cm, 4*cm, 3*cm, 3*cm, 2.5*cm, 3*cm]
    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6366F1')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8F7FF')]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E5E7EB')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(table)
    doc.build(story)
    buf.seek(0)
    return buf.read()
