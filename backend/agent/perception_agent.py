import base64
import io
import cv2
import numpy as np
from PIL import Image, ImageDraw


def _get_dominant_color(img_rgb, x0, y0, x1, y1):
    h, w, _ = img_rgb.shape
    crop = img_rgb[max(0, y0):min(h, y1), max(0, x0):min(w, x1)]
    if crop.size == 0:
        return {"r": 255, "g": 255, "b": 255}
    mean = crop.mean(axis=(0, 1))
    return {"r": int(mean[0]), "g": int(mean[1]), "b": int(mean[2])}


def _try_ocr(pil_img):
    try:
        import pytesseract
        data = pytesseract.image_to_data(pil_img, output_type=pytesseract.Output.DICT)
        blocks = []
        n = len(data.get("text", []))
        for i in range(n):
            txt = (data["text"][i] or "").strip()
            conf = int(float(data["conf"][i])) if str(data["conf"][i]) != "-1" else 0
            if txt and conf > 20:
                x0 = int(data["left"][i])
                y0 = int(data["top"][i])
                w = int(data["width"][i])
                h = int(data["height"][i])
                blocks.append({
                    "text": txt,
                    "confidence": conf,
                    "bbox": {"x0": x0, "y0": y0, "x1": x0 + w, "y1": y0 + h}
                })
        return blocks
    except Exception:
        return []


def run_perception_agent(state):
    image_path = state["input"]["imagePath"]
    bgr = cv2.imread(image_path)
    if bgr is None:
        raise ValueError("Could not decode uploaded image.")

    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    height, width, _ = rgb.shape
    mean_brightness = int(np.mean(rgb))

    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 40, 120)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (9, 3))
    dilated = cv2.dilate(edges, kernel, iterations=1)
    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    ocr_blocks = _try_ocr(Image.fromarray(rgb))
    detected_elements = []

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        if w < 18 or h < 10:
            continue
        if w > width * 0.95 and h > height * 0.95:
            continue

        bg_color = _get_dominant_color(rgb, x, y, x + w, y + h)
        avg_channel = (bg_color["r"] + bg_color["g"] + bg_color["b"]) / 3.0
        color_spread = max(bg_color["r"], bg_color["g"], bg_color["b"]) - min(bg_color["r"], bg_color["g"], bg_color["b"])

        el_type = "text_or_label"
        if 55 <= w <= 320 and 24 <= h <= 75 and color_spread > 28 and avg_channel < 220:
            el_type = "button"
        elif w >= 120 and 22 <= h <= 65 and avg_channel >= 220:
            el_type = "input_field"
        elif w > 320 and h > 100:
            el_type = "container"

        matched_text = ""
        for ob in ocr_blocks:
            ob_box = ob["bbox"]
            if ob_box["x0"] >= x - 6 and ob_box["x1"] <= x + w + 6 and ob_box["y0"] >= y - 6 and ob_box["y1"] <= y + h + 6:
                matched_text = (matched_text + " " + ob["text"]).strip()

        detected_elements.append({
            "id": f"el-{len(detected_elements) + 1}",
            "type": el_type,
            "text": matched_text or f"{el_type} ({w}x{h})",
            "bbox": {"x0": int(x), "y0": int(y), "x1": int(x + w), "y1": int(y + h)},
            "width": int(w),
            "height": int(h),
            "confidence": 85 if matched_text else 70,
            "bgColor": bg_color
        })

    annotated = Image.fromarray(rgb)
    draw = ImageDraw.Draw(annotated)
    for el in detected_elements:
        box = el["bbox"]
        color = (5, 150, 105) if el["type"] == "button" else (37, 99, 235)
        draw.rectangle([box["x0"], box["y0"], box["x1"], box["y1"]], outline=color, width=2)

    buf = io.BytesIO()
    annotated.save(buf, format="PNG")
    encoded = base64.b64encode(buf.getvalue()).decode("ascii")

    state["perception"] = {
        "width": int(width),
        "height": int(height),
        "meanBrightness": mean_brightness,
        "ocrBlocks": ocr_blocks,
        "detectedElements": detected_elements,
        "annotatedImageBase64": f"data:image/png;base64,{encoded}"
    }

    return {
        "agent": "perception_agent.py",
        "summary": f"Detected {len(detected_elements)} UI elements and {len(ocr_blocks)} OCR blocks ({width}x{height}px)."
    }
