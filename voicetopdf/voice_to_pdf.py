import os
import re
import uuid
import sounddevice as sd
import soundfile as sf
from fpdf import FPDF
from datetime import datetime
from pathlib import Path
import subprocess
from templates.resignation_template import render_resignation_pdf
from templates.appraisal_template import render_appraisal_pdf

# Constants
RECORD_SECONDS = 10
SAMPLE_RATE = 44100
AUDIO_DIR = "recordings"
SIGNATURE_PATH = "signature/signature.png"
OUTPUT_DIR = "outputs"

os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

def sanitize_text(text):
    replacements = {
        "’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-", "•": "-",
        "\u00a0": " ", "…": "...", "©": "(c)", "®": "(r)", "™": "TM"
    }
    for bad, good in replacements.items():
        text = text.replace(bad, good)
    return text.encode('latin-1', 'ignore').decode('latin-1')

def record_audio(filename, duration=RECORD_SECONDS):
    try:
        print("\U0001F3A4 Recording for 10 seconds. Speak now...")
        audio = sd.rec(int(duration * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1)
        sd.wait()
        sf.write(filename, audio, SAMPLE_RATE)
        print("🛑 Recording saved:", filename)
    except Exception as e:
        print("❌ Error during recording:", e)

def transcribe_audio(filename):
    print("[AI Agent] Running Whisper CLI locally to transcribe audio...")
    result = subprocess.run([
        "whisper", filename, 
        "--model", "base", 
        "--output_format", "txt", 
        "--output_dir", AUDIO_DIR
    ], capture_output=True, text=True)

    txt_file = filename.replace(".wav", ".txt")
    if Path(txt_file).exists():
        with open(txt_file, "r") as f:
            return f.read().strip()
    else:
        print("[❌] Whisper CLI did not generate transcript.")
        print(result.stderr)
        return None

# def extract_name(transcript):
#     match = re.search(r"(?:for|of)\s+(Mr\.?\s*)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)", transcript, re.IGNORECASE)
#     if match:
#         return match.group(2).strip()
#     return "Employee"
    
# def extract_name(transcript):
#     # Matches "for Ms. Bharati", "of Mr. John Doe", etc.
#  #name_match = re.search(r"\b(?:for|about|regarding|with)\s+(Ms\.?|Mr\.?)?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)", transcript, re.IGNORECASE)
#  name_match = re.search(r'\b(?:Mr\.|Ms\.|Mrs\.)?\s*([A-Z][a-z]+)\b', transcript)
#  if name_match:
#     return name_match.group(1)
#  return "Employee"
    
# def extract_name(text):
#     # Try to extract after the word "for"
#    #match = re.search(r'for\s+(Mr\.|Ms\.|Mrs\.)?\s*([A-Z][a-z]+)', text)
#    match = re.search(r"(?:for|of)\s+(with\.?\s+)?([A-Z][a-z]*\s?[A-Z]?[a-z]*)", text)
#    if match:
#     return match.group(2)  # Group(2) is the actual name (after optional title)
#    return None
    
def extract_name(text):
    match = re.search(
        r"(?:for|of)\s+(?:(Mr|Ms|Mrs)\.?\s+)?(?P<name>[A-Z][a-z]*(?:\s+[A-Z][a-z]*)?)",
        text
    )
    if match:
        return match.group("name")
    return None


def extract_percentage(transcript):
    match = re.search(r"percentage\s*(is|:|,)?\s*([\d]+(?:\.\d+)?)", transcript, re.IGNORECASE)
    if match:
        return match.group(2).strip()
    return None

def determine_template_type(transcript):
    if re.search(r"appraisal|promoted|performance", transcript, re.IGNORECASE):
        return "appraisal"
    return "resignation"

def create_document_pdf(data, template_type, transcript):
    pdf = FPDF()

    if template_type == "resignation":
        render_resignation_pdf(pdf, data, signature_path=SIGNATURE_PATH)
    elif template_type == "appraisal":
        render_appraisal_pdf(pdf, data, signature_path=SIGNATURE_PATH)

    filename = f"{template_type}_letter_{data.get('name', 'Employee').replace(' ', '_')}.pdf"
    output_path = os.path.join(OUTPUT_DIR, filename)
    pdf.output(output_path)
    print(f"✅ PDF generated: {output_path}")
    return output_path

def main():
    filename = os.path.join(AUDIO_DIR, f"temp_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav")
    record_audio(filename)

    transcript = transcribe_audio(filename)
    if not transcript:
        return

    print("[📄] Transcribed Text:", transcript)

    name = extract_name(transcript)
    print("[🔍] Extracted Name:", name)
    percentage = extract_percentage(transcript)
    print("[🔍] Extracted Percentage:", percentage)

    template_type = determine_template_type(transcript)
    print("[🖋️] Template Chosen:", template_type)

    data = {
        "name": sanitize_text(name),
        "recipient_address": sanitize_text("Chennai, Tamil Nadu"),
        "signed_by": sanitize_text("HR Department"),
        "company_name": sanitize_text("ABC Pvt Ltd"),
        "company_address": sanitize_text("Chennai, Tamil Nadu"),
        "company_phone": "9876543210",
        "percentage": sanitize_text(percentage or "1")
    }

    create_document_pdf(data, template_type, transcript)

if __name__ == "__main__":
    main()
