import re
import urllib.request


def run_interaction_agent(state):
    url = (state["input"].get("url") or "").strip()
    findings = []

    if not url:
        state["interaction"] = {
            "mode": "screenshot-only",
            "url": None,
            "checked": False,
            "domStats": None
        }
        return {
            "agent": "interaction_agent.py",
            "summary": "No URL provided; interaction simulation skipped (screenshot-only mode)."
        }

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "UsabilityEvaluator/1.0"})
        with urllib.request.urlopen(req, timeout=6) as resp:
            html = resp.read().decode("utf-8", errors="ignore")

        inputs = re.findall(r"<input\b[^>]*>", html, flags=re.IGNORECASE)
        buttons = re.findall(r"<button\b[^>]*>", html, flags=re.IGNORECASE)
        labels = re.findall(r"<label\b[^>]*>", html, flags=re.IGNORECASE)
        missing_attrs = sum(1 for tag in inputs if not re.search(r"aria-label=|id=", tag, flags=re.IGNORECASE))

        if missing_attrs > 0:
            findings.append({
                "sourceAgent": "interaction_agent.py",
                "category": "Interaction & DOM Accessibility",
                "claim": "Form inputs in live HTML lack explicit id or aria-label attributes",
                "evidence": f"Fetched {url}: {missing_attrs} of {len(inputs)} <input> elements have neither id nor aria-label.",
                "severityHint": "High",
                "confidence": 0.92,
                "requiresVerification": False
            })

        if len(buttons) == 0 and len(inputs) > 0:
            findings.append({
                "sourceAgent": "interaction_agent.py",
                "category": "Interaction Flow",
                "claim": "Form inputs found without semantic <button> elements",
                "evidence": f"Fetched {url}: detected {len(inputs)} inputs but 0 <button> tags.",
                "severityHint": "Medium",
                "confidence": 0.85,
                "requiresVerification": False
            })

        state["interaction"] = {
            "mode": "live-url-fetch",
            "url": url,
            "checked": True,
            "domStats": {
                "inputs": len(inputs),
                "buttons": len(buttons),
                "labels": len(labels)
            }
        }
        state["rawFindings"].extend(findings)

        return {
            "agent": "interaction_agent.py",
            "summary": f"Inspected {url}: {len(inputs)} inputs, {len(buttons)} buttons, {len(labels)} labels."
        }
    except Exception as exc:
        state["interaction"] = {
            "mode": "url-unreachable",
            "url": url,
            "checked": False,
            "error": str(exc)
        }
        return {
            "agent": "interaction_agent.py",
            "summary": f"Could not reach {url}: {exc}"
        }
