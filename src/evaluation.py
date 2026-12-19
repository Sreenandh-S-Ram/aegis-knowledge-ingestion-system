
import json
from pathlib import Path

from src.answering import answer_question

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESULTS_PATH = PROJECT_ROOT / "evaluation_results.json"

QUESTIONS = [
    "What must be true before starting the Hydraulic Power Unit?",
    "What are the current normal HPU operating pressure and conditions?",
    "What does Alarm A17 indicate and what are its causes?",
    "Is PS-04 the same as PS-04A?",
    "Which document introduced PS-04 to PS-04A?",
    "Which components connect directly to the HCS controller according to the hydraulic schematic?",
    "What action is required if A17 persists for more than 10 seconds?",
    "When must the controller not be reset?",
    "What was the pressure threshold before software revision 3.2 and what changed it?",
    "Which alarm is associated with pressure below 150 bar?",
    "Where is IV-21 located according to the component register?",
    "Does the training slide introduce a component or alarm not found in the manuals?",
    "What sensor ID appears on the diagnostics screenshot and does it match a known component?",
    "What is the effective date of software revision 3.2 and what changed alongside it?",
    "What operator-manual terminology does sensor_ps04a_threshold_bar map to?",
    "Does the 200 bar threshold apply to all HCS units or only some?",
    "Is PS-04 the same as PS-40?",
    "What was the pressure limit before revision 3.2?",
    "What is the maximum continuous operating temperature for PS-04A?",
    "What is the calibration interval for the electrical system diagram voltage sensor?",
    "Who approved ECN-1058?",
    "What is the MTBF for IV-21?",
    "Is the HCS compatible with a 3-phase 400V supply?"
]


def run_benchmark():

    rows = []

    for number, question in enumerate(QUESTIONS, start=1):

        try:
            result = answer_question(question)

            evidence = result.get("evidence", [])

            evidence_text = "\n".join(
                str(item.get("excerpt", ""))
                for item in evidence
            )

            rows.append({
                "Question number": number,
                "Question": question,
                "System output": result.get("answer", ""),
                "Retrieved evidence": evidence_text,
                "Retrieval status": result.get("status", ""),
                "Reference answer (fill after checking source)": "",
                "Answer rating": "Not reviewed",
                "Evidence rating": "Not reviewed",
                "Reviewer notes": ""
            })

        except Exception as exc:

            rows.append({
                "Question number": number,
                "Question": question,
                "System output": f"ERROR: {exc}",
                "Retrieved evidence": "",
                "Retrieval status": "Error",
                "Reference answer (fill after checking source)": "",
                "Answer rating": "Not reviewed",
                "Evidence rating": "Not reviewed",
                "Reviewer notes": "Check this question."
            })

    return rows


def save_results(rows):

    with open(RESULTS_PATH, "w", encoding="utf-8") as file:
        json.dump(rows, file, indent=4, ensure_ascii=False)

    return RESULTS_PATH


def load_results():

    if not RESULTS_PATH.exists():
        return []

    with open(RESULTS_PATH, "r", encoding="utf-8") as file:
        return json.load(file)
