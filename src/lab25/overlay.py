"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    x1, y1, x2, y2 = (float(v) for v in box)
    px1 = max(0, min(img_w, int(round(x1 * img_w / 1000.0))))
    py1 = max(0, min(img_h, int(round(y1 * img_h / 1000.0))))
    px2 = max(0, min(img_w, int(round(x2 * img_w / 1000.0))))
    py2 = max(0, min(img_h, int(round(y2 * img_h / 1000.0))))
    return [px1, py1, px2, py2]


def _draw_labeled_box(
    draw: ImageDraw.ImageDraw,
    box,
    img_w: int,
    img_h: int,
    color: tuple[int, int, int],
    label: str,
    width: int,
    font,
    label_below: bool = False,
) -> None:
    x1, y1, x2, y2 = norm1000_to_pixels(box, img_w, img_h)
    rx1 = max(0, min(img_w - 1, x1))
    ry1 = max(0, min(img_h - 1, y1))
    rx2 = max(0, min(img_w - 1, x2))
    ry2 = max(0, min(img_h - 1, y2))
    if rx2 < rx1:
        rx1, rx2 = rx2, rx1
    if ry2 < ry1:
        ry1, ry2 = ry2, ry1
    draw.rectangle([rx1, ry1, rx2, ry2], outline=color, width=width)

    tb = draw.textbbox((0, 0), label, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    pad = 3
    if label_below:
        ly = min(img_h - th - 2 * pad, ry2 + 2)
    else:
        ly = max(0, ry1 - th - 2 * pad)
    lx = max(0, min(img_w - tw - 2 * pad, rx1))
    draw.rectangle([lx, ly, lx + tw + 2 * pad, ly + th + 2 * pad], fill=color)
    draw.text((lx + pad, ly + pad), label, fill=(255, 255, 255), font=font)


def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(image_path) as raw_im:
        im = ImageOps.exif_transpose(raw_im).convert("RGB")

    w, h = im.size
    stroke = max(3, int(round(min(w, h) * 0.006)))
    draw = ImageDraw.Draw(im)
    font = ImageFont.load_default()

    if gold_box:
        _draw_labeled_box(draw, gold_box, w, h, GOLD_COLOR, "GOLD", stroke, font, label_below=False)
    if pred_box:
        _draw_labeled_box(draw, pred_box, w, h, PRED_COLOR, "PRED", stroke, font, label_below=True)

    if caption:
        tb = draw.textbbox((0, 0), caption, font=font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        pad = 4
        draw.rectangle([0, 0, min(w, tw + 2 * pad), min(h, th + 2 * pad)], fill=(0, 0, 0))
        draw.text((pad, pad), caption, fill=(255, 255, 255), font=font)

    im.save(out, format="PNG")
    return out
