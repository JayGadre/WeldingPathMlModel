import React from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import { Line } from 'react-chartjs-2';
import { TelemetryPoint } from '../types/simulation';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

interface PlotsPanelProps {
  telemetry: TelemetryPoint[];
}

export const PlotsPanel: React.FC<PlotsPanelProps> = ({ telemetry }) => {
  if (!telemetry || telemetry.length === 0) return null;

  const labels = telemetry.map((pt) => pt.x_m.toFixed(2));
  const plannedY = telemetry.map((pt) => pt.planned[1] * 1000);
  const actualY = telemetry.map((pt) => pt.actual[1] * 1000);
  const pinnY = telemetry.map((pt) => pt.pinn_predicted[1] * 1000);
  const adaptiveY = telemetry.map((pt) => pt.adaptive_corrected[1] * 1000);

  const dev3DUnadapted = telemetry.map((pt) => pt.deviation_3d_mm);
  const dev3DPredicted = telemetry.map((pt) => pt.predicted_deviation_3d_mm);

  const tempGT = telemetry.map((pt) => pt.temperature_ground_truth_c);
  const tempPINN = telemetry.map((pt) => pt.temperature_pinn_c);

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top' as const,
        labels: { color: '#94a3b8', font: { size: 10 } }
      },
    },
    scales: {
      x: {
        grid: { color: '#1e293b' },
        ticks: { color: '#64748b', font: { size: 9 } },
        title: { display: true, text: 'Weld Seam Position X (m)', color: '#64748b', font: { size: 10 } }
      },
      y: {
        grid: { color: '#1e293b' },
        ticks: { color: '#64748b', font: { size: 9 } }
      }
    }
  };

  const trajectoryData = {
    labels,
    datasets: [
      { label: 'Planned (Yellow)', data: plannedY, borderColor: '#facc15', borderWidth: 2, pointRadius: 0 },
      { label: 'Actual Seam (Red)', data: actualY, borderColor: '#f43f5e', borderWidth: 2.5, pointRadius: 0 },
      { label: 'PINN Prediction (Blue)', data: pinnY, borderColor: '#38bdf8', borderWidth: 2, borderDash: [4, 4], pointRadius: 0 },
      { label: 'Adaptive Corrected (Green)', data: adaptiveY, borderColor: '#10b981', borderWidth: 2, pointRadius: 0 }
    ]
  };

  const deviationData = {
    labels,
    datasets: [
      { label: 'Unadapted Fixed Error (mm)', data: dev3DUnadapted, borderColor: '#f43f5e', backgroundColor: 'rgba(244, 63, 94, 0.1)', fill: true, borderWidth: 2, pointRadius: 0 },
      { label: 'PINN Predicted Error (mm)', data: dev3DPredicted, borderColor: '#38bdf8', borderWidth: 1.8, borderDash: [3, 3], pointRadius: 0 }
    ]
  };

  const tempThermalData = {
    labels,
    datasets: [
      { label: 'Ground Truth Temp (°C)', data: tempGT, borderColor: '#f97316', borderWidth: 2, pointRadius: 0 },
      { label: 'PINN Predicted Temp (°C)', data: tempPINN, borderColor: '#a855f7', borderWidth: 2, borderDash: [4, 4], pointRadius: 0 }
    ]
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-4 h-64">
        <h3 className="text-xs font-semibold text-slate-300 mb-2 font-inter">Lateral Trajectory Comparison (mm)</h3>
        <div className="h-48">
          <Line options={chartOptions} data={trajectoryData} />
        </div>
      </div>

      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-4 h-64">
        <h3 className="text-xs font-semibold text-slate-300 mb-2 font-inter">3D Trajectory Tracking Deviation (mm)</h3>
        <div className="h-48">
          <Line options={chartOptions} data={deviationData} />
        </div>
      </div>

      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-4 h-64">
        <h3 className="text-xs font-semibold text-slate-300 mb-2 font-inter">Workpiece Temperature Field (°C)</h3>
        <div className="h-48">
          <Line options={chartOptions} data={tempThermalData} />
        </div>
      </div>
    </div>
  );
};
