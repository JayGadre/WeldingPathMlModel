# Teamwork Project Prompt — Final

> Status: Launched & Fully Verified — All Acceptance Criteria Fulfilled
> Goal: Multi-agent execution of the interactive PINN digital twin, physics simulator, training studio, and 3D web platform.

Interactive Physics-Informed AI Digital Twin for Adaptive Robotic Welding featuring parameter configuration with physical explanations, custom PINN loss weight training, second-by-second 3D animated simulation playback, and multi-agent architecture.

Working directory: `d:\Coding Projects\VibeCodeIndustryProject`
Integrity mode: `development`

## Subagent Roster

1. `frontend_engineer`: Lead Frontend Engineer building React, TypeScript, Three.js, Parameter Glossary, Timeline Playback, and PINN Training Studio.
2. `backend_engineer`: Lead Backend Engineer managing FastAPI REST API server, simulation execution, and dataset generation.
3. `ml_engineer`: Lead AI/ML Engineer designing PyTorch PINN model, autograd heat PDE loss, and custom loss weighting ($\lambda_{ic}, \lambda_{bc}, \lambda_{pde}, \lambda_{data}, \lambda_{mech}$).
4. `orchestration_agent`: Lead Orchestration Engineer organizing repository architecture into `frontend/`, `backend/`, `ml/`, and `simulation/`.
5. `goal_auditor_agent`: Lead Quality Auditor verifying acceptance criteria and zero-bug builds.

## Requirements & Acceptance Criteria Verification

### R1. Physics Parameter Configurator & Educational Explanations
- [x] Interactive UI allowing users to adjust Heat Input ($Q$), Welding Speed ($v$), Ambient Temp ($T_{amb}$), Thermal Diffusivity ($\alpha$), Thermal Expansion ($\alpha_T$), Cooling Coefficient ($h_{cool}$), and Thickness.
- [x] Interactive glossary card displaying mathematical formulas, units, physical explanations, and real-world welding distortion impact tooltips for every parameter.

### R2. Custom PINN Training Studio with Loss Weighting
- [x] Adjustable sliders for Initial Condition Weight ($\lambda_{ic}$), Boundary Condition Weight ($\lambda_{bc}$), PDE Residual Weight ($\lambda_{pde}$), Data Observation Weight ($\lambda_{data}$), Mechanical Loss Weight ($\lambda_{mech}$), and Epoch count.
- [x] Live PINN training execution triggering backend training loop, plotting real-time epoch loss curves ($L_{total}, L_{pde}, L_{ic}, L_{bc}, L_{data}, L_{mech}$), and exporting updated model checkpoint.

### R3. Second-by-Second Animated 3D Simulation & Telemetry Playback
- [x] Step scrubber slider ($0.0\text{s} - 100.0\text{s}$), Play, Pause, Reset, Step Back, Step Forward controls.
- [x] Second-by-second telemetric breakdown of melt pool temperature $T(x,t)$, ground truth deformation $[u_{y\_gt}, u_{z\_gt}]$, PINN predictions $[\hat{u}_y, \hat{u}_z]$, and torch adaptive compensation offsets $[\Delta y, \Delta z]$.
- [x] 3D Three.js canvas rendering 4 color-coded trajectories:
  - **YELLOW**: Planned Path (Nominal target)
  - **RED**: Actual Path (Ground truth deformed seam)
  - **BLUE**: PINN Predicted Path (Neural net prediction)
  - **GREEN**: Adaptive Corrected Path (Torch compensation path)

### R4. Error & Accuracy Analytics Dashboard
- [x] Mean 3D Error, Max Error, RMS Error comparing Unadapted Fixed Path vs PINN Adaptive Path ($73.35\%$ error reduction).
- [x] PINN Temperature RMSE, $u_y$ RMSE, $u_z$ RMSE, 3D Deviation RMSE, and $R^2$ validation scores.

### R5. Repository & Multi-Agent Architecture Organization
- [x] Repository structured into `frontend/`, `backend/`, `ml/`, `simulation/`, and `models/`.
- [x] Frontend builds cleanly with zero TypeScript compilation errors (`npm run build`).
