"""Boundary checks for the Data & Probe Lead implementation."""
import math

import pytest

from lab25.geometry import box_errors, iou, prediction_errors, wilson_ci
from lab25.probe import convert_with, infer_convention


@pytest.mark.parametrize('coordinate', [True, math.nan, math.inf, -math.inf, '10'])
def test_invalid_coordinates_are_rejected(coordinate):
    box = [coordinate, 100, 500, 600]
    assert box_errors(box)
    assert iou(box, [100, 100, 500, 600]) == 0
    with pytest.raises(ValueError):
        convert_with(box, 800, 600, 'norm1000', 'xyxy')


def test_area_limits_are_exclusive():
    assert box_errors([0, 0, 2, 1000])
    assert box_errors([0, 0, 900, 1000])
    assert not box_errors([0, 0, 899, 1000])


def test_absolute_pixels_respects_non_square_dimensions():
    assert convert_with([60, 80, 300, 400], 800, 600,
                        'absolute_pixels', 'yxyx') == [100, 100, 500, 500]


def test_probe_tie_uses_declared_priority():
    sample = dict(raw_box=[100, 100, 500, 500],
                  gold_box_norm1000=[100, 100, 500, 500], img_w=1000, img_h=1000)
    result = infer_convention([sample])
    assert (result['inferred_scale'], result['inferred_order']) == ('norm1000', 'xyxy')
    assert len(result['hypotheses']) == 6


def test_malformed_prediction_and_wilson_counts():
    assert prediction_errors(None)
    with pytest.raises(ValueError):
        wilson_ci(4, 3)
    assert wilson_ci(0, 0) == (0, 1)


@pytest.mark.parametrize('scale', ['norm1000', 'relative01', 'absolute_pixels'])
@pytest.mark.parametrize('order', ['xyxy', 'yxyx'])
def test_converter_supports_each_measured_convention(scale, order):
    from run_lab import load_converter
    from pathlib import Path
    converter = load_converter(Path(__file__).resolve().parents[1] / 'submission')
    # Set only on this imported module; the submission constants remain unmeasured.
    converter.INFERRED_SCALE = scale
    converter.INFERRED_ORDER = order
    raw = [0.1, 0.2, 0.5, 0.6] if scale == 'relative01' else [100, 200, 500, 600]
    assert converter.to_standard_box(raw, 800, 600) == convert_with(raw, 800, 600, scale, order)
