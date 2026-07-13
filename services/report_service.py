import os
import csv
import pandas as pd
from typing import List, Dict, Any, Optional
from datetime import datetime

# Handle optional Excel styling
EXCEL_STYLING_AVAILABLE = False
try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    EXCEL_STYLING_AVAILABLE = True
except ImportError:
    pass

# Handle optional PDF generation
PDF_AVAILABLE = False
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    PDF_AVAILABLE = True
except ImportError:
    pass

REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'reports')
os.makedirs(REPORTS_DIR, exist_ok=True)

def generate_csv_report(data: List[Dict[str, Any]], filename: str = "batch_prediction_results.csv") -> str:
    """Generates a standard CSV report and returns the absolute file path."""
    filepath = os.path.join(REPORTS_DIR, filename)
    if not data:
        return filepath
        
    keys = data[0].keys()
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(data)
    return filepath

def generate_excel_report(data: List[Dict[str, Any]], filename: str = "batch_prediction_results.xlsx") -> str:
    """Generates a styled corporate Excel report and returns the absolute file path."""
    filepath = os.path.join(REPORTS_DIR, filename)
    if not data:
        return filepath

    # Fallback to basic pandas if openpyxl styling is not loaded
    if not EXCEL_STYLING_AVAILABLE:
        df = pd.DataFrame(data)
        df.to_excel(filepath, index=False)
        return filepath

    # Styled workbook using openpyxl
    wb = Workbook()
    ws = wb.active
    ws.title = "Retention Risk Summary"
    ws.views.sheetView[0].showGridLines = True

    # Styles configuration
    font_family = "Segoe UI"
    header_fill = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid") # Dark Navy Blue
    header_font = Font(name=font_family, size=11, bold=True, color="FFFFFF")
    data_font = Font(name=font_family, size=11)
    
    red_fill = PatternFill(start_color="FFD6D6", end_color="FFD6D6", fill_type="solid") # Light red
    yellow_fill = PatternFill(start_color="FFF3CD", end_color="FFF3CD", fill_type="solid") # Light yellow
    green_fill = PatternFill(start_color="D4EDDA", end_color="D4EDDA", fill_type="solid") # Light green
    
    thin_border = Border(
        left=Side(style='thin', color='DDDDDD'),
        right=Side(style='thin', color='DDDDDD'),
        top=Side(style='thin', color='DDDDDD'),
        bottom=Side(style='thin', color='DDDDDD')
    )

    # Columns configuration
    headers = list(data[0].keys())
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Fill data rows
    for row_num, row_data in enumerate(data, 2):
        for col_num, key in enumerate(headers, 1):
            cell = ws.cell(row=row_num, column=col_num)
            val = row_data[key]
            
            # Format numbers safely
            if isinstance(val, (int, float)):
                cell.value = round(val, 4) if isinstance(val, float) else val
            else:
                cell.value = str(val)
                
            cell.font = data_font
            cell.border = thin_border
            
            # Color-code risk tiers
            if key == 'risk_tier' or key == 'Risk Tier':
                if str(val).lower() == 'high risk' or str(val).lower() == 'high':
                    cell.fill = red_fill
                    cell.font = Font(name=font_family, size=11, bold=True, color="9C0006")
                elif str(val).lower() == 'medium risk' or str(val).lower() == 'medium':
                    cell.fill = yellow_fill
                    cell.font = Font(name=font_family, size=11, bold=True, color="9C6500")
                elif str(val).lower() == 'low risk' or str(val).lower() == 'low':
                    cell.fill = green_fill
                    cell.font = Font(name=font_family, size=11, bold=True, color="006100")

    # Auto-adjust column widths
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            val_str = str(cell.value or '')
            if len(val_str) > max_len:
                max_len = len(val_str)
        ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

    # Add space for header row
    ws.row_dimensions[1].height = 28

    wb.save(filepath)
    return filepath

