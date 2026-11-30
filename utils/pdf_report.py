import io
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def generate_risk_pdf(location_name, state, coords, params, result):
    """Generate a structured PDF coastal risk assessment report and return bytes."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleCustom", parent=styles["Title"], textColor=colors.HexColor("#0c4a6e"), fontSize=18, spaceAfter=6
    )
    heading_style = ParagraphStyle(
        "HeadingCustom", parent=styles["Heading2"], textColor=colors.HexColor("#0369a1"), fontSize=13, spaceBefore=12, spaceAfter=6
    )
    normal = styles["Normal"]
    disclaimer_style = ParagraphStyle(
        "Disclaimer", parent=styles["Normal"], textColor=colors.HexColor("#991b1b"), fontSize=9, spaceBefore=10
    )

    elements = []
    elements.append(Paragraph("AI-Based Coastal Risk Mapping — Assessment Report", title_style))
    elements.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", normal))
    elements.append(Spacer(1, 10))

    # Location & Prediction Summary Table
    risk_color = (
        colors.HexColor("#dc2626") if result["risk_level"] == "High Risk"
        else (colors.HexColor("#d97706") if result["risk_level"] == "Medium Risk" else colors.HexColor("#16a34a"))
    )

    summary_data = [
        ["Selected Location", f"{location_name} ({state})"],
        ["Map Coordinates (Lat, Lon)", f"{coords[0]:.4f}, {coords[1]:.4f}"],
        ["Predicted Risk Level", result["risk_level"]],
        ["AI Confidence / Probability", f"{result['risk_probability']}%"],
        ["Model Algorithm", f"Random Forest Classifier (Test Accuracy: {result.get('model_accuracy', 85)}%)"],
    ]
    summary_table = Table(summary_data, colWidths=[180, 330])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#e0f2fe")),
        ("TEXTCOLOR", (1, 2), (1, 2), risk_color),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 2), (1, 2), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#94a3b8")),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(summary_table)

    # Environmental Inputs
    elements.append(Paragraph("Environmental Input Parameters", heading_style))
    param_data = [
        ["Parameter", "Value"],
        ["Coastal Elevation", f"{params['coastal_elevation']} m"],
        ["Distance from Coastline", f"{params['distance_from_coastline']} km"],
        ["Rainfall Intensity", f"{params['rainfall_intensity']} mm/year"],
        ["Sea-Level Rise Indicator", f"{params['sea_level_rise']} mm/year"],
        ["Coastal Erosion Rate", f"{params['coastal_erosion_rate']} m/year"],
        ["Population Density", f"{int(params['population_density'])} people/km²"],
        ["Historical Flood Frequency", f"{int(params['historical_flood_frequency'])} events/decade"],
    ]
    param_table = Table(param_data, colWidths=[240, 270])
    param_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0c4a6e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(param_table)

    # Contributing Risk Factors
    elements.append(Paragraph("Key Contributing Risk Factors", heading_style))
    for factor in result["contributing_factors"]:
        elements.append(Paragraph(f"• {factor}", normal))

    # Recommendations
    elements.append(Paragraph("Risk Reduction Recommendations", heading_style))
    for rec in result["recommendations"]:
        elements.append(Paragraph(f"• {rec}", normal))

    # Disclaimer
    elements.append(Spacer(1, 14))
    elements.append(Paragraph(
        "<b>Disclaimer:</b> This report contains simulated AI predictions generated for academic and demonstration "
        "purposes only. It is NOT an official disaster warning or government coastal hazard advisory.",
        disclaimer_style,
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
