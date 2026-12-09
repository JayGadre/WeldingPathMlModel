/* Public predictor contract: predict({xM,timeS,powerW,speedMS,asymmetry})
   returns {temperatureC,yMm,zMm}. Only this module understands model weights. */
const WeldPredictor = (() => {
  function load(artifact, physics) {
    if (artifact.format === "custom") {
      const custom = globalThis.createWeldPredictor?.(Object.freeze({...physics}));
      if (!custom || typeof custom.predict !== "function" || !custom.name) {
        throw new Error("The model adapter must supply a name and a predict function.");
      }
      return custom;
    }
    if (artifact.format !== "seamnet-v1") throw new Error("Unsupported model format.");
    const layers = artifact.layers;
    return {
      name: artifact.name,
      architecture: [5, ...layers.map(layer => layer.bias.length)],
      parameters: layers.reduce((sum, layer) => sum + layer.bias.length * (layer.weight[0].length + 1), 0),
      predict({xM, timeS, powerW, speedMS, asymmetry}) {
        let vector = [
          2 * xM / physics.length_m - 1,
          2 * timeS * speedMS / (physics.length_m * physics.end_phase) - 1,
          (powerW - 3500) / 1000, (speedMS - 0.0055) / 0.0025, asymmetry
        ];
        layers.forEach(({weight, bias}, index) => {
          vector = weight.map((row, unit) => {
            let sum = bias[unit];
            for (let k = 0; k < row.length; k++) sum += row[k] * vector[k];
            return index === layers.length - 1 ? sum : Math.tanh(sum);
          });
        });
        return {
          temperatureC: physics.ambient_c + physics.temperature_scale_c * vector[0],
          yMm: physics.lateral_scale_mm * vector[1],
          zMm: physics.vertical_scale_mm * vector[2]
        };
      }
    };
  }
  return {load};
})();
