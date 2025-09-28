import pytesseract
from PIL import Image
import easyocr
from pdf2image import convert_from_path

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def extract_text_from_pdf_images(pdf_path):
    pages = convert_from_path(pdf_path)
    text = ""
    for page in pages:
        text += extract_text_easyocr(page)
    return text

# Tesseract OCR (default)
def extract_text_tesseract(image_path):
    return pytesseract.image_to_string(Image.open(image_path))

# EasyOCR (for complex forms)
def extract_text_easyocr(image_path, lang='en'):
    reader = easyocr.Reader([lang])
    result = reader.readtext(image_path, detail=0)
    return " ".join(result)
