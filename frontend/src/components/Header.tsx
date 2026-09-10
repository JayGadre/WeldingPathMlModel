import React from 'react';
import { Activity, Cpu, CheckCircle2, ShieldAlert } from 'lucide-react';

interface HeaderProps {
  isRunning: boolean;
  pinnLoaded: boolean;
  scenario: string;
}

export const Header: React.FC<HeaderProps> = ({ isRunning, pinnLoaded, scenario }) => {
  return (
    <header className="bg-slate-900/90 backdrop-blur-md border-b border-slate-800 text-white px-6 py-4 flex flex-col md:flex-row md:items-center justify-between gap-4 sticky top-0 z-50">
      <div className="flex items-center gap-3">
        <div className="p-2.5 bg-cyan-500/10 border border-cyan-500/30 rounded-xl text-cyan-400">
          <Activity className="w-6 h-6 animate-pulse" />
        </div>
        <div>
          <h1 className="text-xl font-bold font-outfit tracking-wide bg-gradient-to-r from-cyan-400 via-sky-300 to-indigo-400 bg-clip-text text-transparent">
            AI Adaptive Robotic Welding
          </h1>
          <p className="text-xs text-slate-400 font-inter">
            Physics-Informed Neural Network (PINN) Digital Twin & Trajectory Compensation
          </p>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-3">
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-slate-800/80 border border-slate-700/60 text-xs">
          <span className="text-slate-400 font-medium">Scenario:</span>
          <span className="font-semibold text-cyan-300 font-mono">{scenario}</span>
        </div>

        <div className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg border text-xs font-medium ${
          isRunning ? 'bg-amber-500/10 border-amber-500/30 text-amber-400' : 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400'
        }`}>
          <Cpu className="w-3.5 h-3.5" />
          <span>{isRunning ? 'SIMULATION RUNNING' : 'SYSTEM IDLE'}</span>
        </div>

        <div className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg border text-xs font-medium ${
          pinnLoaded ? 'bg-cyan-500/10 border-cyan-500/30 text-cyan-300' : 'bg-rose-500/10 border-rose-500/30 text-rose-400'
        }`}>
          {pinnLoaded ? <CheckCircle2 className="w-3.5 h-3.5 text-cyan-400" /> : <ShieldAlert className="w-3.5 h-3.5" />}
          <span>{pinnLoaded ? 'PINN MODEL LOADED' : 'PINN UNLOADED'}</span>
        </div>

        <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-500/10 border border-indigo-500/30 text-indigo-300 text-xs font-medium">
          <Activity className="w-3.5 h-3.5 text-indigo-400" />
          <span>CONTROLLER ACTIVE</span>
        </div>
      </div>
    </header>
  );
};
