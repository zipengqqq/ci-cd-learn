from __future__ import annotations

import subprocess
import sys
from pathlib import Path

def test_main_module_can_run_as_script():
    project_root = Path(__file__).resolve().parents[1]
    main_file = project_root / "app" / "main.py"

    command = [
        sys.executable,
        "-c",
        (
            "import runpy, uvicorn; "
            "uvicorn.run = lambda *args, **kwargs: print(args[0]); "
            f"runpy.run_path({str(main_file)!r}, run_name='__main__')"
        ),
    ]

    result = subprocess.run(command, cwd=project_root, capture_output=True, text=True)

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "app.main:app"
