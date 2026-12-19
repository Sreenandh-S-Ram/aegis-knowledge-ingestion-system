
import re


def extract_pressure(text):

    pattern = r"(\d+(?:\.\d+)?)\s*bar"

    return re.findall(
        pattern,
        text,
        re.IGNORECASE
    )


def extract_alarms(text):

    pattern = r"\bA\d{2}\b"

    matches = re.findall(
        pattern,
        text
    )

    return list(set(matches))


def extract_components(text):

    pattern = r"\b(?:PS|IV|SV)-\d+[A-Z]?\b"

    matches = re.findall(
        pattern,
        text,
        re.IGNORECASE
    )

    return list(set(matches))
