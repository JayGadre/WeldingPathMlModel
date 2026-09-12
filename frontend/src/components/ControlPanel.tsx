import React from 'react';
import { Sliders, Play, RotateCcw, Download } from 'lucide-react';
import { SimulationConfig } from '../types/simulation';

interface ControlPanelProps {
  config: SimulationConfig;
  onChange: (newConfig: SimulationConfig) => void;
  onRun: () => void;
  onReset: () => void;
  onExport: () => void;
  isLoading: boolean;
}

export const ControlPanel: React.FC<ControlPanelProps> = ({
  config,
  onChange,
  onRun,
  onReset,
  onExport,
  isLoading,
}) => {
  const handleScenarioChange = (scenario: SimulationConfig['scenario']) => {
    let updated = { ...config, scenario };
    if (scenario === 'NOMINAL') {
      updated.heat_input = 0.0;
    } else if (scenario === 'STRONG_WARPING') {
      updated.heat_input = 3800.0;
      updated.speed = 0.0035;
    } else if (scenario === 'RIGID_DISPLACEMENT') {
      updated.heat_input = 1500.0;
    } else {
      updated.heat_input = 2500.0;
      updated.speed = 0.005;
    }
    onChange(updated);
  };

  return (
    <div className="bg-slate-900/80 backdrop-blur-md border border-slate-800 rounded-2xl p-5 shadow-xl space-y-5 font-inter">
      <div className="flex items-center gap-2 border-b border-slate-800 pb-3">
        <Sliders className="w-4 h-4 text-cyan-400" />
        <h2 className="font-outfit font-semibold text-slate-200 text-sm tracking-wide">
          Simulation Parameters & Scenarios
        </h2>
      </div>

      {/* Scenario Selection Buttons */}
      <div>
        <label className="text-xs font-medium text-slate-400 block mb-2 font-inter">
          Select Deformation Mode
        </label>
        <div className="grid grid-cols-1 gap-2">
          {(['NOMINAL', 'RIGID_DISPLACEMENT', 'THERMAL_WARPING', 'STRONG_WARPING', 'PARAMETER_VARIATION'] as const).map((mode) => (
            <button
              key={mode}
              onClick={() => handleScenarioChange(mode)}
              className={`px-3 py-2 text-xs font-medium rounded-xl border text-left transition-all ${
                config.scenario === mode
                  ? 'bg-cyan-500/20 border-cyan-500/50 text-cyan-300 shadow-lg shadow-cyan-500/10'
                  : 'bg-slate-800/40 border-slate-800 text-slate-400 hover:border-slate-700 hover:text-slate-200'
              }`}
            >
              {mode.replace('_', ' ')}
            </button>
          ))}
        </div>
      </div>

      {/* Parameter Sliders */}
      <div className="space-y-4">
        {/* Heat Input */}
        <div>
          <div className="flex justify-between text-xs mb-1">
            <span className="text-slate-400 font-inter">Heat Input (Q)</span>
            <span className="text-cyan-400 font-mono font-semibold">{config.heat_input.toFixed(0)} W</span>
          </div>
          <input
            type="range"
            min="0"
            max="4500"
            step="100"
            value={config.heat_input}
            onChange={(e) => onChange({ ...config, heat_input: parseFloat(e.target.value) })}
            className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-cyan-400"
          />
        </div>

        {/* Welding Speed */}
        <div>
          <div className="flex justify-between text-xs mb-1">
            <span className="text-slate-400 font-inter">Welding Speed (v)</span>
            <span className="text-cyan-400 font-mono font-semibold">{(config.speed * 1000).toFixed(1)} mm/s</span>
          </div>
          <input
            type="range"
            min="0.002"
            max="0.012"
            step="0.0005"
            value={config.speed}
            onChange={(e) => onChange({ ...config, speed: parseFloat(e.target.value) })}
            className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-cyan-400"
          />
        </div>

        {/* Thermal Diffusivity */}
        <div>
          <div className="flex justify-between text-xs mb-1">
            <span className="text-slate-400 font-inter">Thermal Diffusivity (α)</span>
            <span className="text-cyan-400 font-mono font-semibold">{(config.thermal_diffusivity * 1e6).toFixed(1)} mm²/s</span>
          </div>
          <input
            type="range"
            min="0.000005"
            max="0.000025"
            step="0.000001"
            value={config.thermal_diffusivity}
            onChange={(e) => onChange({ ...config, thermal_diffusivity: parseFloat(e.target.value) })}
            className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-cyan-400"
          />
        </div>

        {/* Thermal Expansion Coefficient */}
        <div>
          <div className="flex justify-between text-xs mb-1">
            <span className="text-slate-400 font-inter">Thermal Expansion (α_T)</span>
            <span className="text-cyan-400 font-mono font-semibold">{(config.thermal_expansion * 1e6).toFixed(1)} µ/K</span>
          </div>
          <input
            type="range"
            min="0.000005"
            max="0.000025"
            step="0.000001"
            value={config.thermal_expansion}
            onChange={(e) => onChange({ ...config, thermal_expansion: parseFloat(e.target.value) })}
            className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-cyan-400"
          />
        </div>

        {/* Workpiece Thickness */}
        <div>
          <div className="flex justify-between text-xs mb-1">
            <span className="text-slate-400 font-inter">Workpiece Thickness (d)</span>
            <span className="text-cyan-400 font-mono font-semibold">{(config.thickness ?? 6.0).toFixed(1)} mm</span>
          </div>
          <input
            type="range"
            min="1.0"
            max="10.0"
            step="0.5"
            value={config.thickness ?? 6.0}
            onChange={(e) => onChange({ ...config, thickness: parseFloat(e.target.value) })}
            className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-cyan-400"
          />
        </div>
      </div>

      {/* Action Buttons */}
      <div className="pt-2 space-y-2">
        <button
          onClick={onRun}
          disabled={isLoading}
          className="w-full py-2.5 px-4 bg-gradient-to-r from-cyan-500 to-indigo-600 hover:from-cyan-400 hover:to-indigo-500 text-white font-outfit font-semibold text-xs rounded-xl shadow-lg shadow-cyan-500/20 flex items-center justify-center gap-2 transition-all disabled:opacity-50"
        >
          <Play className="w-4 h-4" />
          <span>{isLoading ? 'RUNNING SIMULATION...' : 'RUN DIGITAL TWIN SIMULATION'}</span>
        </button>

        <div className="grid grid-cols-2 gap-2">
          <button
            onClick={onReset}
            className="py-2 px-3 bg-slate-800/80 hover:bg-slate-800 text-slate-300 border border-slate-700 text-xs font-medium rounded-xl flex items-center justify-center gap-1.5 transition-all"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>RESET</span>
          </button>
          <button
            onClick={onExport}
            className="py-2 px-3 bg-slate-800/80 hover:bg-slate-800 text-cyan-300 border border-cyan-500/30 text-xs font-medium rounded-xl flex items-center justify-center gap-1.5 transition-all"
          >
            <Download className="w-3.5 h-3.5" />
            <span>EXPORT CSV</span>
          </button>
        </div>
      </div>
    </div>
  );
};
