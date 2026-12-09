"""Current Phase 1 entry point. Run from the repository root."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from phase_1.generate import generate


if __name__ == "__main__":
    result = generate(Path("data/mvp"))
    print(f"Generated {len(result['scenarios'])} reduced-order scenarios in data/mvp")
