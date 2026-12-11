"""Verify real probe evidence and render comparison previews without calling a model."""
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from client import GENESIS, chain_hash
from lab25.geometry import iou
from lab25.io_utils import load_gold, read_jsonl, sha256_file, sha256_text
from lab25.parsing import extract_raw_box
from lab25.probe import infer_convention
from run_lab import load_converter


def main():
    sub = ROOT / 'submission'
    probe = json.loads((sub / 'convention_probe.json').read_text(encoding='utf-8'))
    traces = read_jsonl(sub / 'raw_traces.jsonl')
    previous = GENESIS
    trace_by_id = {}
    for trace in traces:
        assert trace['prev_hash'] == previous, 'Broken trace chain'
        assert trace['hash'] == chain_hash(previous, trace), 'Trace hash mismatch'
        assert trace['trace_id'] not in trace_by_id, 'Duplicate trace ID'
        trace_by_id[trace['trace_id']] = trace
        previous = trace['hash']
    gold = load_gold(sub)
    converter = load_converter(sub)
    assert (converter.INFERRED_SCALE, converter.INFERRED_ORDER) == (probe['inferred_scale'], probe['inferred_order'])
    assert {r['image_id'] for r in probe['images']} == {iid for iid, g in gold.items() if g['split'] == 'probe'}
    out = ROOT / 'outputs' / 'probe_review'
    out.mkdir(parents=True, exist_ok=True)
    samples = []
    for row in probe['images']:
        trace = trace_by_id[row['trace_id']]
        g = gold[row['image_id']]
        path = sub / g['file']
        assert trace['stage'] == 'probe' and trace['image_id'] == row['image_id']
        assert trace['backend'] == 'openai' and 'qwen3-vl' in trace['model'].lower()
        assert trace['latency_ms'] > 0
        assert trace['image_sha256'] == sha256_file(path) == g['sha256']
        assert trace['prompt_sha256'] == sha256_text(trace['system_prompt'] + '\n\n' + trace['user_prompt'])
        assert extract_raw_box(trace['raw_response']) == row['raw_box']
        assert (trace.get('processed_image_wh') or trace['request_params']['sent_image_wh']) == [row['img_w'], row['img_h']]
        assert row['gold_box_norm1000'] == g['gold_box_norm1000']
        converted = converter.to_standard_box(row['raw_box'], row['img_w'], row['img_h']) if row['raw_box'] else None
        assert converted == row['converted_box_norm1000']
        assert abs(iou(converted, g['gold_box_norm1000']) - row['iou_with_gold']) < 0.000051
        samples.append({'raw_box': row['raw_box'], 'gold_box_norm1000': g['gold_box_norm1000'],
                        'img_w': row['img_w'], 'img_h': row['img_h']})
        image = Image.open(path).convert('RGB')
        w, h = image.size
        for box, color in [(g['gold_box_norm1000'], 'lime'), (converted, 'red')]:
            if box:
                px = [v * (w if j % 2 == 0 else h) / 1000 for j, v in enumerate(box)]
                ImageDraw.Draw(image).rectangle(px, outline=color, width=max(3, max(w, h) // 300))
        image.thumbnail((900, 1000))
        image.save(out / (row['image_id'] + '.png'))
    inferred = infer_convention(samples)
    assert inferred['hypotheses'] == probe['hypotheses']
    assert inferred['mean_iou'] == probe['mean_iou']
    result = {'verified': True, 'trace_chain_records': len(traces), 'probe_images': len(samples),
              'scale': probe['inferred_scale'], 'order': probe['inferred_order'],
              'mean_iou': probe['mean_iou'], 'trace_chain_head': previous}
    (ROOT / 'outputs' / 'probe_validation.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
