const WeldCalculations = (() => {
  function render(run, data, model, i) {
    const s=run.settings,p=run.params,x=run.distance[i],t=run.time[i],a=run.actual[i],net=run.raw[i],cmd=run.adaptive[i];
    const f=(n,d=3)=>n.toFixed(d);
    const alpha=s.conductivity_w_m_k/(s.density_kg_m3*s.heat_capacity_j_kg_k);
    const area=s.thickness_m*s.effective_width_m, dx=s.length_m/(s.nx-1);
    const heat=Math.max(0,a.temperatureC-s.ambient_c)/s.temperature_scale_c, shape=Math.sin(Math.PI*x/run.lengthMm);
    document.getElementById("sample-label").textContent=f(x,0)+" mm";
    const list=document.getElementById("sample-readings");list.replaceChildren();
    for(const [key,value] of [["Arrival time",f(t,2)+" s"],["Reference temperature",f(a.temperatureC,1)+" °C"],
      ["Target lateral offset",f(a.yMm)+" mm"],["Target height offset",f(a.zMm)+" mm"],
      ["Fixed error",f(run.error.fixed[i])+" mm"],["Corrected error",f(run.error.adaptive[i])+" mm"]]){
      const row=document.createElement("div"),term=document.createElement("dt"),description=document.createElement("dd");
      term.textContent=key;description.textContent=value;row.append(term,description);list.append(row);
    }
    document.getElementById("method-model").textContent=model.name;
    const steps=document.getElementById("steps");steps.replaceChildren();
    function add(title,description,equation,value,extra=false){
      const box=document.createElement(extra?"details":"article");box.className="card step"+(extra?" supplement":"");
      const head=document.createElement(extra?"summary":"h2"),p=document.createElement("p"),eq=document.createElement("code"),out=document.createElement("p");
      head.textContent=title;p.textContent=description;eq.className="equation";eq.textContent=equation;
      out.className="substitution";out.textContent=value;box.append(head,p,eq,out);steps.append(box);
    }
    add("1. Convert electrical input to heat","Multiply arc power by the fraction deposited in the plate. Divide by travel speed in mm/s to get energy per millimetre.",
      "P = η V I       q = P / v",
      `0.80 × ${p.voltage} V × ${p.current} A = ${f(run.powerW,0)} W. At ${p.speed} mm/s the heat input is ${f(run.energy,1)} J/mm.`);
    add("2. Advance the source along the seam","Each robot reaches the same waypoint at the same time. The source travels along the centre of a 300 mm seam.",
      "xₛ = v t       tᵢ = xᵢ / v       tₑₙd = L / v",
      `The torch reaches ${f(x,0)} mm at ${f(t,2)} s. The full pass takes ${f(run.duration,2)} s.`);
    add("3. Solve the transient heat equation","Heat spreads along a steel strip. A Gaussian distributes power around the torch, and the last term cools the strip towards ambient. The source is normalized over the finite length.",
      "A = thickness × effective width       α = k / (ρ c)\ng(x,t) = exp[−(x−vt)²/(2σ²)] / ∫₀ᴸ exp[−(ξ−vt)²/(2σ²)] dξ\n∂T/∂t = α ∂²T/∂x² + P g(x,t)/(ρ c A) − β (T−T₀)",
      `A = ${s.thickness_m} × ${s.effective_width_m} = ${area.toFixed(4)} m². α = ${alpha.toExponential(3)} m²/s. The reference temperature here is ${f(a.temperatureC,2)} °C.`);
    add("4. Calculate the target seam","A demonstration formula couples local temperature rise to transverse movement and height. The sine shape fixes the endpoints. The asymmetry setting determines the direction of lateral movement.",
      "H = max(T−T₀, 0) / 200       S = sin(πx/L)\ny* = (1.00 mm) a S H       z* = (0.45 mm) S H",
      `H = ${f(heat)}, S = ${f(shape)}, a = ${p.asymmetry}. The simulated target offsets are (${f(a.yMm)}, ${f(a.zMm)}) mm. These coefficients represent an illustrative deformation proxy.`);
    if(data.model.format==="seamnet-v1"){
      add("5. Predict the waypoint offsets","The selected network receives position, time, power, speed and fixture asymmetry. It uses its trained weights to predict temperature and offsets independently of the reference solution.",
        "q = [2x/L−1, 2tv/(1.2L)−1, (P−3500)/1000, (v−0.0055)/0.0025, a]\nh₀ = q       hₗ = tanh(Wₗ hₗ₋₁ + bₗ)       o = W₄ h₃ + b₄\nT̂ = 20 + 200 o₀       ŷ = 1.00 o₁       ẑ = 0.45 o₂",
        `Using metres and seconds, ${model.architecture.join(" → ")} gives ${model.parameters.toLocaleString()} trained parameters. The estimate here is ${f(net.temperatureC,2)} °C and (${f(net.yMm)}, ${f(net.zMm)}) mm.`);
    }else{
      add("5. Predict the waypoint offsets","The configured predictor is evaluated at the time of arrival.",model.formula || "[x, t, P, v, a] → [T̂, ŷ, ẑ]",
        `${model.name} predicts ${f(net.temperatureC,2)} °C and (${f(net.yMm)}, ${f(net.zMm)}) mm.`);
    }
    add("6. Generate the two toolpaths","The fixed controller keeps the programmed offsets at zero. The adaptive controller bounds each predicted offset and smooths five adjacent predicted waypoints, repeating the endpoint values at the edges.",
      "u ∈ {ŷ, ẑ}       bᵢ = clip(uᵢ, −3, +3) mm\ncᵢ = (bᵢ₋₂ + 2bᵢ₋₁ + 3bᵢ + 2bᵢ₊₁ + bᵢ₊₂) / 9\npfixed = (xᵢ, 0, 0)       padaptive = (xᵢ, cʸᵢ, cᶻᵢ)",
      `Fixed command (${f(x,0)}, 0, 0) mm. Model command (${f(x,0)}, ${f(cmd.yMm)}, ${f(cmd.zMm)}) mm. Both simulated tools follow their commands exactly.`);
    add("7. Measure tracking error","Compare each command with the same time-matched target. The result images use all 101 waypoints. The percentage uses the mean error of the fixed pass as its reference.",
      "eᵢ = √[(ytool−y*)² + (ztool−z*)²]\nē = Σ eᵢ / N       eₘₐₓ = max(eᵢ)\nreduction (%) = 100 × (1 − ēadaptive / ēfixed)",
      `At this waypoint the fixed error is ${f(run.error.fixed[i])} mm and the corrected error is ${f(run.error.adaptive[i])} mm. A zero reference mean leaves the percentage undefined.`);
    add("Reading the 3D views","X is the distance travelled, Y is lateral movement and Z is height. The full workcell has a perspective orbit camera and three orthographic cameras. The live end-view chart uses equal millimetre scales on both axes.",
      "Top = (x, y)       Side = (x, z)       End = (y, z)\n3D display point = (x, m y, m z),   m = 1 or 16\nMeasured distance = √[(ytool−ytarget)² + (ztool−ztarget)²]",
      `At x = ${f(x,0)} mm, the corrected end-view marker is at (${f(cmd.yMm)}, ${f(cmd.zMm)}) mm and the target is at (${f(a.yMm)}, ${f(a.zMm)}) mm. Camera angle and visual magnification affect only the drawing. The articulated robot illustrates ideal execution of the commanded path.`,true);
    add("Numerical scheme and material constants","The source integral uses trapezoidal quadrature. The explicit finite difference solver uses reflected endpoints for insulated ends. Power switches off when the torch exits. The saved field includes a cooling interval after the pass.",
      "T(x,0) = T₀       ∂T/∂x |₀,ᴸ = 0\nDₓₓTᵢ = (Tᵢ₊₁ − 2Tᵢ + Tᵢ₋₁) / Δx²\nTᵢⁿ⁺¹ = Tᵢⁿ + Δt [αDₓₓTᵢ + P gᵢ/(ρcA) − β(Tᵢ−T₀)]\nΔt ≤ 0.40 / (2α/Δx² + β)\nT(P) = T₀ + (P / P_ref) [T(P_ref) − T₀]",
      `ρ = ${s.density_kg_m3} kg/m³, c = ${s.heat_capacity_j_kg_k} J/(kg·K), k = ${s.conductivity_w_m_k} W/(m·K), β = ${s.cooling_per_s} s⁻¹, σ = ${s.source_sigma_m} m, T₀ = ${s.ambient_c} °C. Δx = ${f(1000*dx,0)} mm. For each selectable speed the bundled solver response at ${data.referencePowerW} W is scaled linearly in power. The browser interpolates adjacent saved times for each arrival.`,true);
    if(data.model.format==="seamnet-v1"){
      add("Model training and comparison","The project generated 120 numerical scenarios. It kept 84 for training, 18 for model selection and 18 for testing. The supervised model and the PINN continuation started from the same baseline checkpoint.",
        "Ldata = mean[((prediction − label) / scale)²],  scale = [200 °C, 1 mm, 0.45 mm]\nR = ∂T̂/∂t − α∂²T̂/∂x² − Pg/(ρcA) + β(T̂−T₀)\nLIC = mean[((T̂−20)/200)² + ŷ² + (ẑ/0.45)²] at t=0\nLBC = mean[((L/200)∂T̂/∂x)² + ŷ² + (ẑ/0.45)²] at x=0,L\nLPINN = Ldata + 0.15 mean[(R/30)²] + 0.10 (LIC + 0.10 LBC)",
        "The additional PINN penalties use ambient temperature and zero offsets initially, and zero end flux and offsets at the boundaries. Model selection used validation displacement error. The active model above supplies this run’s commands.",true);
    }
  }
  return {render};
})();
