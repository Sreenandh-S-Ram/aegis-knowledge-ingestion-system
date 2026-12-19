
import re


def clean_text(text):

    if not text:
        return ""

    text = str(text)

    text = text.replace("\x00", " ")

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


def chunk_text(
    text,
    chunk_size=180,
    overlap=35
):

    if chunk_size <= 0:
        raise ValueError(
            "Chunk size must be positive"
        )

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be smaller than chunk size"
        )

    text = clean_text(text)

    words = text.split()

    if not words:
        return []

    chunks = []

    start = 0

    while start < len(words):

        end = min(
            start + chunk_size,
            len(words)
        )

        chunk = " ".join(
            words[start:end]
        )

        chunks.append(chunk)

        if end == len(words):
            break

        start = end - overlap

    return chunks


def chunk_documents(
    documents,
    chunk_size=180,
    overlap=35
):

    results = []

    for document_index, document in enumerate(documents):

        if isinstance(document, dict):

            text = document.get("text", "")

            page = document.get(
                "page",
                document.get("slide")
            )

        else:

            text = str(document)

            page = None

        chunks = chunk_text(
            text,
            chunk_size,
            overlap
        )

        for chunk_index, chunk in enumerate(chunks):

            results.append({

                "document_index": document_index,

                "chunk_index": chunk_index,

                "page": page,

                "text": chunk

            })

    return results


if __name__ == "__main__":

    sample = """
    The Hydraulic Power Unit supplies hydraulic pressure.
    Operators must verify system conditions before operation.
    """

    chunks = chunk_text(
        sample,
        chunk_size=10,
        overlap=2
    )

    for index, chunk in enumerate(chunks):

        print(
            f"Chunk {index + 1}: {chunk}"
        )
