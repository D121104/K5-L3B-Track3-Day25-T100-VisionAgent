"""Offline dataset audit for Data & Probe; does not load .env or call a model."""
from collections import Counter
import json
from pathlib import Path
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from lab25.constants import SPLITS, SPLIT_COUNTS
from lab25.geometry import box_errors
from lab25.io_utils import gold_schema_errors, load_gold, sha256_file, list_split_images


def main():
    sub = ROOT / 'submission'
    gold = load_gold(sub)
    errors = gold_schema_errors(gold)
    images = []
    ids, hashes = Counter(), Counter()
    for split in SPLITS:
        paths = list_split_images(sub, split)
        if len(paths) != SPLIT_COUNTS[split]:
            errors.append(f'{split}: image count {len(paths)}, expected {SPLIT_COUNTS[split]}')
        for path in paths:
            digest = sha256_file(path)
            ids[path.stem] += 1
            hashes[digest] += 1
            with Image.open(path) as im:
                im.load()
                w, h = im.size
                if im.getexif():
                    errors.append(f'{path.stem}: EXIF still present')
            row = gold.get(path.stem)
            if row is None:
                errors.append(f'{path.stem}: missing gold annotation')
            else:
                expected = path.relative_to(sub).as_posix()
                if (row.get('file'), row.get('split'), row.get('sha256'),
                    row.get('width'), row.get('height')) != (expected, split, digest, w, h):
                    errors.append(f'{path.stem}: gold path/split/hash/dimensions mismatch')
                if row.get('gold_box_norm1000') is not None:
                    errors.extend(f'{path.stem}: {e}' for e in box_errors(row['gold_box_norm1000']))
            images.append({'image_id': path.stem, 'split': split, 'width': w, 'height': h,
                           'sha256': digest, 'has_gold': row is not None})
    errors.extend(f'{iid}: duplicate image_id' for iid, n in ids.items() if n > 1)
    errors.extend('Duplicate image SHA-256: ' + sha for sha, n in hashes.items() if n > 1)
    errors.extend(f'{iid}: gold has no matching image' for iid in gold if iid not in ids)
    errors = list(dict.fromkeys(errors))
    report = {'image_count': len(images), 'gold_count': len(gold), 'errors': errors, 'images': images}
    out = ROOT / 'outputs'
    out.mkdir(exist_ok=True)
    (out / 'data_audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    lines = ['# Data audit (offline)', '', '| Split | Images | Gold | Expected |', '|---|---:|---:|---:|']
    for split in SPLITS:
        n_images = sum(r['split'] == split for r in images)
        n_gold = sum(g['split'] == split for g in gold.values())
        lines.append(f'| {split} | {n_images} | {n_gold} | {SPLIT_COUNTS[split]} |')
    lines += ['', '## Remaining dataset errors', ''] + [f'- {e}' for e in errors]
    if not errors:
        lines.append('No structural dataset errors. Human review of content, privacy and provenance is still required.')
    (out / 'data_audit.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))
    print('\nThis audit covers dataset structure, not model results, image provenance or privacy clearance.')
    return int(bool(errors))


if __name__ == '__main__':
    sys.exit(main())
