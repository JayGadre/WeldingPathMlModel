/* Both policies visit the same x at the same time and share one independent heat solution. */
const WeldSimulation = (() => {
  const clamp = (n, low, high) => Math.min(high, Math.max(low, n));
  const mix = (a, b, fraction) => a + (b - a) * fraction;
  const defaults = Object.freeze({voltage: 24, current: 180, speed: 5, asymmetry: 1});
  const efficiency = 0.80;
  function decodeResponse(encoded) {
    const bytes = Uint8Array.from(atob(encoded), char => char.charCodeAt(0));
    const view = new DataView(bytes.buffer);
    return Float32Array.from({length: bytes.length / 4}, (_, i) => view.getFloat32(4 * i, true));
  }
  function prepare(data, model) {
    const settings = data.physics;
    const cache = new Map();
    function compute(params) {
      const {voltage, current, speed, asymmetry} = params;
      const speedIndex = data.speeds.indexOf(speed);
      const powerW = efficiency * voltage * current;
      if (speedIndex < 0 || !Number.isFinite(powerW) || powerW < 2500 || powerW > 4500 ||
          !Number.isFinite(asymmetry) || Math.abs(asymmetry) > 1) throw new Error("Settings are outside the model range.");
      if (!cache.has(speed)) cache.set(speed, decodeResponse(data.response[speedIndex]));
      const response = cache.get(speed);
      const {nx, nt} = settings;
      const lengthMm = settings.length_m * 1000;
      const duration = lengthMm / speed;
      const distance = Array.from({length: nx}, (_, i) => lengthMm * i / (nx - 1));
      const tempScale = powerW / data.referencePowerW;
      const shapes = distance.map(x => Math.sin(Math.PI * x / lengthMm));
      function temperature(i, progress) {
        const frame = clamp(progress / settings.end_phase * (nt - 1), 0, nt - 1);
        const k = Math.floor(frame);
        const dT = mix(response[k * nx + i], response[Math.min(k + 1, nt - 1) * nx + i], frame - k);
        return settings.ambient_c + dT * tempScale;
      }
      function target(i, progress) {
        const temperatureC = temperature(i, progress);
        const expansion = Math.max(temperatureC - settings.ambient_c, 0) / settings.temperature_scale_c * shapes[i];
        return {temperatureC, yMm: settings.lateral_scale_mm * asymmetry * expansion,
          zMm: settings.vertical_scale_mm * expansion};
      }
      const actual = [], raw = [], time = [];
      for (let i = 0; i < nx; i++) {
        time[i] = distance[i] / speed;
        actual[i] = target(i, i / (nx - 1));
        raw[i] = model.predict({xM: distance[i] / 1000, timeS: time[i], powerW, speedMS: speed / 1000, asymmetry});
        if (!raw[i] || ![raw[i].temperatureC, raw[i].yMm, raw[i].zMm].every(Number.isFinite)) {
          throw new Error("The selected predictor returned an invalid waypoint.");
        }
      }
      const {limitMm, kernel} = data.control;
      const weightSum = kernel.reduce((a, b) => a + b, 0);
      function smooth(i, key) {
        return kernel.reduce((sum, weight, k) => {
          const j = clamp(i + k - Math.floor(kernel.length / 2), 0, nx - 1);
          return sum + weight * clamp(raw[j][key], -limitMm, limitMm);
        }, 0) / weightSum;
      }
      const fixed = distance.map(() => ({yMm: 0, zMm: 0}));
      const adaptive = distance.map((_, i) => ({yMm: smooth(i, "yMm"), zMm: smooth(i, "zMm")}));
      function errors(path) {
        return path.map((p, i) => Math.hypot(p.yMm - actual[i].yMm, p.zMm - actual[i].zMm));
      }
      return {params: {...params}, settings, powerW, energy: powerW / speed, lengthMm, duration,
        distance, time, actual, raw, fixed, adaptive, target, temperature,
        error: {fixed: errors(fixed), adaptive: errors(adaptive)}};
    }
    return compute;
  }
  function summary(run, last = run.distance.length - 1) {
    function describe(curve) {
      const values = curve.slice(0, last + 1);
      return {mean: values.reduce((a, b) => a + b, 0) / values.length, max: Math.max(...values)};
    }
    const fixed = describe(run.error.fixed), adaptive = describe(run.error.adaptive);
    return {fixed, adaptive, gain: fixed.mean > 1e-9 ? 100 * (1 - adaptive.mean / fixed.mean) : null};
  }
  // Sample the independently heated joint at the torch's actual time. Tool commands
  // are linear segments between waypoints. All cameras and readouts use this sample.
  function samplePass(run, progress) {
    const phase = clamp(progress, 0, 1);
    const position = phase * (run.distance.length - 1);
    const index = Math.floor(position), next = Math.min(index + 1, run.distance.length - 1);
    const fraction = position - index, x = phase * run.lengthMm;
    const field = run.distance.map((_, i) => run.target(i, phase));
    const temperatureC = mix(field[index].temperatureC, field[next].temperatureC, fraction);
    const s = run.settings;
    const lift = Math.sin(Math.PI * phase) * Math.max(0, temperatureC - s.ambient_c) / s.temperature_scale_c;
    const target = {yMm: s.lateral_scale_mm * run.params.asymmetry * lift, zMm: s.vertical_scale_mm * lift};
    function command(path) {
      return {yMm: mix(path[index].yMm, path[next].yMm, fraction),
              zMm: mix(path[index].zMm, path[next].zMm, fraction)};
    }
    const fixed = command(run.fixed), adaptive = command(run.adaptive);
    const error = point => Math.hypot(point.yMm - target.yMm, point.zMm - target.zMm);
    return {phase, index, x, time: phase * run.duration, field, temperatureC, target, fixed, adaptive,
            error: {fixed: error(fixed), adaptive: error(adaptive)}};
  }
  return {prepare, defaults, efficiency, summary, samplePass, clamp, mix};
})();
