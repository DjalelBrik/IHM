import cv2
import numpy as np


def _relative_luminance(rgb):
    channels = []
    for c in rgb:
        s = c / 255.0
        channels.append(s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def _contrast_ratio(c1, c2):
    l1 = _relative_luminance(c1)
    l2 = _relative_luminance(c2)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def _sample_region_contrast(rgb_img, bbox):
    h, w, _ = rgb_img.shape
    x0 = max(0, int(bbox["x0"]))
    y0 = max(0, int(bbox["y0"]))
    x1 = min(w, int(bbox["x1"]))
    y1 = min(h, int(bbox["y1"]))
    crop = rgb_img[y0:y1, x0:x1]
    if crop.size < 16:
        return None

    flat = crop.reshape(-1, 3)
    lum = 0.2126 * flat[:, 0] + 0.7152 * flat[:, 1] + 0.0722 * flat[:, 2]
    order = np.argsort(lum)
    n = max(1, int(len(order) * 0.15))
    dark_avg = flat[order[:n]].mean(axis=0)
    light_avg = flat[order[-n:]].mean(axis=0)
    return round(float(_contrast_ratio(dark_avg, light_avg)), 2)


def run_accessibility_agent(state):
    bgr = cv2.imread(state["input"]["imagePath"])
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    elements = state["perception"]["detectedElements"]
    findings = []

    low_contrast = []
    for el in elements:
        if el["type"] == "container":
            continue
        ratio = _sample_region_contrast(rgb, el["bbox"])
        if ratio is not None and ratio < 4.5:
            low_contrast.append((el["text"], ratio))

    if low_contrast:
        low_contrast.sort(key=lambda item: item[1])
        worst_text, worst_ratio = low_contrast[0]
        findings.append({
            "sourceAgent": "accessibility_agent.py",
            "category": "Accessibility - Text Contrast",
            "claim": "Potentially weak foreground/background contrast detected in screenshot regions",
            "evidence": f"{len(low_contrast)} region(s) measured below WCAG 4.5:1 from pixels (lowest: '{worst_text}' at ~{worst_ratio}:1).",
            "severityHint": "High" if worst_ratio < 2.5 else "Medium",
            "confidence": 0.72,
            "requiresVerification": True
        })

    small_targets = [
        el for el in elements
        if el["type"] == "button" and (el["width"] < 44 or el["height"] < 24)
    ]
    if small_targets:
        sample = ", ".join(f"'{t['text']}' ({t['width']}x{t['height']}px)" for t in small_targets[:3])
        findings.append({
            "sourceAgent": "accessibility_agent.py",
            "category": "Accessibility - Target Size",
            "claim": "Interactive button targets may be smaller than recommended minimum size",
            "evidence": f"Buttons {sample} have compact bounding boxes; actual clickable padding requires DOM inspection.",
            "severityHint": "Medium",
            "confidence": 0.65,
            "requiresVerification": True
        })

    state["rawFindings"].extend(findings)

    return {
        "agent": "accessibility_agent.py",
        "summary": f"Checked {len(elements)} elements; found {len(findings)} accessibility issue(s)."
    }
