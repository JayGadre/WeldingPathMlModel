# Phase 1 scientific contract: reduced-order seam demonstration

The model covers a 0.30 m long seam, with a 10 mm thick steel plate and an **effective heated strip width of 40 mm**. It is deliberately a 1D approximation; the effective strip is a modelling choice, not a resolved weld pool. Mild-steel constants: conductivity 40 W/(m K), density 7850 kg/m³, specific heat 600 J/(kg K), ambient 20 °C. Thermal diffusivity is `k/(rho*c)` in m²/s.

Temperature follows

```
dT/dt = alpha*d²T/dx² + P*g_sigma(x-v*t)/(rho*c*A_eff) - beta*(T-20)
```

where `A_eff=0.010*0.040 m²`, `sigma=0.010 m`, `beta=0.015 /s`, and the finite-domain Gaussian `g_sigma` integrates to 1 and has units `1/m`. `P` is effective deposited power in W. Thus every RHS term is °C/s. Ends have zero heat flux. The initial plate is ambient, power stops after the torch exits, and output continues to `1.2*L/v`. The explicit scheme substeps below its diffusion/cooling stability bound. Scenarios use 2500–4500 W and 0.003–0.008 m/s. The allowed maximum is 1100 °C; this model excludes melting and weld-pool behaviour.

The **illustrative seam-displacement proxy** is, in millimetres,

```
H(x,t) = max(T(x,t)-20, 0) / 200
S(x)   = sin(pi*x/L)
u_y    = 1.0 * asymmetry * S * H
u_z    = 0.45 * S * H
```

`asymmetry` is a controlled signed fixture/heating imbalance in `[-1,1]`; the five generated levels are -1, -0.5, 0, 0.5, and 1. The proxy enforces zero displacement at `t=0` and the two clamped seam endpoints. It represents a moving joint for a feedback demonstration. It is **not** calibrated thermoelasticity, permanent plastic distortion, a finite-element result, or a weld-quality label. A top-view image measures `u_y` only; `u_z` remains model-only in the MVP.