def generate_pdf_report(kpis: Dict[str, Any], top_risk_customers: List[Dict[str, Any]], filename: str = "churnsense_executive_report.pdf") -> str:
    """Generates an executive PDF report and returns the absolute file path."""
    filepath = os.path.join(REPORTS_DIR, filename)

    if not PDF_AVAILABLE:
        # Fallback: Write plain text markdown file instead
        txt_path = filepath.replace('.pdf', '.txt')
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write("# ChurnSense AI — Executive Churn & Retention Summary\n\n")
            f.write(f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("## High-Level KPIs\n")
            for k, v in kpis.items():
                f.write(f"- {k}: {v}\n")
            f.write("\n## Top High-Risk Customers\n")
            for c in top_risk_customers:
                f.write(f"- Client: {c.get('customer_id')}, Risk Score: {c.get('churn_probability'):.2%}, Revenue at Risk: ${c.get('fatura_mensal', 0.0)}/mo\n")
        return txt_path

    # Build PDF Template
    doc = SimpleDocTemplate(filepath, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    story = []
    
    # Styles config
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor('#1B365D'),
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#666666'),
        spaceAfter=20
    )
    
    section_title = ParagraphStyle(
        'SectionTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=14,
        textColor=colors.HexColor('#1B365D'),
        spaceBefore=15,
        spaceAfter=10
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#333333'),
        spaceAfter=10
    )
    
    # Header
    story.append(Paragraph("ChurnSense AI", title_style))
    story.append(Paragraph(f"Executive Customer Churn & Retention Intelligence Report | Compiled {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", subtitle_style))
    story.append(Spacer(1, 10))
    
    # Business Intelligence KPI Block
    story.append(Paragraph("1. Business Intelligence Key Telemetry Metrics", section_title))
    kpi_data = [
        [Paragraph(f"<b>{k}</b>", body_style) for k in kpis.keys()],
        [Paragraph(f"<font size=14 color='#1B365D'><b>{str(v)}</b></font>", body_style) for v in kpis.values()]
    ]
    kpi_table = Table(kpi_data, colWidths=[1.8*inch]*len(kpis))
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F4F6F9')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#E2E8F0')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 12),
        ('TOPPADDING', (0,0), (-1,-1), 12),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 20))
    
    # Top Risk Customers Table
    story.append(Paragraph("2. Top High-Risk Customer Retention Pipeline", section_title))
    story.append(Paragraph("The following customers represent the accounts most likely to churn this month based on active support tickets, billing frequency, and contract characteristics. Immediate retention calls recommended.", body_style))
    
    table_headers = ["Customer ID", "Risk Score", "Risk Tier", "Segment", "Monthly Charge", "Tickets"]
    table_rows = [table_headers]
    
    for cust in top_risk_customers[:8]:
        risk_score = f"{cust.get('churn_probability', 0.0):.2%}"
        monthly = f"${cust.get('fatura_mensal', cust.get('fatura_mensal', 0.0)):.2f}"
        tickets = f"{int(cust.get('num_tickets', 0))} Tech / {int(cust.get('num_tickets_tecnico', 0))} Support"
        
        row = [
            cust.get('customer_id', 'CS-UNKNOWN'),
            risk_score,
            cust.get('risk_tier', 'High Risk'),
            cust.get('segment', 'Standard'),
            monthly,
            tickets
        ]
        table_rows.append(row)
        
    cust_table = Table(table_rows, colWidths=[1.2*inch, 1.0*inch, 1.1*inch, 1.0*inch, 1.2*inch, 1.8*inch])
    cust_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1B365D')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8FAFC')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(cust_table)
    story.append(Spacer(1, 20))
    
    # Recommendations Summary
    story.append(Paragraph("3. Strategic Action Plan & Recommendations", section_title))
    story.append(Paragraph("<b>Contract Extensions</b>: Offer Month-to-Month High Risk subscribers renewing loyalty contracts a locked 20% discount package.", body_style))
    story.append(Paragraph("<b>Support Interventions</b>: Proactively resolve complaints for clients having tech tickets count higher than 2. Technical issues represent the strongest predictor of churn.", body_style))
    story.append(Paragraph("<b>Value Upselling</b>: Cross-sell backup and cyber security products as free 3-month trial options to raise feature dependencies.", body_style))
    
    # Build Document
    doc.build(story)
    return filepath
