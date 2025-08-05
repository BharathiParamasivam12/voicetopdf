import os
from fpdf import FPDF
from datetime import datetime
import re

def sanitize_text(text):
    if not text:
        return ""
    return re.sub(r'[^\x00-\x7F]+',' ', text).strip()


def render_resignation_pdf(pdf: FPDF, data: dict, signature_path: str):
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Header
    pdf.set_font("helvetica", size=10)
    pdf.cell(0, 8, txt=sanitize_text("inquire@goworld.mail | San Francisco, CA 94102 |"), ln=True)
    pdf.cell(0, 8, txt=sanitize_text("222 555 7777 | Template.net"), ln=True)
    pdf.ln(10)

    # Title
    pdf.set_font("helvetica", 'B', 16)
    pdf.cell(0, 10, txt=sanitize_text("Resignation Acceptance Letter"), ln=True, align='C')
    pdf.ln(10)

    # Company Info
    pdf.set_font("helvetica", 'B', 12)
    pdf.cell(0, 8, txt=sanitize_text(data.get('company_name', 'ABC Pvt Ltd')), ln=True)
    pdf.set_font("helvetica", size=12)
    pdf.cell(0, 8, txt=sanitize_text(data.get('company_address', 'Chennai, Tamil Nadu')), ln=True)
    if data.get('company_phone'):
        pdf.cell(0, 8, txt=sanitize_text(data.get('company_phone', '')), ln=True)
    pdf.ln(5)

    # Date (Right-aligned)
    pdf.set_font("helvetica", style='B', size=12)
    today = datetime.today().strftime("%B %d, %Y")
    pdf.cell(0, 8, txt=sanitize_text(today), ln=True, align='R')
    pdf.ln(5)

    # Recipient Info
    pdf.set_font("helvetica", 'B', 12)
    pdf.cell(0, 8, txt=sanitize_text(data.get('name', 'Employee Name')), ln=True)
    pdf.set_font("helvetica", size=12)
    pdf.cell(0, 8, txt=sanitize_text(data.get('recipient_address', 'Chennai, Tamil Nadu')), ln=True)
    pdf.ln(10)

    # Body
    pdf.set_font("helvetica", size=12)
    pdf.cell(0, 8, txt=sanitize_text(f"Dear {data.get('name', 'Employee')},"), ln=True)
    pdf.ln(5)

    body = data.get('body') or (
        "We accept your resignation. Your hard work greatly contributed to our success. "
        "We respect your decision to resign and will support you through the transition. "
        "We'll ensure a smooth handover and invite you to a farewell gathering. "
        "Please stay in touch via LinkedIn or directly for any future assistance."
    )
    pdf.multi_cell(0, 8, txt=sanitize_text(body))
    pdf.ln(10)

    # Closing
    pdf.cell(0, 8, txt=sanitize_text("Thank you for your dedication to the company."), ln=True)
    pdf.ln(15)
    pdf.cell(0, 8, txt=sanitize_text("Sincerely,"), ln=True)
    pdf.ln(8)

    # Signature
    try:
        if os.path.exists(signature_path):
            pdf.image(signature_path, x=10, y=pdf.get_y(), w=40)
            pdf.ln(20)
        else:
            pdf.cell(0, 8, txt=sanitize_text("[Signature Missing]"), ln=True)
    except Exception as e:
        pdf.cell(0, 8, txt=sanitize_text("[Signature Error]"), ln=True)
        print("⚠️ Signature loading failed:", e)

    # Signed by
    pdf.cell(0, 8, txt=sanitize_text(data.get('signed_by', 'HR Team')), ln=True)
