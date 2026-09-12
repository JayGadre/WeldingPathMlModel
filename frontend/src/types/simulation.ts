export interface SimulationConfig {
  scenario: 'NOMINAL' | 'RIGID_DISPLACEMENT' | 'THERMAL_WARPING' | 'STRONG_WARPING' | 'PARAMETER_VARIATION';
  heat_input: float;
  speed: float;
  thermal_diffusivity: float;
  thermal_expansion: float;
  seam_length: float;
  num_points: int;
  thickness?: float;
}

export type float = number;
export type int = number;

export interface TelemetryPoint {
  step: number;
  x_m: number;
  t_s: number;
  planned: [number, number, number];
  actual: [number, number, number];
  pinn_predicted: [number, number, number];
  adaptive_corrected: [number, number, number];
  deviation_vector: [number, number, number];
  deviation_3d_mm: number;
  predicted_deviation_3d_mm: number;
  temperature_ground_truth_c: number;
  temperature_pinn_c: number;
}

export interface MetricStats {
  mean_y_mm: number;
  mean_z_mm: number;
  mean_3d_mm: number;
  max_3d_mm: number;
  rms_3d_mm: number;
}

export interface SimulationMetrics {
  unadapted_fixed_path: MetricStats;
  adaptive_corrected_path: MetricStats;
  pinn_prediction_error: MetricStats;
  percentage_improvement: number;
}

export interface SimulationResponse {
  config: SimulationConfig;
  metrics: SimulationMetrics;
  telemetry: TelemetryPoint[];
}

export interface PINNLossStep {
  epoch: number;
  total_loss: number;
  pde_loss: number;
  ic_loss: number;
  bc_loss: number;
  data_loss: number;
  mech_loss: number;
}

export interface PINNEvalMetric {
  mae: number;
  rmse: number;
  max_error: number;
  r2: number;
}

export interface PINNEvalResponse {
  evaluation_metrics: {
    temperature: PINNEvalMetric;
    lateral_deformation_m: PINNEvalMetric;
    vertical_deformation_m: PINNEvalMetric;
    '3d_deviation_m': PINNEvalMetric;
  };
  training_history: PINNLossStep[];
}
