"""Save visually selected gold labels for the nine images ready for annotation.

These are reference annotations, not model predictions. Inspect the gold previews
in outputs/gold_review before using them as the team's final ground truth.
Existing gold rows are preserved; use annotate_boxes.py --redo to refine a box.
"""
from pathlib import Path
import subprocess
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from lab25.io_utils import load_gold

DAMAGE_CLAIM = 'Customer reports the package arrived damaged.'
LABELS = [
    ('probe', 'probe_damage', 'damage', [650, 880, 735, 945], DAMAGE_CLAIM, None,
     'the torn lower-right corner of the cardboard box, with exposed packing foam'),
    ('probe', 'probe_invoice', 'invoice', [350, 375, 755, 405],
     'Customer requests reimbursement of 13.89 EUR.', None, 'the SUMME EUR 13,89 total field'),
    ('probe', 'probe_pod', 'pod', [240, 585, 565, 730],
     'Courier reports the package was delivered at the door.', None, 'the package at the door'),
    ('sweep', 'sweep_damage', 'damage', [640, 655, 850, 955], DAMAGE_CLAIM, None,
     'the crushed lower-right corner of the shipping box'),
    ('main', 'main_damage', 'damage', [245, 160, 690, 715], DAMAGE_CLAIM, None,
     'the visibly crushed cardboard package'),
    ('main', 'main_invoice', 'invoice', [145, 435, 720, 595],
     'Customer requests reimbursement of 52.90 EUR.', None,
     'the handwritten total amount 52,90 below the horizontal line'),
    ('abstention', 'abs_blur_invoice', 'invoice', None,
     'Customer requests reimbursement of 100.00 EUR.', 'BLURRY', 'the invoice total amount'),
    ('abstention', 'abs_occluded_invoice', 'invoice', None,
     'Customer requests reimbursement of 100.00 USD.', 'OCCLUDED', 'the obscured invoice total amount'),
    ('abstention', 'abs_missing_damage', 'damage', None, DAMAGE_CLAIM,
     'MISSING_EVIDENCE', 'visible damage on a package'),
]


def main():
    existing = load_gold(ROOT / 'submission')
    for split, iid, category, box, claim, reason, evidence in LABELS:
        if iid in existing:
            print(f'Preserved existing annotation: {iid}')
            continue
        path = ROOT / 'submission' / 'images' / split / f'{iid}.jpg'
        args = [sys.executable, '-X', 'utf8', str(ROOT / 'src' / 'annotate_boxes.py'),
                '--submission', str(ROOT / 'submission'), '--split', split,
                '--image', path.name, '--category', category, '--claim', claim,
                '--evidence', evidence,
                '--notes', 'AI-assisted visual reference annotation; team should review the gold preview.']
        if box:
            with Image.open(path) as im:
                w, h = im.size
            pixels = [box[0] * w / 1000, box[1] * h / 1000,
                      box[2] * w / 1000, box[3] * h / 1000]
            args.extend(['--decision', 'APPROVE', '--box', *map(str, pixels)])
        else:
            args.extend(['--reason', reason])
        if iid == 'main_invoice':
            args.append('--handwriting')
        subprocess.run(args, check=True, cwd=ROOT)


if __name__ == '__main__':
    main()
