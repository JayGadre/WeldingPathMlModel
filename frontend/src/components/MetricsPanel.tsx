import React from 'react';
import { Target, TrendingDown, Award } from 'lucide-react';
import { SimulationMetrics } from '../types/simulation';

interface MetricsPanelProps {
  metrics: SimulationMetrics;
}

export const MetricsPanel: React.FC<MetricsPanelProps> = ({ metrics }) => {
  const unadapted = metrics.unadapted_fixed_path;
  const adaptive = metrics.adaptive_corrected_path;
  const improvement = metrics.percentage_improvement;

  return (
    <div className="bg-slate-900/80 backdrop-blur-md border border-slate-800 rounded-2xl p-5 shadow-xl space-y-4">
      <div className="flex items-center justify-between border-b border-slate-800 pb-3">
        <div className="flex items-center gap-2">
          <Target className="w-4 h-4 text-emerald-400" />
          <h2 className="font-outfit font-semibold text-slate-200 text-sm tracking-wide">
            Trajectory Error & Adaptation Metrics
          </h2>
        </div>
        <div className="flex items-center gap-1 bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 px-2.5 py-1 rounded-full text-xs font-bold font-mono">
          <TrendingDown className="w-3.5 h-3.5" />
          <span>-{improvement.toFixed(1)}% ERROR</span>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3">
        {/* Unadapted Error Card */}
        <div className="bg-rose-500/5 border border-rose-500/20 rounded-xl p-3.5 space-y-1.5">
          <div className="flex justify-between items-center">
            <span className="text-xs font-semibold text-rose-400 font-inter">Unadapted Path</span>
            <span className="text-[10px] text-rose-400/70 font-mono">Fixed (Yellow)</span>
          </div>
          <div className="text-xl font-bold font-mono text-slate-100">
            {unadapted.mean_3d_mm.toFixed(3)} <span className="text-xs font-normal text-slate-400">mm</span>
          </div>
          <div className="text-[11px] text-slate-400 font-mono space-y-0.5 pt-1">
            <div>Max: <span className="text-rose-300 font-semibold">{unadapted.max_3d_mm.toFixed(3)} mm</span></div>
            <div>RMS: <span className="text-slate-300">{unadapted.rms_3d_mm.toFixed(3)} mm</span></div>
          </div>
        </div>

        {/* Adaptive Corrected Card */}
        <div className="bg-emerald-500/5 border border-emerald-500/20 rounded-xl p-3.5 space-y-1.5">
          <div className="flex justify-between items-center">
            <span className="text-xs font-semibold text-emerald-400 font-inter">Adaptive Corrected</span>
            <span className="text-[10px] text-emerald-400/70 font-mono">PINN (Green)</span>
          </div>
          <div className="text-xl font-bold font-mono text-emerald-400">
            {adaptive.mean_3d_mm.toFixed(3)} <span className="text-xs font-normal text-slate-400">mm</span>
          </div>
          <div className="text-[11px] text-slate-400 font-mono space-y-0.5 pt-1">
            <div>Max: <span className="text-emerald-300 font-semibold">{adaptive.max_3d_mm.toFixed(3)} mm</span></div>
            <div>RMS: <span className="text-slate-300">{adaptive.rms_3d_mm.toFixed(3)} mm</span></div>
          </div>
        </div>
      </div>

      <div className="flex items-center gap-2 p-3 bg-slate-800/40 border border-slate-800 rounded-xl text-xs text-slate-300 font-inter">
        <Award className="w-4 h-4 text-cyan-400 flex-shrink-0" />
        <span>
          PINN adaptive controller reduces mean 3D trajectory tracking deviation by <strong className="text-cyan-300 font-mono">{(unadapted.mean_3d_mm - adaptive.mean_3d_mm).toFixed(3)} mm</strong>.
        </span>
      </div>
    </div>
  );
};
