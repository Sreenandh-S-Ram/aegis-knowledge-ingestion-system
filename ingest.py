
import argparse
from pathlib import Path

from src.database import create_tables, get_connection
from src.extractors import extract_file
from src.chunking import chunk_text

PROJECT_ROOT = Path(__file__).resolve().parent
DATASET_PATH = PROJECT_ROOT / "data" / "raw" / "aegis-dataset"

CHUNK_SIZE = 100
CHUNK_OVERLAP = 20


def to_sections(extracted):
    """Convert extracted files into small sections with source metadata."""

    if extracted is None:
        return []

    if isinstance(extracted, str):
        return [{
            "page": None,
            "section": None,
            "text": extracted
        }]

    if isinstance(extracted, list):
        sections = []

        for index, item in enumerate(extracted, start=1):

            if isinstance(item, dict) and (
                "text" in item or "page" in item or "slide" in item
            ):
                sections.append({
                    "page": item.get("page", item.get("slide")),
                    "section": item.get("section") or f"Section {index}",
                    "text": str(item.get("text") or "")
                })

            elif isinstance(item, dict):
                text = " | ".join(
                    f"{key}: {value}"
                    for key, value in item.items()
                    if str(value).strip()
                )

                if text.strip():
                    sections.append({
                        "page": None,
                        "section": f"Row {index}",
                        "text": text
                    })

            else:
                sections.extend(to_sections(item))

        return sections

    if isinstance(extracted, dict):
        sections = []

        for name, value in extracted.items():

            if isinstance(value, list):

                for row_number, row in enumerate(value, start=1):

                    if isinstance(row, dict):
                        text = " | ".join(
                            f"{key}: {cell}"
                            for key, cell in row.items()
                            if str(cell).strip()
                        )
                    else:
                        text = str(row)

                    if text.strip():
                        sections.append({
                            "page": None,
                            "section": f"{name} - Row {row_number}",
                            "text": text
                        })

            elif isinstance(value, dict):
                sections.append({
                    "page": None,
                    "section": str(name),
                    "text": str(value)
                })

            else:
                sections.append({
                    "page": None,
                    "section": str(name),
                    "text": str(value)
                })

        return sections

    return []


def process_dataset(dataset_path=DATASET_PATH, rebuild=False):

    dataset_path = Path(dataset_path)

    if not dataset_path.is_dir():
        raise FileNotFoundError(
            f"Dataset folder not found: {dataset_path}\n"
            "Place the Aegis dataset inside data/raw/aegis-dataset."
        )

    create_tables()

    con = get_connection()
    cur = con.cursor()

    documents_done = 0
    chunks_done = 0
    errors = []

    supported = {
        ".pdf", ".docx", ".xlsx", ".html", ".htm",
        ".pptx", ".json", ".png", ".jpg", ".jpeg", ".txt"
    }

    try:

        for path in sorted(dataset_path.rglob("*")):

            if not path.is_file():
                continue

            if path.suffix.lower() not in supported:
                continue

            relative_name = path.relative_to(dataset_path).as_posix()

            old = cur.execute(
                "SELECT document_id FROM documents WHERE filename=?",
                (relative_name,)
            ).fetchone()

            if old and not rebuild:
                print(f"Already ingested; skipping: {relative_name}")
                continue

            try:

                extracted = extract_file(path)
                sections = [
                    section
                    for section in to_sections(extracted)
                    if section["text"].strip()
                ]

                if not sections:
                    print(f"No text extracted: {relative_name}")
                    continue

                if old:
                    old_id = old[0]

                    cur.execute(
                        "DELETE FROM evidence WHERE document_id=?",
                        (old_id,)
                    )

                    cur.execute("""
                        DELETE FROM facts
                        WHERE fact_id NOT IN (
                            SELECT fact_id FROM evidence
                        )
                    """)

                    cur.execute(
                        "DELETE FROM documents WHERE document_id=?",
                        (old_id,)
                    )

                cur.execute("""
                    INSERT INTO documents
                    (filename, document_type, trust_level, revision, effective_date)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    relative_name,
                    path.suffix.lower(),
                    "unclassified",
                    "unknown",
                    None
                ))

                document_id = cur.lastrowid

                for section in sections:

                    pieces = chunk_text(
                        section["text"],
                        CHUNK_SIZE,
                        CHUNK_OVERLAP
                    )

                    for piece in pieces:

                        cur.execute("""
                            INSERT INTO facts
                            (subject, predicate, value, unit, conditions,
                             revision, confidence, verification_status)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            relative_name,
                            "document_chunk",
                            piece,
                            None,
                            None,
                            "unknown",
                            0.8,
                            "source_extracted"
                        ))

                        fact_id = cur.lastrowid

                        cur.execute("""
                            INSERT INTO evidence
                            (fact_id, document_id, page, section,
                             excerpt, extraction_method)
                            VALUES (?, ?, ?, ?, ?, ?)
                        """, (
                            fact_id,
                            document_id,
                            str(section["page"])
                            if section["page"] is not None else None,
                            section["section"],
                            piece,
                            "text_or_ocr_extraction"
                        ))

                        chunks_done += 1

                con.commit()
                documents_done += 1

                print(f"Ingested: {relative_name}")

            except Exception as exc:
                con.rollback()
                errors.append((relative_name, str(exc)))
                print(f"ERROR processing {relative_name}: {exc}")

    finally:
        con.close()

    print("\nINGESTION SUMMARY")
    print(f"Documents ingested: {documents_done}")
    print(f"Chunks inserted: {chunks_done}")
    print(f"Errors: {len(errors)}")

    for name, error in errors:
        print(f"- {name}: {error}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--rebuild",
        action="store_true"
    )

    parser.add_argument(
        "--dataset",
        default=str(DATASET_PATH)
    )

    args = parser.parse_args()

    process_dataset(
        args.dataset,
        rebuild=args.rebuild
    )
