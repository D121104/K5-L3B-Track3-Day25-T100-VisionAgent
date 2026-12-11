"""Hình học box & thống kê. Hệ chuẩn duy nhất: [xmin, ymin, xmax, ymax] trong 0–1000."""
from __future__ import annotations

import math

from .constants import ABSTAIN_REASONS, BOX_AREA_MAX, BOX_AREA_MIN, DECISIONS


def iou(box_a, box_b) -> float:
    """IoU của 2 box [xmin, ymin, xmax, ymax] (cùng hệ toạ độ).

    - Trả 0.0 nếu một trong hai box là None / rỗng / suy biến (diện tích 0).
    - Kết quả nằm trong [0, 1].
    """
    boxes = []
    for box in (box_a, box_b):
        if not isinstance(box, (list, tuple)) or len(box) != 4:
            return 0.0
        if any(isinstance(v, bool) or not isinstance(v, (int, float))
               or not math.isfinite(v) for v in box):
            return 0.0
        x1, y1, x2, y2 = box
        if x2 <= x1 or y2 <= y1:
            return 0.0
        boxes.append(box)
    a, b = boxes
    intersection = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(
        0, min(a[3], b[3]) - max(a[1], b[1]))
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - intersection
    return intersection / union


def box_area_ratio(box) -> float:
    """Tỉ lệ diện tích box (0–1000) so với toàn ảnh."""
    x1, y1, x2, y2 = map(float, box)
    return max(0.0, x2 - x1) * max(0.0, y2 - y1) / 1_000_000.0


def box_errors(box) -> list[str]:
    """Danh sách lỗi của một box chuẩn 0–1000 (rỗng = hợp lệ).

    Quy tắc (theo đề, Bước 5 – quy tắc 2):
      * đúng 4 số (int/float, không phải bool, không NaN)
      * 0 <= xmin < xmax <= 1000 và 0 <= ymin < ymax <= 1000
      * BOX_AREA_MIN < area_ratio < BOX_AREA_MAX
    """
    if not isinstance(box, (list, tuple)) or len(box) != 4:
        return ["box must contain exactly four numbers"]
    if any(isinstance(v, bool) or not isinstance(v, (int, float))
           or not math.isfinite(v) for v in box):
        return ["box coordinates must be finite numbers, excluding bool"]
    errors = []
    x1, y1, x2, y2 = box
    if not (0 <= x1 < x2 <= 1000 and 0 <= y1 < y2 <= 1000):
        errors.append("box coordinates must be ordered and within 0..1000")
    if not BOX_AREA_MIN < box_area_ratio(box) < BOX_AREA_MAX:
        errors.append("box area ratio must be strictly between the allowed limits")
    return errors


def prediction_errors(pred: dict) -> list[str]:
    """Kiểm tra schema + nhất quán abstain/box của 1 dòng prediction (rỗng = hợp lệ).

    Quy tắc 1: abstain == True  -> decision == "ABSTAIN", abstain_reason ∈ ABSTAIN_REASONS,
                                   box_norm1000 là None hoặc [].
    Quy tắc 2: abstain == False -> decision ∈ {APPROVE, REJECT}, abstain_reason là None,
                                   box_norm1000 hợp lệ theo box_errors().
    Cũng yêu cầu: image_id (str), category (str), latency_ms > 0, model_name (str).
    """
    if not isinstance(pred, dict):
        return ["prediction must be a dict"]
    errors = []
    for key in ("image_id", "category", "model_name"):
        if not isinstance(pred.get(key), str) or not pred[key].strip():
            errors.append(f"{key} must be a nonempty string")
    latency = pred.get("latency_ms")
    if (isinstance(latency, bool) or not isinstance(latency, (int, float))
            or not math.isfinite(latency) or latency <= 0):
        errors.append("latency_ms must be finite and positive")
    abstain = pred.get("abstain")
    if not isinstance(abstain, bool):
        errors.append("abstain must be a bool")
    elif abstain:
        if pred.get("decision") != "ABSTAIN":
            errors.append("abstaining prediction must have decision ABSTAIN")
        if pred.get("abstain_reason") not in ABSTAIN_REASONS:
            errors.append("abstain_reason is invalid")
        box = pred.get("box_norm1000")
        if box is not None and box != []:
            errors.append("abstaining prediction must not have a box")
    else:
        if pred.get("decision") not in ("APPROVE", "REJECT"):
            errors.append("non-abstaining decision must be APPROVE or REJECT")
        if pred.get("abstain_reason") is not None:
            errors.append("non-abstaining prediction must have null abstain_reason")
        errors.extend(box_errors(pred.get("box_norm1000")))
    return errors


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson score cho tỉ lệ k/n. n == 0 -> (0.0, 1.0)."""
    if not 0 <= k <= n:
        raise ValueError("Wilson counts require 0 <= k <= n")
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    denominator = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    half_width = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return max(0.0, center - half_width), min(1.0, center + half_width)
