def _build_recommendation(finding):
    c = finding["claim"].lower()

    if "required fields" in c:
        return "Add a consistent '*' marker next to required field labels and include a short legend (e.g., '* Required field') near the top of the form."
    if "inconsistent background colors" in c or "uneven heights" in c:
        return "Standardize button shape, height, padding, and color hierarchy to clearly distinguish primary and secondary actions."
    if "contrast" in c:
        return "Darken text or placeholder colors so foreground/background contrast meets at least WCAG AA (4.5:1 for normal text), and verify with exact CSS hex values."
    if "progress" in c or "confirmation feedback" in c:
        return "Provide inline validation messages, a visible step/progress indicator for multi-part tasks, and a clear confirmation state after submission."
    if "target" in c or "smaller" in c:
        return "Ensure interactive controls have a minimum clickable/tap target size of 44x44px with adequate surrounding padding."
    if "short single-word labels" in c:
        return "Expand brief labels with concise helper text or format examples (e.g., 'Date of birth (DD/MM/YYYY)') so users know what is expected."
    if "aligned" in c or "crowding" in c or "spacing" in c:
        return "Align related form controls to a consistent grid and increase vertical spacing between distinct groups to improve visual hierarchy."
    if "aria-label" in c or "semantic <button>" in c:
        return "Associate every <input> with a <label for='...'> or aria-label, and use native <button> elements for actions."
    return "Review this interface region against Nielsen's usability heuristics and test the interaction flow with target users."


def run_recommendation_agent(state):
    state["recommendations"] = [
        {
            **finding,
            "severity": finding.get("severityHint", "Medium"),
            "recommendation": _build_recommendation(finding)
        }
        for finding in state["rawFindings"]
    ]

    return {
        "agent": "recommendation_agent.py",
        "summary": f"Generated {len(state['recommendations'])} prioritized recommendation(s)."
    }
