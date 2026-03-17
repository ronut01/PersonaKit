from pathlib import Path

from personakit import PersonaKit
from personakit.runtime import compose_system_prompt, render_behavior_block


def _build_policy(tmp_path: Path):
    pk = PersonaKit(data_dir=tmp_path / "data")
    pk.ingest_profile(
        "runtime_user",
        {
            "tone": "direct",
            "formality": 0.4,
            "directness": 0.85,
            "verbosity": 0.3,
            "structure_preference": 0.7,
            "caution": 0.65,
            "decision_style": "pragmatic",
        },
    )
    pk.update_recent_state(
        "runtime_user",
        {
            "busy": True,
            "needs_concise_output": True,
        },
    )
    policy = pk.build_behavior_policy("runtime_user", "short_reply")
    return pk, policy


def test_render_behavior_block_outputs_readable_sections(tmp_path: Path) -> None:
    _, policy = _build_policy(tmp_path)
    block = render_behavior_block(policy)

    assert f'Behavior Policy for task "{policy.task_type}":' in block
    assert "Voice:" in block
    assert "Structure:" in block
    assert "Decision Bias:" in block
    assert "Avoid:" in block
    assert "selected from" not in block


def test_condition_system_prompt_uses_rendered_behavior_block(tmp_path: Path) -> None:
    _, policy = _build_policy(tmp_path)
    block = render_behavior_block(policy)
    prompt = compose_system_prompt("Write a short reply.", policy)

    assert block in prompt
    assert prompt.startswith("Write a short reply.")
