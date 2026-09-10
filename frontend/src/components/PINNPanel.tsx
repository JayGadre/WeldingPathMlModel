import React from 'react';
import { Cpu, Flame, Database, CheckCircle2 } from 'lucide-react';
import { PINNEvalResponse } from '../types/simulation';

interface PINNPanelProps {
  pinnData: PINNEvalResponse | null;
}

export const PINNPanel: React.FC<PINNPanelProps> = ({ pinnData }) => {
  if (!pinnData) {
    return (
      <div className="bg-slate-900/80 backdrop-blur-md border border-slate-800 rounded-2xl p-5 shadow-xl text-center text-slate-400 text-xs font-inter">
        Loading PINN Physics Metrics...
      </div>
    );
  }

  const evalMetrics = pinnData.evaluation_metrics;
  const latestLoss = pinnData.training_history.length > 0 ? pinnData.training_history[pinnData.training_history.length - 1] : null;

  return (
    <div className="bg-slate-900/80 backdrop-blur-md border border-slate-800 rounded-2xl p-5 shadow-xl space-y-4">
      <div className="flex items-center justify-between border-b border-slate-800 pb-3">
        <div className="flex items-center gap-2">
          <Cpu className="w-4 h-4 text-cyan-400" />
          <h2 className="font-outfit font-semibold text-slate-200 text-sm tracking-wide">
            Physics-Informed Loss & Model Accuracy
          </h2>
        </div>
        <span className="text-xs font-mono text-cyan-400 font-semibold bg-cyan-500/10 border border-cyan-500/30 px-2 py-0.5 rounded-md">
          PyTorch autograd PDE
        </span>
      </div>

      {/* Physics Loss Components Grid */}
      {latestLoss && (
        <div className="grid grid-cols-3 gap-2">
          <div className="bg-slate-800/40 border border-slate-800 rounded-xl p-2.5 text-center">
            <span className="text-[10px] text-slate-400 block font-inter">PDE Residual (L_pde)</span>
            <span className="text-xs font-mono font-bold text-cyan-300">{latestLoss.pde_loss.toExponential(3)}</span>
          </div>
          <div className="bg-slate-800/40 border border-slate-800 rounded-xl p-2.5 text-center">
            <span className="text-[10px] text-slate-400 block font-inter">Initial Cond. (L_ic)</span>
            <span className="text-xs font-mono font-bold text-emerald-300">{latestLoss.ic_loss.toExponential(3)}</span>
          </div>
          <div className="bg-slate-800/40 border border-slate-800 rounded-xl p-2.5 text-center">
            <span className="text-[10px] text-slate-400 block font-inter">Boundary Cond. (L_bc)</span>
            <span className="text-xs font-mono font-bold text-indigo-300">{latestLoss.bc_loss.toExponential(3)}</span>
          </div>
          <div className="bg-slate-800/40 border border-slate-800 rounded-xl p-2.5 text-center">
            <span className="text-[10px] text-slate-400 block font-inter">Strain Loss (L_mech)</span>
            <span className="text-xs font-mono font-bold text-amber-300">{latestLoss.mech_loss.toExponential(3)}</span>
          </div>
          <div className="bg-slate-800/40 border border-slate-800 rounded-xl p-2.5 text-center">
            <span className="text-[10px] text-slate-400 block font-inter">Data Loss (L_data)</span>
            <span className="text-xs font-mono font-bold text-rose-300">{latestLoss.data_loss.toExponential(3)}</span>
          </div>
          <div className="bg-slate-800/40 border border-slate-800 rounded-xl p-2.5 text-center bg-cyan-500/10 border-cyan-500/30">
            <span className="text-[10px] text-cyan-400 block font-inter font-semibold">Total Loss</span>
            <span className="text-xs font-mono font-bold text-cyan-300">{latestLoss.total_loss.toExponential(3)}</span>
          </div>
        </div>
      )}

      {/* Validation Scores */}
      <div className="pt-1 space-y-2">
        <div className="flex justify-between items-center text-xs p-2 bg-slate-800/30 rounded-lg">
          <span className="text-slate-400 flex items-center gap-1.5 font-inter">
            <Flame className="w-3.5 h-3.5 text-amber-400" /> Temperature RMSE
          </span>
          <span className="font-mono text-slate-200 font-semibold">{evalMetrics.temperature.rmse.toFixed(2)} °C</span>
        </div>
        <div className="flex justify-between items-center text-xs p-2 bg-slate-800/30 rounded-lg">
          <span className="text-slate-400 flex items-center gap-1.5 font-inter">
            <Database className="w-3.5 h-3.5 text-cyan-400" /> Lateral Def. (u_y) RMSE
          </span>
          <span className="font-mono text-slate-200 font-semibold">{(evalMetrics.lateral_deformation_m.rmse * 1000).toFixed(3)} mm</span>
        </div>
        <div className="flex justify-between items-center text-xs p-2 bg-slate-800/30 rounded-lg">
          <span className="text-slate-400 flex items-center gap-1.5 font-inter">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> 3D Deviation RMSE
          </span>
          <span className="font-mono text-emerald-400 font-semibold">{(evalMetrics['3d_deviation_m'].rmse * 1000).toFixed(3)} mm</span>
        </div>
      </div>
    </div>
  );
};
