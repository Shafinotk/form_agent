import os
import re
import sqlite3
import fitz  # PyMuPDF
from ocr_utils import extract_text_tesseract, extract_text_easyocr
from nlp_utils import summarize_text, answer_question
from storage_utils import save_to_sqlite

# ---------------------------
# Folders
# ---------------------------
DATA_DIR = "data"
EXTRACTED_DIR = "extracted"
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(EXTRACTED_DIR, exist_ok=True)

# ---------------------------
# Absolute DB path
# ---------------------------
DB_PATH = os.path.abspath(os.path.join(EXTRACTED_DIR, "forms.db"))

# ---------------------------
# DB Helper
# ---------------------------
def get_next_form_id(db_name=None):
    if db_name is None:
        db_name = DB_PATH
    if not os.path.exists(db_name):
        return 1
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT MAX(id) FROM forms")
        result = cursor.fetchone()[0]
    except sqlite3.OperationalError:
        # Table doesn't exist yet
        result = None
    conn.close()
    return 1 if result is None else result + 1

# ---------------------------
# Text Extraction
# ---------------------------
def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text

def choose_best_ocr(image_path):
    text_tess = extract_text_tesseract(image_path)
    text_easy = extract_text_easyocr(image_path)
    return text_easy if len(text_easy.strip()) > len(text_tess.strip()) else text_tess

# ---------------------------
# Validators
# ---------------------------
def is_valid_dob(value: str) -> bool:
    if not value or not isinstance(value, str):
        return False
    patterns = [r"\d{2}/\d{2}/\d{4}", r"\d{4}-\d{2}-\d{2}"]
    return any(re.fullmatch(p, value.strip()) for p in patterns)

def is_valid_email(value: str) -> bool:
    if not value or not isinstance(value, str):
        return False
    pattern = r"^[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,}$"
    return bool(re.fullmatch(pattern, value.strip()))

def is_valid_policy_number(value: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z]{1,5}\d{3,}", value))

def is_valid_phone(value: str) -> bool:
    if not value or not isinstance(value, str):
        return False
    # Exclude dates
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value.strip()) or \
       re.fullmatch(r"\d{2}/\d{2}/\d{4}", value.strip()):
        return False
    if not re.fullmatch(r"\+?[\d\-\s\(\)]{7,20}", value.strip()):
        return False
    digits = re.sub(r"\D", "", value)
    return 7 <= len(digits) <= 15

# ---------------------------
# Context-aware Phone Extraction
# ---------------------------
def extract_phone_from_text(full_text: str):
    if not full_text:
        return None
    context_words = ["phone", "contact", "tel", "mobile"]
    lines = full_text.splitlines()
    candidates = []
    for line in lines:
        line_lower = line.lower()
        if any(word in line_lower for word in context_words):
            pattern = re.compile(r"(?:\+?\d[\d\-\s\(\)]{5,}\d)")
            for m in pattern.finditer(line):
                cand = m.group().strip()
                if is_valid_phone(cand):
                    candidates.append(cand)
    if not candidates:
        return None
    candidates.sort(key=lambda s: len(re.sub(r"\D", "", s)), reverse=True)
    return candidates[0]

# ---------------------------
# Main pipeline
# ---------------------------
def process_form(file_path):
    ext = os.path.splitext(file_path)[1].lower()

    # 1️⃣ Extract text
    if ext in [".png", ".jpg", ".jpeg"]:
        text = choose_best_ocr(file_path)
    elif ext == ".pdf":
        text = extract_text_from_pdf(file_path)
    else:
        return None, {"Error": "Unsupported file type."}

    if not text or not text.strip():
        return None, {"Error": "No text could be extracted."}

    # 2️⃣ Key-value parsing
    extracted = {}
    lines = text.splitlines()
    for line in lines:
        if ":" in line or "—" in line:
            parts = line.split(":", 1) if ":" in line else line.split("—", 1)
            if len(parts) == 2:
                key, value = parts[0].strip(), parts[1].strip()
                if value:
                    extracted[key] = value

    # 3️⃣ Clean concatenations
    for k in list(extracted.keys()):
        v = extracted[k]
        if isinstance(v, str) and "Policy No" in v:
            cleaned = v.split("Policy No")[0].strip(" :-")
            if cleaned:
                extracted[k] = cleaned

    # 4️⃣ Extract phone
    phone_candidate = extract_phone_from_text(text)
    if phone_candidate:
        extracted["Phone"] = phone_candidate
    else:
        extracted.pop("Phone", None)

    # 5️⃣ QA fallback
    important_fields = ["Name", "DOB", "Email", "Insurance ID", "Policy Number"]
    for field in important_fields:
        if field not in extracted:
            ans = answer_question(f"What is the {field}?", text)
            if ans and ans != "Not Found":
                ans = ans.strip()
                if field == "DOB" and is_valid_dob(ans):
                    extracted[field] = ans
                elif field == "Email" and is_valid_email(ans):
                    extracted[field] = ans
                elif field == "Policy Number" and is_valid_policy_number(ans):
                    extracted[field] = ans
                elif field not in ["DOB", "Email", "Policy Number"]:
                    extracted[field] = ans

    # 6️⃣ Clean Name field
    if "Name" in extracted and "Policy No" in extracted["Name"]:
        extracted["Name"] = extracted["Name"].split("Policy No")[0].strip(" :,-")

    # 7️⃣ Summarization
    extracted["Summary"] = summarize_text(text)

    # 8️⃣ Save to DB
    form_id = get_next_form_id(DB_PATH)
    save_to_sqlite(extracted, form_id, db_name=DB_PATH)

    return form_id, extracted
