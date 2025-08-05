from fpdf import FPDF
from datetime import datetime
import os
import re

def format_percentage(value):
    try:
        return f"{float(value):.1f}"
    except (ValueError, TypeError):
        return "N/A"
    
def sanitize_text(text):
    if not text:
        return ""
    return re.sub(r'[^\x00-\x7F]+',' ', text).strip()

def render_appraisal_pdf(pdf: FPDF, data: dict, signature_path: str = None):
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Header
    pdf.set_font("helvetica", size=10)
    pdf.cell(0, 8, txt="inquire@goworld.mail | San Francisco, CA 94102 |", ln=True)
    pdf.cell(0, 8, txt="222 555 7777 | Template.net", ln=True)
    pdf.ln(10)

    # Title
    pdf.set_font("helvetica", 'B', 16)
    pdf.cell(0, 10, txt="Appraisal Letter", ln=True, align='C')
    pdf.ln(10)

    # Company info
    pdf.set_font("helvetica", style='B', size=12)
    pdf.cell(0, 8, txt=sanitize_text(data.get('company_name', 'ABC Pvt Ltd')), ln=True)
    pdf.set_font("helvetica", size=12)
    pdf.cell(0, 8, txt=sanitize_text(data.get('company_address', 'Chennai, Tamil Nadu')), ln=True)
    if data.get('company_phone'):
        pdf.cell(0, 8, txt=sanitize_text(data.get('company_phone', '')), ln=True)
    pdf.ln(5)

    # Date aligned right
    today = datetime.today().strftime("%B %d, %Y")
    pdf.set_font("helvetica", style='B', size=12)
    pdf.cell(0, 8, txt=sanitize_text(today), ln=True, align='R')
    pdf.ln(5)

    # Recipient
    pdf.set_font("helvetica", 'B', 12)
    pdf.cell(0, 8, txt=sanitize_text(data.get('name', 'Employee Name')), ln=True)
    pdf.set_font("helvetica", size=12)
    pdf.cell(0, 8, txt=sanitize_text(data.get('recipient_address', 'Chennai, Tamil Nadu')), ln=True)
    pdf.ln(10)

    # Salutation
    pdf.cell(0, 8, txt=sanitize_text(f"Dear {data.get('name', 'Employee')},"), ln=True)
    pdf.ln(5)

    # Format and insert percentage in bold
    percentage = format_percentage(data.get('percentage'))
    pdf.set_font("helvetica", 'B', 12)
    pdf.set_font("helvetica", size=12)

  
    # Body
    body_text = data.get('body', (
    f"I am thrilled to inform you that you have been selected to receive the Employee of the Year Award "
    f"for your exceptional performance and contributions to the team this past year. "
    f"This award recognizes your dedication, hard work, and outstanding results that have significantly impacted our organization’s success.\n\n"
    f"In recognition of your accomplishments, you will receive a commemorative trophy and a cash bonus of {percentage}%, "
    f"which will be presented at our annual Company Awards Ceremony on {today}.\n\n"
 ))


    pdf.multi_cell(0, 8, txt=sanitize_text(body_text))
    pdf.ln(10)

    pdf.cell(0, 8, txt=sanitize_text("Keep up the good work and continue to strive for excellence!"), ln=True)
    pdf.ln(15)

    pdf.cell(0, 8, txt="Sincerely,", ln=True)
    pdf.ln(8)

    # Signature
    try:
        abs_sig_path = os.path.abspath(signature_path)
        if os.path.exists(abs_sig_path):
            pdf.image(abs_sig_path, x=10, y=pdf.get_y(), w=40)
            pdf.ln(20)
        else:
            pdf.cell(0, 8, txt="[Signature Missing]", ln=True)
            print("⚠️ Signature image not found at:", abs_sig_path)
    except Exception as e:
        pdf.cell(0, 8, txt="[Signature Error]", ln=True)
        print("⚠️ Signature loading failed:", e)

    pdf.cell(0, 8, txt=sanitize_text(data.get('signed_by', 'HR Team')), ln=True)
