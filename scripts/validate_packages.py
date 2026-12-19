"""Validate package structure and execute each suite in isolation."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
packages = sorted(p.parent for p in root.glob("**/methodology.md") if p.parts[len(root.parts)] in {"models", "metrics"})
required = ["README.md", "methodology.md", "data-dictionary.md", "sources.md", "walkthrough.md", "validation.md"]
failed = []
if not packages:
    raise SystemExit("No packages discovered")
for package in packages:
    missing = [x for x in required if not (package / x).is_file()]
    missing += [x for x in ("implementation", "examples", "tests") if not (package / x).is_dir() or not any(p.is_file() for p in (package / x).rglob("*"))]
    if missing:
        failed.append((str(package), missing))
        continue
    result = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests"], cwd=package)
    if result.returncode:
        failed.append((str(package), result.returncode))
print(f"Packages: {len(packages)}; failures: {failed}")
sys.exit(bool(failed))
