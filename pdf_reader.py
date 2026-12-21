import pymupdf
from pathlib import Path
import fitz


def render_pdf_page(pdf_path, page_number, output_dir="data"):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    with fitz.open(pdf_path) as pdf:
        page = pdf.load_page(page_number - 1)
        pixmap = page.get_pixmap()

        image_path = output_dir / f"page_{page_number}.png"
        pixmap.save(str(image_path))

    return image_path


def render_pdf_pages(pdf_path, start_page, end_page, output_dir="data"):
    image_paths = []

    for page_number in range(start_page, end_page + 1):
        image_path = render_pdf_page(
            pdf_path,
            page_number,
            output_dir=output_dir
        )
        image_paths.append(image_path)

    return image_paths


def extract_pdf_text(file_path):
    document = pymupdf.open(file_path)
    full_text = ""

    num_pages = len(document)

    for page in document:
        page_text = page.get_text()
        full_text += page_text + "\n"

    document.close()

    return full_text, num_pages

def render_pdf_page(pdf_path, page_number, output_dir="data"):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    with fitz.open(pdf_path) as pdf:
        page = pdf.load_page(page_number - 1)
        pixmap = page.get_pixmap()

        image_path = output_dir / f"page_{page_number}.png"
        pixmap.save(str(image_path))

    return image_path

def get_page_count(pdf_path):
    # Open the PDF
    with pymupdf.open(pdf_path) as document:
        # Determine the number of pages
        page_count = len(document)
    # Return that number
    return page_count

def render_pdf_pages(pdf_path, start_page, end_page, output_dir="data"):
    image_paths = []

    for page_number in range(start_page, end_page + 1):
        image_path = render_pdf_page(
            pdf_path,
            page_number,
            output_dir=output_dir
        )
        image_paths.append(image_path)

    return image_paths


