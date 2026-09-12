import { SimulationConfig, SimulationResponse, PINNEvalResponse } from '../types/simulation';

const API_BASE = '/api';

export const fetchHealth = async () => {
  const res = await fetch(`${API_BASE}/health`);
  return res.json();
};

export const fetchConfig = async () => {
  const res = await fetch(`${API_BASE}/config`);
  return res.json();
};

export const runSimulation = async (config: Partial<SimulationConfig>): Promise<SimulationResponse> => {
  const res = await fetch(`${API_BASE}/simulation/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(config),
  });
  if (!res.ok) {
    throw new Error(`Simulation execution failed: ${res.statusText}`);
  }
  return res.json();
};

export const fetchLatestResults = async (): Promise<SimulationResponse> => {
  const res = await fetch(`${API_BASE}/results/latest`);
  return res.json();
};

export const fetchPINNMetrics = async (): Promise<PINNEvalResponse> => {
  const res = await fetch(`${API_BASE}/pinn/metrics`);
  return res.json();
};

export const trainPINN = async (params?: object): Promise<any> => {
  const res = await fetch(`${API_BASE}/pinn/train`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params ?? {}),
  });
  if (!res.ok) {
    throw new Error(`PINN training failed: ${res.statusText}`);
  }
  return res.json();
};
