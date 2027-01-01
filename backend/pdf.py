import io
import pypdfium2
import pytesseract
from PIL import Image
from pypdf import PdfReader

def ocr(image) -> str:
    try:
        return pytesseract.image_to_string(image)
    except pytesseract.TesseractNotFoundError:
        raise ValueError("This is a scan or screenshot, and Tesseract (the text reader) isn't installed or on PATH.")

def read_file(data: bytes) -> str:
    """Text of a PDF or image. Raises ValueError with a message the student can read."""
    try:
        if data.startswith(b"%PDF"):
            reader = PdfReader(io.BytesIO(data))
            if reader.is_encrypted:
                raise ValueError("This PDF has a password. Remove it and try again.")
            if len(reader.pages) > 5:
                raise ValueError("This PDF is over 5 pages. Upload only the offer letter.")
            pages = [p.extract_text() or "" for p in reader.pages]
            scans = None
            for i, text in enumerate(pages):
                if len(text.strip()) < 40:  # scanned page
                    scans = scans or pypdfium2.PdfDocument(data)
                    pages[i] = ocr(scans[i].render(scale=2.5).to_pil())
            text = " ".join(pages)
        else:
            text = ocr(Image.open(io.BytesIO(data)))
    except ValueError:
        raise
    except Exception:
        raise ValueError("I couldn't open this file. Use a PDF, PNG or JPG.")
    text = " ".join(text.split())
    if len(text) < 40:
        raise ValueError("I couldn't read enough text. Try a clearer copy.")
    return text
