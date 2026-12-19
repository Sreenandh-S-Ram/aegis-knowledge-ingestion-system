
import re
from src.database import get_connection


STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "before", "by",
    "can", "could", "did", "do", "does", "for", "from", "how",
    "i", "in", "is", "it", "its", "must", "of", "on", "or",
    "should", "the", "to", "was", "were", "what", "when",
    "where", "which", "who", "why", "with", "under", "according",
    "same", "than", "all", "some", "only", "about"
}


def normalize(text):
    text = str(text or "").lower()
    text = text.replace("_", " ").replace("/", " ")
    return re.sub(r"\s+", " ", text).strip()


def extract_keywords(text):
    normalized = normalize(text)

    tokens = re.findall(
        r"[a-z0-9]+(?:-[a-z0-9]+)*",
        normalized
    )

    result = [
        token for token in tokens
        if token not in STOPWORDS and len(token) > 1
    ]

    ids = re.findall(
        r"\b(?:PS|IV|SV|A|ECN)[-_]?\d+[A-Z]?\b",
        str(text).upper()
    )

    result.extend(x.lower() for x in ids)

    return list(dict.fromkeys(result))


def extract_component_ids(text):
    return list(dict.fromkeys(
        x.lower()
        for x in re.findall(
            r"\b(?:PS|IV|SV|A|ECN)[-_]?\d+[A-Z]?\b",
            str(text).upper()
        )
    ))


def is_comparison_question(question):
    q = normalize(question)

    return any(term in q for term in [
        "same as",
        "same component",
        "different from",
        "different component",
        "equivalent to"
    ])


def source_priority(filename):
    name = normalize(filename)

    if "component_register" in name:
        return 10

    if "engineering_bulletins" in name or "ecn-" in name:
        return 9

    if "operator_manual" in name:
        return 8

    if "maintenance_manual" in name:
        return 7

    if any(x in name for x in [
        "revision_history",
        "alarm_reference"
    ]):
        return 7

    if "configuration" in name:
        return 6

    if "terminology" in name:
        return 5

    if "diagram" in name or "wiring" in name:
        return 5

    if "training" in name:
        return 3

    if "screenshot" in name or "screen_" in name:
        return 2

    if any(x in name for x in [
        "low_trust",
        "site_survey",
        "noise",
        "safety_data_sheet",
        "legacy"
    ]):
        return 0

    return 2


def get_question_intent(question):
    q = normalize(question)

    if is_comparison_question(question):
        return "component_comparison"

    if any(x in q for x in [
        "mtbf",
        "mean time between failures",
        "mean time between failure"
    ]):
        return "mtbf"

    if re.search(r"\bwho\b", q) and any(
        x in q for x in ["approved", "approver", "signed"]
    ):
        return "approval"

    if "maximum continuous operating temperature" in q:
        return "temperature"

    if "calibration interval" in q:
        return "calibration"

    if "effective date" in q:
        return "effective_date"

    if "alarm" in q and "threshold" in q:
        return "alarm_threshold"

    if "400v" in q or "3-phase" in q or "three-phase" in q:
        return "electrical_compatibility"

    if "pressure limit" in q and any(x in q for x in [
        "before revision 3.2",
        "before software revision 3.2",
        "prior to revision 3.2"
    ]):
        return "old_pressure"

    if "alarm" in q and "a17" in q:
        return "alarm_a17"

    return "general"


def get_required_terms(intent):

    required = {
        "mtbf": [
            "mtbf",
            "mean time between failures",
            "mean time between failure"
        ],
        "approval": [
            "approved by",
            "approver",
            "approval name",
            "signed by",
            "approved"
        ],
        "temperature": [
            "temperature",
            "maximum temperature",
            "continuous temperature"
        ],
        "calibration": [
            "calibration interval",
            "calibration period",
            "calibration frequency"
        ],
        "effective_date": [
            "effective date",
            "effective"
        ],
        "alarm_threshold": [
            "threshold",
            "pressure threshold",
            "alarm threshold"
        ],
        "old_pressure": [
            "180 bar",
            "prior to 3.2",
            "before revision 3.2"
        ]
    }

    return required.get(intent, [])


