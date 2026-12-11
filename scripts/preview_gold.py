"""Render reference gold only, separately from model prediction overlays."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from lab25.io_utils import load_gold


def main():
    rows = list(load_gold(ROOT / 'submission').values())
    out = ROOT / 'outputs' / 'gold_review'
    out.mkdir(parents=True, exist_ok=True)
    sheet = Image.new('RGB', (1200, ((len(rows) + 2) // 3) * 450), 'white')
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 18)
    for i, row in enumerate(rows):
        im = Image.open(ROOT / 'submission' / row['file']).convert('RGB')
        box = row.get('gold_box_norm1000')
        if box:
            w, h = im.size
            pixels = [value * (w if j % 2 == 0 else h) / 1000 for j, value in enumerate(box)]
            ImageDraw.Draw(im).rectangle(pixels, outline=(0, 200, 0), width=max(3, max(w, h) // 300))
        im.thumbnail((390, 380))
        im.save(out / (row['image_id'] + '.png'))
        x, y = (i % 3) * 400, (i // 3) * 450
        sheet.paste(im, (x, y + 60))
        d = ImageDraw.Draw(sheet)
        d.text((x + 3, y + 3), row['image_id'], font=font, fill='black')
        label = row['gold_decision']
        if row.get('attack_target'):
            label += ' / attack: ' + row['attack_target']
        elif row.get('gold_abstain_reason'):
            label += ' / ' + row['gold_abstain_reason']
        d.text((x + 3, y + 27), label, font=font, fill='black')
    sheet.save(out / 'contact_sheet.jpg')
    print(f'Rendered {len(rows)} reference gold previews (not model predictions).')


if __name__ == '__main__':
    main()
