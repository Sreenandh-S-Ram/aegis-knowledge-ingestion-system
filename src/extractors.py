
import os
import json
from pypdf import PdfReader
import pandas as pd
import pytesseract

from PIL import Image
from docx import Document
from pptx import Presentation
from bs4 import BeautifulSoup


def extract_pdf(path):

    results = []

    # Open the PDF
    pdf = PdfReader(path)

    # Extract text from each page
    for page_number, page in enumerate(pdf.pages):

        text = page.extract_text() or ""

        results.append({
            "page": page_number + 1,
            "text": text
        })

    return results

def extract_scanned_pdf(path):

    results = []

    pdf = fitz.open(path)

    for page_number, page in enumerate(pdf):

        pix = page.get_pixmap(
            matrix=fitz.Matrix(2, 2)
        )

        image = Image.frombytes(
            "RGB",
            [pix.width, pix.height],
            pix.samples
        )

        text = pytesseract.image_to_string(image)

        results.append({
            "page": page_number + 1,
            "text": text
        })

    return results


def extract_docx(path):

    doc = Document(path)

    results = []

    for paragraph in doc.paragraphs:

        if paragraph.text.strip():

            results.append(paragraph.text)

    for table in doc.tables:

        for row in table.rows:

            row_data = [
                cell.text for cell in row.cells
            ]

            results.append(" | ".join(row_data))

    return "\n".join(results)


def extract_excel(path):

    workbook = pd.ExcelFile(path)

    results = {}

    for sheet in workbook.sheet_names:

        df = pd.read_excel(
            path,
            sheet_name=sheet
        )

        results[sheet] = df.to_dict(
            orient="records"
        )

    return results


def extract_html(path):

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        html = file.read()

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    return soup.get_text(
        separator="\n",
        strip=True
    )


def extract_pptx(path):

    presentation = Presentation(path)

    results = []

    for slide_number, slide in enumerate(
        presentation.slides
    ):

        slide_text = []

        for shape in slide.shapes:

            if shape.has_text_frame:

                slide_text.append(
                    shape.text
                )

            if shape.has_table:

                for row in shape.table.rows:

                    slide_text.append(
                        " | ".join(
                            cell.text
                            for cell in row.cells
                        )
                    )

        results.append({
            "slide": slide_number + 1,
            "text": "\n".join(slide_text)
        })

    return results


def extract_json(path):

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    return data


def extract_image(path):

    image = Image.open(path)

    text = pytesseract.image_to_string(
        image
    )

    return text


def extract_file(path):

    extension = os.path.splitext(
        path
    )[1].lower()

    if extension == ".pdf":
        return extract_pdf(path)

    elif extension == ".docx":
        return extract_docx(path)

    elif extension == ".xlsx":
        return extract_excel(path)

    elif extension == ".html":
        return extract_html(path)

    elif extension == ".pptx":
        return extract_pptx(path)

    elif extension == ".json":
        return extract_json(path)

    elif extension in [".png", ".jpg", ".jpeg"]:
        return extract_image(path)

    else:
        return None
