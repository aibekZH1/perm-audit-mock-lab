import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_cli(args):
    cmd = [sys.executable, "-m", "src.ioc_cli"] + args
    return subprocess.run(cmd, cwd=PROJECT_ROOT, capture_output=True, text=True)


def test_cli_writes_csv(tmp_path):
    inp = tmp_path / "dataset"
    out = tmp_path / "outputs"
    inp.mkdir()
    (inp / "sample.txt").write_text(
        "hxxps://example[.]com/a 203.0.113.77 test@example.com",
        encoding="utf-8",
    )

    r = run_cli(["--input", str(inp), "--out", str(out)])
    assert r.returncode == 0

    csv_path = out / "iocs_summary.csv"
    assert csv_path.exists()

    content = csv_path.read_text(encoding="utf-8")
    assert "ioc_type,value,count" in content  # header

    assert "url,https://example.com/a" in content
    assert "ipv4,203.0.113.77" in content
    assert "email,test@example.com" in content


def test_cli_returns_2_when_input_missing(tmp_path):
    missing = tmp_path / "nope"
    out = tmp_path / "outputs"
    r = run_cli(["--input", str(missing), "--out", str(out)])
    assert r.returncode == 2
    assert "input not found" in (r.stdout + r.stderr).lower()
