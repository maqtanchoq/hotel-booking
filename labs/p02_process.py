"""Observe a child waiting for input, then writing a file and exiting."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    if len(sys.argv) == 3:
        output = Path(sys.argv[1])
        print(f"child={os.getpid()} parent={os.getppid()} waiting", flush=True)
        input()
        output.write_text(sys.argv[2] + "\n", encoding="utf-8")
        return

    with tempfile.TemporaryDirectory() as directory:
        for value in ("confirmed", "rechecked"):
            output = Path(directory) / "child-result.txt"
            output.unlink(missing_ok=True)
            with subprocess.Popen(
                [sys.executable, __file__, str(output), value],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True,
            ) as child:
                print(child.stdout.readline().strip())
                print(f"before input: alive={child.poll() is None}, file={output.exists()}")
                child.communicate(input="\n", timeout=5)
                print(f"after input: exit={child.returncode}, saved={output.read_text().strip()}")


if __name__ == "__main__":
    main()
