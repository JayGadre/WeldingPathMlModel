import React, { useState } from 'react';
import { Cpu, Play, Settings, RefreshCw, BarChart2 } from 'lucide-react';
import { Line } from 'react-chartjs-2';
import { PINNLossStep } from '../types/simulation';

interface TrainingStudioProps {
  onStartTraining: (weights: {
    w_pde: number;
    w_ic: number;
    w_bc: number;
    w_data: number;
    w_mech: number;
    epochs: number;
  }) => Promise<void>;
  trainingHistory: PINNLossStep[];
  isTraining: boolean;
}

export const TrainingStudio: React.FC<TrainingStudioProps> = ({
  onStartTraining,
  trainingHistory,
  isTraining,
}) => {
  const [weights, setWeights] = useState({
    w_pde: 1.0,
    w_ic: 10.0,
    w_bc: 5.0,
    w_data: 5.0,
    w_mech: 2.0,
    epochs: 600,
  });

  const handleStart = () => {
    onStartTraining(weights);
  };

  const chartLabels = trainingHistory.map((h) => `Epoch ${h.epoch}`);
  const totalLossData = trainingHistory.map((h) => h.total_loss);
  const pdeLossData = trainingHistory.map((h) => h.pde_loss);
  const icLossData = trainingHistory.map((h) => h.ic_loss);
  const dataLossData = trainingHistory.map((h) => h.data_loss);

  const lossChartData = {
    labels: chartLabels,
    datasets: [
      { label: 'Total Loss (L_total)', data: totalLossData, borderColor: '#38bdf8', borderWidth: 2.5, pointRadius: 0 },
      { label: 'PDE Physics Residual (L_pde)', data: pdeLossData, borderColor: '#34d399', borderWidth: 1.8, borderDash: [4, 4], pointRadius: 0 },
      { label: 'Initial Cond. (L_ic)', data: icLossData, borderColor: '#fb7185', borderWidth: 1.5, pointRadius: 0 },
      { label: 'Data Observation (L_data)', data: dataLossData, borderColor: '#c084fc', borderWidth: 1.5, pointRadius: 0 },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { position: 'top' as const, labels: { color: '#94a3b8', font: { size: 10 } } },
    },
    scales: {
      x: { grid: { color: '#1e293b' }, ticks: { color: '#64748b', font: { size: 9 } } },
      y: { type: 'logarithmic' as const, grid: { color: '#1e293b' }, ticks: { color: '#64748b', font: { size: 9 } } },
    },
  };

  return (
    <div className="bg-slate-900/80 backdrop-blur-md border border-slate-800 rounded-2xl p-5 shadow-xl space-y-5 font-inter">
      <div className="flex items-center justify-between border-b border-slate-800 pb-3">
        <div className="flex items-center gap-2">
          <Cpu className="w-4 h-4 text-cyan-400" />
          <h2 className="font-outfit font-semibold text-slate-200 text-sm tracking-wide">
            PINN Training Studio — Custom Physics Loss Weighting
          </h2>
        </div>
        <span className="text-[10px] text-cyan-400 bg-cyan-500/10 border border-cyan-500/30 px-2 py-0.5 rounded font-mono">
          L = λ_pde L_pde + λ_ic L_ic + λ_bc L_bc + λ_data L_data + λ_mech L_mech
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-12 gap-5">
        {/* Loss Weight Sliders */}
        <div className="md:col-span-5 space-y-3.5 bg-slate-950/60 p-4 rounded-xl border border-slate-800">
          <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-300 font-outfit">
            <Settings className="w-3.5 h-3.5 text-cyan-400" />
            <span>Loss Weighting Hyperparameters</span>
          </div>

          {/* PDE Loss Weight */}
          <div>
            <div className="flex justify-between text-xs mb-1">
              <span className="text-slate-400">PDE Residual Weight (λ_pde)</span>
              <span className="font-mono text-emerald-400 font-bold">{weights.w_pde.toFixed(1)}</span>
            </div>
            <input
              type="range"
              min="0.1"
              max="20.0"
              step="0.5"
              value={weights.w_pde}
              onChange={(e) => setWeights({ ...weights, w_pde: parseFloat(e.target.value) })}
              className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-emerald-400"
            />
          </div>

          {/* Initial Condition Weight */}
          <div>
            <div className="flex justify-between text-xs mb-1">
              <span className="text-slate-400">Initial Cond. Weight (λ_ic)</span>
              <span className="font-mono text-cyan-400 font-bold">{weights.w_ic.toFixed(1)}</span>
            </div>
            <input
              type="range"
              min="0.1"
              max="50.0"
              step="1.0"
              value={weights.w_ic}
              onChange={(e) => setWeights({ ...weights, w_ic: parseFloat(e.target.value) })}
              className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-cyan-400"
            />
          </div>

          {/* Boundary Condition Weight */}
          <div>
            <div className="flex justify-between text-xs mb-1">
              <span className="text-slate-400">Boundary Cond. Weight (λ_bc)</span>
              <span className="font-mono text-indigo-400 font-bold">{weights.w_bc.toFixed(1)}</span>
            </div>
            <input
              type="range"
              min="0.1"
              max="30.0"
              step="1.0"
              value={weights.w_bc}
              onChange={(e) => setWeights({ ...weights, w_bc: parseFloat(e.target.value) })}
              className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-indigo-400"
            />
          </div>

          {/* Data Loss Weight */}
          <div>
            <div className="flex justify-between text-xs mb-1">
              <span className="text-slate-400">Data Observation Weight (λ_data)</span>
              <span className="font-mono text-rose-400 font-bold">{weights.w_data.toFixed(1)}</span>
            </div>
            <input
              type="range"
              min="0.0"
              max="50.0"
              step="1.0"
              value={weights.w_data}
              onChange={(e) => setWeights({ ...weights, w_data: parseFloat(e.target.value) })}
              className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-rose-400"
            />
          </div>

          {/* Mechanical Strain Loss Weight */}
          <div>
            <div className="flex justify-between text-xs mb-1">
              <span className="text-slate-400">Strain Loss Weight (λ_mech)</span>
              <span className="font-mono text-amber-400 font-bold">{weights.w_mech.toFixed(1)}</span>
            </div>
            <input
              type="range"
              min="0.1"
              max="20.0"
              step="0.5"
              value={weights.w_mech}
              onChange={(e) => setWeights({ ...weights, w_mech: parseFloat(e.target.value) })}
              className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-amber-400"
            />
          </div>

          {/* Training Epochs Slider */}
          <div>
            <div className="flex justify-between text-xs mb-1">
              <span className="text-slate-400">Training Epochs</span>
              <span className="font-mono text-purple-400 font-bold">{weights.epochs}</span>
            </div>
            <input
              type="range"
              min="100"
              max="1200"
              step="50"
              value={weights.epochs}
              onChange={(e) => setWeights({ ...weights, epochs: parseInt(e.target.value) })}
              className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-purple-400"
            />
          </div>

          <button
            onClick={handleStart}
            disabled={isTraining}
            className="w-full py-2.5 px-4 bg-gradient-to-r from-cyan-500 to-indigo-600 hover:from-cyan-400 hover:to-indigo-500 text-white font-outfit font-semibold text-xs rounded-xl shadow-lg shadow-cyan-500/20 flex items-center justify-center gap-2 transition-all disabled:opacity-50 mt-2"
          >
            {isTraining ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
            <span>{isTraining ? 'TRAINING PINN MODEL...' : 'TRAIN PINN MODEL NOW'}</span>
          </button>
        </div>

        {/* Live Loss Curves Chart */}
        <div className="md:col-span-7 bg-slate-950/60 p-4 rounded-xl border border-slate-800 flex flex-col justify-between">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-300 font-outfit">
              <BarChart2 className="w-3.5 h-3.5 text-cyan-400" />
              <span>Real-Time Physics Loss Convergence</span>
            </div>
            {trainingHistory.length > 0 && (
              <span className="text-xs font-mono text-cyan-300 font-bold">
                Final Loss: {trainingHistory[trainingHistory.length - 1].total_loss.toExponential(3)}
              </span>
            )}
          </div>

          <div className="h-64">
            <Line options={chartOptions} data={lossChartData} />
          </div>
        </div>
      </div>
    </div>
  );
};
