import importlib.util
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("mfmodelc", ROOT / "tools/mfmodelc.py")
assert SPEC is not None and SPEC.loader is not None
MF = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MF)


def test_bedrock_animation_math_is_baked_without_runtime_expression_execution():
    value = MF.evaluate_animation_value("Math.sin(q.anim_time*120)*3", math.pi / 240.0)
    assert abs(value - 3.0) < 1e-6
    vector = MF.sample_channel([0, "Math.cos(query.anim_time*2)", 0], math.pi / 2.0, (0, 0, 0))
    assert abs(vector[1] + 1.0) < 1e-6


def test_animation_expression_evaluator_rejects_arbitrary_code_and_unknown_queries():
    for expression in ("__import__('os').system('id')", "q.player_name", "Math.random()"):
        try:
            MF.evaluate_animation_value(expression, 0.5)
        except ValueError:
            pass
        else:
            raise AssertionError(f"unsafe or unsupported expression was accepted: {expression}")


def test_bedrock_catmullrom_pre_post_and_step_keyframes_are_supported():
    channel = {
        "0.0": [0, 0, 0],
        "1.0": {"pre": [8, 0, 0], "post": [2, 0, 0], "lerp_mode": "catmullrom"},
        "2.0": {"pre": [10, 0, 0], "post": [10, 0, 0], "lerp_mode": "step"},
        "3.0": [20, 0, 0],
    }
    assert MF.sample_channel(channel, 1.0, (0, 0, 0)) == (2.0, 0.0, 0.0)
    assert abs(MF.sample_channel(channel, 1.5, (0, 0, 0))[0] - 5.5) < 1e-6
    assert MF.sample_channel(channel, 2.5, (0, 0, 0)) == (10.0, 0.0, 0.0)


def test_bedrock_two_value_cuboid_uv_maps_all_six_faces():
    cube = {"origin": [0, 0, 0], "size": [8, 16, 6], "uv": [28, 8]}
    rects = MF.bedrock_box_uv_rects(cube)
    assert rects["east"] == [28, 14, 6, 16]
    assert rects["west"] == [42, 14, 6, 16]
    assert rects["up"] == [34, 8, 8, 6]
    assert rects["down"] == [42, 8, 8, 6]
    assert rects["south"] == [34, 14, 8, 16]
    assert rects["north"] == [48, 14, 8, 16]
