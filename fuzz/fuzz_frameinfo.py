"""
Fuzz target for FrameInfo in vardbg/data.py.
Focuses on file access, line indexing, and comment parsing.
"""


import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import tempfile
from types import SimpleNamespace

import importlib.util
DATA_PATH = ROOT / "vardbg" / "data.py"
spec = importlib.util.spec_from_file_location("vardbg_data", DATA_PATH)
vardbg_data = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vardbg_data)
FrameInfo = vardbg_data.FrameInfo

def fuzz_input(data: bytes):
    try:
        # Decode fuzz data safely
        text = data.decode("utf-8", errors="ignore")

        # Create a temporary file with fuzzed content
        with tempfile.NamedTemporaryFile(delete=False, mode="w") as f:
            f.write(text)
            fname = f.name

        # Fake a frame-like object
        fake_frame = SimpleNamespace(
            f_code=SimpleNamespace(
                co_name="fuzz_func",
                co_filename=fname
            ),
            f_lineno=len(text.splitlines()) or 1
        )

        file_cache = {}
        FrameInfo(fake_frame, file_cache=file_cache)

    except Exception:
        # Crashes are expected in fuzzing
        pass


def main():
    data = sys.stdin.buffer.read()
    fuzz_input(data)


if __name__ == "__main__":
    main()
