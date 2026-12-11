def run_layout_agent(state):
    perception = state["perception"]
    elements = perception["detectedElements"]
    width = perception["width"]
    height = perception["height"]
    findings = []

    if len(elements) == 0:
        findings.append({
            "sourceAgent": "layout_agent.py",
            "category": "Layout & Perception",
            "claim": "Very few or no distinct UI regions were detected in the screenshot",
            "evidence": f"OpenCV contour scan found 0 UI regions in {width}x{height}px image.",
            "severityHint": "Medium",
            "confidence": 0.45,
            "requiresVerification": True
        })

    buttons = [el for el in elements if el["type"] == "button"]
    if len(buttons) >= 2:
        colors = {f"{b['bgColor']['r']},{b['bgColor']['g']},{b['bgColor']['b']}" for b in buttons}
        heights = [b["height"] for b in buttons]
        if len(colors) > 1:
            findings.append({
                "sourceAgent": "layout_agent.py",
                "category": "Visual Hierarchy & Consistency",
                "claim": "Action buttons have inconsistent background colors",
                "evidence": f"Detected {len(buttons)} buttons with {len(colors)} distinct color profiles.",
                "severityHint": "Medium",
                "confidence": 0.80,
                "requiresVerification": False
            })
        elif max(heights) - min(heights) > 10:
            findings.append({
                "sourceAgent": "layout_agent.py",
                "category": "Layout Alignment",
                "claim": "Action buttons have uneven heights",
                "evidence": f"Button heights vary from {min(heights)}px to {max(heights)}px.",
                "severityHint": "Low",
                "confidence": 0.78,
                "requiresVerification": False
            })

    non_containers = [el for el in elements if el["type"] != "container"]
    if len(non_containers) >= 4:
        xs = sorted(el["bbox"]["x0"] for el in non_containers)
        clusters = []
        for x in xs:
            if not clusters or abs(clusters[-1][0] - x) > 18:
                clusters.append([x])
            else:
                clusters[-1].append(x)
        if len(clusters) > max(4, int(len(non_containers) * 0.6)):
            findings.append({
                "sourceAgent": "layout_agent.py",
                "category": "Alignment & Grouping",
                "claim": "Interface elements appear weakly aligned across multiple columns",
                "evidence": f"Detected {len(clusters)} distinct left-alignment columns across {len(non_containers)} elements.",
                "severityHint": "Medium",
                "confidence": 0.62,
                "requiresVerification": True
            })

    for i in range(len(non_containers)):
        a = non_containers[i]["bbox"]
        found_close = False
        for j in range(i + 1, len(non_containers)):
            b = non_containers[j]["bbox"]
            h_overlap = a["x0"] < b["x1"] and a["x1"] > b["x0"]
            v_gap = max(0, max(a["y0"] - b["y1"], b["y0"] - a["y1"]))
            if h_overlap and 0 < v_gap < 4:
                findings.append({
                    "sourceAgent": "layout_agent.py",
                    "category": "Spacing",
                    "claim": "Tight vertical spacing between adjacent elements may cause visual crowding",
                    "evidence": f"Elements '{non_containers[i]['text']}' and '{non_containers[j]['text']}' are separated by only {v_gap}px.",
                    "severityHint": "Low",
                    "confidence": 0.68,
                    "requiresVerification": True
                })
                found_close = True
                break
        if found_close:
            break

    state["rawFindings"].extend(findings)

    return {
        "agent": "layout_agent.py",
        "summary": f"Found {len(findings)} layout/hierarchy observation(s)."
    }
