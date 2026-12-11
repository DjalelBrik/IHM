import re


def run_heuristic_agent(state):
    perception = state["perception"]
    ocr_blocks = perception["ocrBlocks"]
    elements = perception["detectedElements"]
    findings = []

    all_text = " ".join(b["text"] for b in ocr_blocks).lower()
    input_fields = [el for el in elements if el["type"] == "input_field"]
    buttons = [el for el in elements if el["type"] == "button"]

    if input_fields or re.search(r"enter|email|name|password|date|choose|submit|register", all_text):
        has_required = bool(re.search(r"\*|required|mandatory|obligatoire", all_text))
        if not has_required:
            findings.append({
                "sourceAgent": "heuristic_agent.py",
                "category": "Heuristic - Error Prevention",
                "claim": "Required fields are not clearly indicated",
                "evidence": f"Detected {len(input_fields)} input field(s) and {len(buttons)} button(s) without visible '*' or 'required' markers.",
                "severityHint": "High",
                "confidence": 0.78 if ocr_blocks else 0.65,
                "requiresVerification": not bool(ocr_blocks)
            })

        has_feedback = bool(re.search(r"step|progress|saved|confirmed|success|error|warning|help|info", all_text))
        if not has_feedback:
            findings.append({
                "sourceAgent": "heuristic_agent.py",
                "category": "Heuristic - Visibility of System Status",
                "claim": "No visible progress, status, or confirmation feedback shown in the captured screen",
                "evidence": "Screenshot shows form controls without visible progress steps, inline validation cues, or confirmation state.",
                "severityHint": "High",
                "confidence": 0.60,
                "requiresVerification": True
            })

    short_labels = [
        b["text"] for b in ocr_blocks
        if 1 <= len(b["text"].split()) <= 1 and 2 <= len(b["text"]) <= 7
    ]
    if len(short_labels) >= 3:
        findings.append({
            "sourceAgent": "heuristic_agent.py",
            "category": "Heuristic - Match Between System and Real World",
            "claim": "Short single-word labels may be ambiguous without additional context",
            "evidence": f"Found {len(short_labels)} brief labels ({', '.join(short_labels[:4])}) without helper text.",
            "severityHint": "Low",
            "confidence": 0.62,
            "requiresVerification": True
        })

    state["rawFindings"].extend(findings)

    return {
        "agent": "heuristic_agent.py",
        "summary": f"Evaluated Nielsen heuristics; identified {len(findings)} heuristic finding(s)."
    }
