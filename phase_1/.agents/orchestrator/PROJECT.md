# Project: Phase 1 Welding Path Optimization Simulation

## Architecture
- `config.py` - Configuration and constants.
- `material.py` - Temperature-dependent material properties for mild steel.
- `heat_source.py` - Moving heat source model (e.g. Goldak or Rosenthal).
- `temperature.py` - Transient temperature field solver.
- `deformation.py` - Thermal strain and deformation computation.
- `dataset.py` - Dataset generation pipeline and CSV output.
- `main.py` - Main entry point running the pipeline.
- `verify.py` - Script verifying output correctness and plausibility.

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| 1 | Physics Specification | Create `PHYSICS_SPEC.md` documenting physics domain analysis, equations, variables, factors modelled and simplified. | none | PLANNED |
| 2 | Implementation | Implement modular python scripts (`config.py`, `material.py`, `heat_source.py`, `temperature.py`, `deformation.py`, `dataset.py`, `main.py`) producing CSV dataset. | 1 | PLANNED |
| 3 | Verification | Create `verify.py` to validate CSV output constraints, ensure physics rules apply. Generate `requirements.txt`. | 2 | PLANNED |
| 4 | Documentation | Create `README.md` and `WALKTHROUGH.md` documenting the pipeline, run instructions, and CSV data dictionary. | 3 | PLANNED |

## Code Layout
- `phase_1/`
  - `config.py`
  - `material.py`
  - `heat_source.py`
  - `temperature.py`
  - `deformation.py`
  - `dataset.py`
  - `main.py`
  - `verify.py`
  - `requirements.txt`
  - `README.md`
  - `WALKTHROUGH.md`
  - `PHYSICS_SPEC.md`
