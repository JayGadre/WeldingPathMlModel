# Software-only adaptive welding MVP

## College presentation

Open [Weld Path Lab](dashboard/index.html) directly in a browser. This self-contained presentation runs offline, including the predictor. Set voltage, current, travel speed and signed fixture asymmetry, then select **Run simulation**. Both robots visit the same 101 waypoints at the same times. The right panel uses predictions from the trained model. The comparison uses the two numerical paths, without camera input. At the end of a pass, **Run results** displays two downloadable PNGs. **Calculations** works through a chosen waypoint using that run's parameters.

The two 3D workcells show an articulated robot on a rail over a clamped steel plate. Drag either view or use its arrow keys to orbit both, or choose a shared top, side, or end camera. Three live measurement plots show travel versus lateral offset (X–Y), travel versus height (X–Z), and the cross-section through the current torch (Y–Z). Use **1× · true scale** to see the small physical offsets, or **16× · magnified** for a projector. The fit, error calculations and measurement plots always use physical millimetres. The renderer projects shaded 3D meshes locally and caches the fixture, including on browsers without WebGL.

On **Run results**, the dashed line is the simulated target at torch arrival. Orange marks the fixed path and green marks the corrected path. Each PNG includes the top and side traces plus an equal-scale end view at the waypoint with the largest fixed-path error. Both images use that same cross-section. Select **Enlarge plot** for a larger classroom view. Model scores describe the simulation proxy and ideal waypoint execution.

To use a new trained model, change only `model_ref` in [dashboard/config.json](dashboard/config.json) and run the following from the project root.

```powershell
.venv\Scripts\python.exe -m mvp.build_dashboard
```

This rebuilds both `dashboard/index.html` and `output/mvp/demo.html`. The checked-in HTML also works on a machine without Python. A compatible SeamNet PyTorch checkpoint can be referenced directly, including the trained PINN. A different architecture can provide a trusted local JavaScript adapter as the reference. Its contract is in [dashboard/predictor.js](dashboard/predictor.js). Define `globalThis.createWeldPredictor(physics)` to return `{name, predict, formula?}`. Each synchronous `predict({xM,timeS,powerW,speedMS,asymmetry})` must return finite `{temperatureC,yMm,zMm}` values in those units. Bundle the adapter's weights with the module so it can run offline.

The presentation uses the project's 1D reference solution for speeds from 3 to 8 mm/s in 0.5 mm/s steps. At each speed the generator saves one reference temperature-rise field at 3500 W. Constant material properties and the linear source/cooling terms make the field scale linearly with deposited power. Every control change recalculates the 101 target waypoints, model predictions, bounded commands and measured errors. The five-point filter acts on the sequence of predicted waypoint offsets at arrival time. The animated torch assumes ideal execution of those commands. This pass measures different samples from the seven whole-seam snapshots in the earlier benchmark.

This is the **current** workflow. The root `PROJECT_SPEC.md`, older backend/frontend, old `models/pinn_best.pt`, and `phase_1/welding_dataset.csv` are legacy prototypes with different equations and are not used for the metrics below.

## Scope and model

The 1D heat solver generates a controlled seam-displacement proxy. The presentation compares a nominal straight toolpath with a bounded, smoothed toolpath using the trained network. Its error measures the distance between each commanded waypoint and the simulated seam at the time of arrival. See [phase_1/PHYSICS_SPEC.md](phase_1/PHYSICS_SPEC.md) for the physical assumptions.

## Run from the repository root

Install Python 3.12 and create a local environment. CPU PyTorch is sufficient.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install numpy opencv-python-headless
.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv\Scripts\python.exe -m unittest phase_1.checks mvp.checks -v
.venv\Scripts\python.exe -m phase_1.generate
.venv\Scripts\python.exe -m phase_1.diagnostics
.venv\Scripts\python.exe -m phase_2.train --kind baseline --steps 500
.venv\Scripts\python.exe -m phase_2.train --kind baseline_extended --steps 800
.venv\Scripts\python.exe -m phase_2.train --kind pinn --steps 800
.venv\Scripts\python.exe -m phase_2.evaluate
.venv\Scripts\python.exe -m mvp.build_dashboard
```

Open `output/mvp/demo.html` in a browser, or serve `output/mvp` locally with `python -m http.server 8765 --directory output/mvp` and visit `http://127.0.0.1:8765/demo.html`. `output/mvp/phase1_diagnostics.html`, `output/mvp/model_comparison.json`, and `output/mvp/metrics.json` hold the checks and results. The generated dataset contains 120 scenarios, split by scenario ID into 84 train, 18 validation, and 18 test runs. Training and validation point sampling never mixes those scenario IDs.

`baseline_extended` continues the supervised baseline for the same number of steps as the PINN. The PINN also starts from the baseline checkpoint, then fine-tunes with heat-equation, initial-condition, and boundary losses. The supplied presentation references the extended supervised model, selected by validation displacement MAE in that experiment. To present a different trained checkpoint, update the reference and rebuild.

## Earlier synthetic camera experiment

`python -m mvp.run --vision-benchmark` reproduces the earlier four-policy synthetic-camera experiment into `output/mvp/vision_benchmark.html` and `metrics.json`. That experiment reports errors over seven whole-seam snapshots per held-out scenario. The college dashboard reports the current pass's errors using model predictions only. All deformation labels in both experiments come from the documented simulation proxy.
