import React, { useState, useEffect } from 'react';
import { Play, Pause, RotateCcw, SkipBack, SkipForward, Clock, Activity, Flame, ShieldCheck } from 'lucide-react';
import { TelemetryPoint } from '../types/simulation';

interface TimelinePlaybackProps {
  telemetry: TelemetryPoint[];
  currentStep: number;
  onStepChange: (step: number) => void;
}

export const TimelinePlayback: React.FC<TimelinePlaybackProps> = ({
  telemetry,
  currentStep,
  onStepChange,
}) => {
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  const totalSteps = telemetry.length > 0 ? telemetry.length - 1 : 0;

  useEffect(() => {
    let interval: any = null;
    if (isPlaying) {
      interval = setInterval(() => {
        if (currentStep >= totalSteps) {
          setIsPlaying(false);
          onStepChange(0);
        } else {
          onStepChange(currentStep + 1);
        }
      }, 80);  // 80ms step speed
    } else {
      clearInterval(interval);
    }
    return () => clearInterval(interval);
  }, [isPlaying, currentStep, totalSteps, onStepChange]);

  if (!telemetry || telemetry.length === 0) return null;

  const currentPt = telemetry[Math.min(currentStep, totalSteps)];

  const planned = currentPt.planned;
  const actual = currentPt.actual;
  const pinn = currentPt.pinn_predicted;
  const corrected = currentPt.adaptive_corrected;

  const uy_gt_mm = (actual[1] - planned[1]) * 1000.0;
  const uz_gt_mm = (actual[2] - planned[2]) * 1000.0;

  const uy_pinn_mm = (pinn[1] - planned[1]) * 1000.0;
  const uz_pinn_mm = (pinn[2] - planned[2]) * 1000.0;

  const corr_y_mm = (corrected[1] - planned[1]) * 1000.0;
  const corr_z_mm = (corrected[2] - planned[2]) * 1000.0;

  return (
    <div className="bg-slate-900/80 backdrop-blur-md border border-slate-800 rounded-2xl p-5 shadow-xl space-y-4 font-inter">
      <div className="flex items-center justify-between border-b border-slate-800 pb-3">
        <div className="flex items-center gap-2">
          <Clock className="w-4 h-4 text-cyan-400" />
          <h2 className="font-outfit font-semibold text-slate-200 text-sm tracking-wide">
            Second-by-Second Animated Simulation Playback
          </h2>
        </div>
        <div className="flex items-center gap-2 font-mono text-xs">
          <span className="text-slate-400">Timestamp:</span>
          <span className="text-cyan-300 font-bold bg-slate-800 px-2 py-0.5 rounded border border-slate-700">
            t = {currentPt.t_s.toFixed(1)} s
          </span>
          <span className="text-slate-400">Pos X:</span>
          <span className="text-indigo-300 font-bold bg-slate-800 px-2 py-0.5 rounded border border-slate-700">
            {currentPt.x_m.toFixed(3)} m
          </span>
        </div>
      </div>

      {/* Playback Controls Row */}
      <div className="flex items-center gap-3">
        <button
          onClick={() => setIsPlaying(!isPlaying)}
          className="p-2.5 bg-cyan-500 hover:bg-cyan-400 text-slate-950 rounded-xl font-bold transition-all shadow-lg shadow-cyan-500/20"
        >
          {isPlaying ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
        </button>

        <button
          onClick={() => { setIsPlaying(false); onStepChange(0); }}
          className="p-2.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-xl border border-slate-700 transition-all"
        >
          <RotateCcw className="w-4 h-4" />
        </button>

        <button
          onClick={() => onStepChange(Math.max(0, currentStep - 1))}
          className="p-2 bg-slate-800/80 hover:bg-slate-800 text-slate-300 rounded-lg border border-slate-700"
        >
          <SkipBack className="w-3.5 h-3.5" />
        </button>

        <button
          onClick={() => onStepChange(Math.min(totalSteps, currentStep + 1))}
          className="p-2 bg-slate-800/80 hover:bg-slate-800 text-slate-300 rounded-lg border border-slate-700"
        >
          <SkipForward className="w-3.5 h-3.5" />
        </button>

        {/* Timeline Slider */}
        <input
          type="range"
          min="0"
          max={totalSteps}
          value={currentStep}
          onChange={(e) => { setIsPlaying(false); onStepChange(parseInt(e.target.value)); }}
          className="flex-1 h-2 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-cyan-400"
        />
      </div>

      {/* Second-by-Second Telemetry Breakdown Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 pt-1">
        {/* Card 1: Thermal State */}
        <div className="bg-slate-950/60 border border-slate-800 p-3 rounded-xl space-y-1">
          <div className="flex items-center gap-1.5 text-xs text-amber-400 font-semibold font-outfit">
            <Flame className="w-3.5 h-3.5" />
            <span>Melt Pool Temp</span>
          </div>
          <div className="text-base font-bold font-mono text-slate-100">
            {currentPt.temperature_ground_truth_c.toFixed(1)} <span className="text-xs font-normal text-slate-400">°C</span>
          </div>
          <div className="text-[11px] text-slate-400 font-mono">
            PINN: <span className="text-purple-300">{currentPt.temperature_pinn_c.toFixed(1)} °C</span>
          </div>
        </div>

        {/* Card 2: Ground Truth Warping */}
        <div className="bg-slate-950/60 border border-slate-800 p-3 rounded-xl space-y-1">
          <div className="flex items-center gap-1.5 text-xs text-rose-400 font-semibold font-outfit">
            <Activity className="w-3.5 h-3.5" />
            <span>Ground Truth Seam</span>
          </div>
          <div className="text-xs font-mono text-slate-200">
            u_y: <span className="text-rose-300 font-bold">{uy_gt_mm.toFixed(3)} mm</span>
          </div>
          <div className="text-xs font-mono text-slate-200">
            u_z: <span className="text-rose-300 font-bold">{uz_gt_mm.toFixed(3)} mm</span>
          </div>
        </div>

        {/* Card 3: PINN Prediction */}
        <div className="bg-slate-950/60 border border-slate-800 p-3 rounded-xl space-y-1">
          <div className="flex items-center gap-1.5 text-xs text-sky-400 font-semibold font-outfit">
            <Clock className="w-3.5 h-3.5" />
            <span>PINN Prediction</span>
          </div>
          <div className="text-xs font-mono text-slate-200">
            u_y: <span className="text-sky-300 font-bold">{uy_pinn_mm.toFixed(3)} mm</span>
          </div>
          <div className="text-xs font-mono text-slate-200">
            u_z: <span className="text-sky-300 font-bold">{uz_pinn_mm.toFixed(3)} mm</span>
          </div>
        </div>

        {/* Card 4: Torch Adaptive Correction */}
        <div className="bg-slate-950/60 border border-slate-800 p-3 rounded-xl space-y-1">
          <div className="flex items-center gap-1.5 text-xs text-emerald-400 font-semibold font-outfit">
            <ShieldCheck className="w-3.5 h-3.5" />
            <span>Adaptive Torch Offset</span>
          </div>
          <div className="text-xs font-mono text-slate-200">
            ΔY: <span className="text-emerald-400 font-bold">{corr_y_mm.toFixed(3)} mm</span>
          </div>
          <div className="text-xs font-mono text-slate-200">
            ΔZ: <span className="text-emerald-400 font-bold">{corr_z_mm.toFixed(3)} mm</span>
          </div>
        </div>
      </div>
    </div>
  );
};
