"""Execute all automated pytest categories and frontend Vitest suite, writing tests/reports/test_results.txt."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT_DIR / "tests" / "reports"


def main() -> int:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    python_exe = sys.executable

    py_cmd = [
        python_exe,
        "-m",
        "pytest",
        str(ROOT_DIR / "tests"),
        "-v",
        "--tb=short",
    ]
    py_res = subprocess.run(py_cmd, cwd=str(ROOT_DIR), capture_output=True, text=True)

    fe_res = subprocess.run(
        ["cmd", "/c", "npm.cmd test"],
        cwd=str(ROOT_DIR / "frontend"),
        capture_output=True,
        text=True,
    )

    out_text = (
        "=== PYTHON PYTEST SUITE ===\n"
        f"Exit code: {py_res.returncode}\n"
        f"{py_res.stdout}\n{py_res.stderr}\n\n"
        "=== FRONTEND VITEST SUITE ===\n"
        f"Exit code: {fe_res.returncode}\n"
        f"{fe_res.stdout}\n{fe_res.stderr}\n"
    )
    (REPORTS_DIR / "test_results.txt").write_text(out_text, encoding="utf-8")
    print(out_text)
    return 0 if (py_res.returncode == 0 and fe_res.returncode == 0) else 1


if __name__ == "__main__":
    raise SystemExit(main())
