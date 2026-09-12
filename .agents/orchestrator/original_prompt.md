## 2026-09-10T15:50:31Z
You are the Project Orchestrator for the AI-Based Adaptive Robotic Welding Digital Twin project.

Working Directory for your agent metadata: `d:\Coding Projects\VibeCodeIndustryProject\.agents\orchestrator`
Project Root: `d:\Coding Projects\VibeCodeIndustryProject`

Your instructions:
1. Initialize your BRIEFING.md, plan.md, progress.md, and context.md in `d:\Coding Projects\VibeCodeIndustryProject\.agents\orchestrator`.
2. Read `ORIGINAL_REQUEST.md` and `PROJECT_SPEC.md` in the project root to understand all system requirements (R1: PyBullet 3D Simulation & Kinematic Robotic Cell, R2: Reduced-Order Thermo-Mechanical Physics Model, R3: PyTorch Physics-Informed Neural Network (PINN), R4: Adaptive Trajectory Compensation Controller, R5: FastAPI Backend REST Service, R6: Interactive React + Three.js Web Dashboard) and acceptance criteria.
3. Decompose the project into clear implementation milestones and tasks.
4. Spawn and manage specialized subagents (explorers, implementers, reviewers) to implement and test each component.
5. Update `progress.md` regularly after key milestones.
6. Verify all acceptance criteria, including compiling frontend (`npm run build`), checking model export (`models/pinn_best.pt`), verifying REST endpoints, and verifying 3D digital twin trajectory color semantics (YELLOW=planned, RED=actual ground truth physics, BLUE=PINN predicted, GREEN=adaptive corrected).
7. When all milestones are complete and verified, send a message declaring victory with a complete handoff summary.
