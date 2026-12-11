from datetime import datetime, timezone


def run_validation_agent(state):
    seen_claims = set()
    validated_issues = []

    for item in state["recommendations"]:
        key = item["claim"].strip().lower()
        if key in seen_claims:
            continue
        seen_claims.add(key)

        is_possible = bool(item.get("requiresVerification")) or float(item.get("confidence", 0.5)) < 0.75
        status = "possible issue" if is_possible else "verified"
        claim_text = (
            f"Possible issue: {item['claim']}"
            if is_possible and not item["claim"].lower().startswith("possible issue")
            else item["claim"]
        )
        severity = item.get("severity", "Medium")
        if severity not in ("High", "Medium", "Low"):
            severity = "Medium"

        validated_issues.append({
            "id": f"U-{len(validated_issues) + 1:02d}",
            "agent": item["sourceAgent"],
            "claim": claim_text,
            "evidence": item.get("evidence") or "Observed in uploaded screenshot.",
            "severity": severity,
            "recommendation": item["recommendation"],
            "status": status
        })

    severity_order = {"High": 0, "Medium": 1, "Low": 2}
    validated_issues.sort(key=lambda x: severity_order[x["severity"]])
    for idx, issue in enumerate(validated_issues):
        issue["id"] = f"U-{idx + 1:02d}"

    summary = {
        "total": len(validated_issues),
        "high": sum(1 for i in validated_issues if i["severity"] == "High"),
        "medium": sum(1 for i in validated_issues if i["severity"] == "Medium"),
        "low": sum(1 for i in validated_issues if i["severity"] == "Low")
    }

    state["report"] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "summary": summary,
        "issues": validated_issues
    }

    return {
        "agent": "validation_agent.py",
        "summary": f"{len(validated_issues)} issue(s) finalized."
    }
