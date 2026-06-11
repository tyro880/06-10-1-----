import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def generate_diagnosis_pdf(report_data: dict) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    elements = []

    title_style = ParagraphStyle('Title', parent=styles['Title'], fontSize=18)
    elements.append(Paragraph(report_data.get("report_title", "Diagnosis Report"), title_style))
    elements.append(Spacer(1, 1*cm))

    diagnosis = report_data.get("diagnosis_result", {})
    data = [
        ["Primary Diagnosis", str(diagnosis.get("primary_diagnosis", "N/A"))],
        ["Confidence", f"{(diagnosis.get('confidence', 0) * 100):.1f}%"],
    ]
    differentials = diagnosis.get("differential_diagnoses", [])
    for i, d in enumerate(differentials):
        data.append([f"Differential #{i+1}", f"{d.get('disease', 'N/A')} ({(d.get('confidence', 0)*100):.1f}%)"])

    table = Table(data, colWidths=[6*cm, 10*cm])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 1*cm))

    recommendations = report_data.get("recommendations", {})
    elements.append(Paragraph("Recommendations", styles['Heading2']))
    for key, value in recommendations.items():
        if isinstance(value, list):
            for item in value:
                elements.append(Paragraph(f"  - {item}", styles['Normal']))
        else:
            elements.append(Paragraph(f"{key}: {value}", styles['Normal']))

    doc.build(elements)
    return buffer.getvalue()