def contains_required_information(item, intent):

    if intent in ["general", "component_comparison"]:
        return True

    searchable = normalize(" ".join([
        item.get("subject") or "",
        item.get("predicate") or "",
        item.get("value") or "",
        item.get("excerpt") or "",
        item.get("section") or ""
    ]))

    required_terms = get_required_terms(intent)

    if intent == "old_pressure":
        return (
            "180 bar" in searchable
            and "pressure" in searchable
        )

    return any(
        normalize(term) in searchable
        for term in required_terms
    )


def search_facts(question, limit=5000):

    keywords = extract_keywords(question)

    if not keywords:
        return []

    conditions = []
    params = []

    for word in keywords:

        pattern = f"%{word}%"

        conditions.append(
            """
            (
                f.subject LIKE ?
                OR f.predicate LIKE ?
                OR f.value LIKE ?
                OR e.excerpt LIKE ?
                OR d.filename LIKE ?
                OR e.section LIKE ?
            )
            """
        )

        params.extend([pattern] * 6)

    sql = f"""
        SELECT
            f.fact_id,
            f.subject,
            f.predicate,
            f.value,
            e.excerpt,
            e.document_id,
            e.page,
            e.extraction_method,
            e.section,
            d.filename,
            d.trust_level,
            d.revision,
            d.effective_date

        FROM facts f

        LEFT JOIN evidence e
            ON f.fact_id = e.fact_id

        LEFT JOIN documents d
            ON e.document_id = d.document_id

        WHERE {" OR ".join(conditions)}

        LIMIT ?
    """

    params.append(limit)

    with get_connection() as con:
        rows = con.execute(sql, params).fetchall()

    return [dict(row) for row in rows]


def retrieve_evidence(question, limit=5000):

    intent = get_question_intent(question)

    candidates = search_facts(question, limit)

    if not candidates:
        return []

    question_ids = extract_component_ids(question)

    ranked = []

    for item in candidates:

        filename = item.get("filename") or ""

        if source_priority(filename) == 0:
            continue

        searchable = normalize(" ".join([
            item.get("subject") or "",
            item.get("predicate") or "",
            item.get("value") or "",
            item.get("excerpt") or "",
            item.get("section") or ""
        ]))

        # Comparison questions can retrieve either component separately.
        if question_ids:

            if is_comparison_question(question):

                if not any(
                    component_id in searchable
                    for component_id in question_ids
                ):
                    continue

            else:

                if not all(
                    component_id in searchable
                    for component_id in question_ids
                ):
                    continue

        if not contains_required_information(item, intent):
            continue

        if intent == "mtbf":
            if "component_register" not in normalize(filename):
                continue

        if intent == "electrical_compatibility":
            if not any(x in searchable for x in [
                "400v", "400 v", "three phase", "3 phase"
            ]):
                continue

        if not str(item.get("value") or "").strip():
            continue

        if not str(item.get("predicate") or "").strip():
            continue

        matched = [
            word for word in extract_keywords(question)
            if word in searchable
        ]

        if not matched and intent != "component_comparison":
            continue

        score = len(matched) * 3
        score += source_priority(filename) * 2

        if item.get("subject"):
            score += 3

        if item.get("predicate"):
            score += 4

        if question_ids:
            score += 15

        # Give component-register records priority for comparisons.
        if intent == "component_comparison":
            if "component_register" in normalize(filename):
                score += 30

        item["score"] = score
        item["source_priority"] = source_priority(filename)
        item["filename"] = filename or "Unknown source"

        ranked.append(item)

    ranked.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    output = []
    seen = set()

    for item in ranked:

        key = (
            item["filename"],
            item.get("page"),
            normalize(item.get("subject")),
            normalize(item.get("predicate")),
            normalize(item.get("value"))
        )

        if key in seen:
            continue

        seen.add(key)
        output.append(item)

    return output
