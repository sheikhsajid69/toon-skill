import subprocess
import sys
from pathlib import Path


def test_cli_uniform_array():
    script_path = Path(__file__).parent.parent / "scripts" / "to_toon.py"
    fixture_path = Path(__file__).parent / "fixtures" / "uniform_array.json"

    result = subprocess.run(
        [sys.executable, str(script_path), str(fixture_path)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert result.stdout.strip() != ""


def test_cli_nested_mixed():
    script_path = Path(__file__).parent.parent / "scripts" / "to_toon.py"
    fixture_path = Path(__file__).parent / "fixtures" / "nested_mixed.json"

    result = subprocess.run(
        [sys.executable, str(script_path), str(fixture_path)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert result.stdout.strip() != ""
