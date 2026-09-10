import React, { useState } from 'react';
import { HelpCircle, Info, Flame, Gauge, Layers, Thermometer, Zap, Wind } from 'lucide-react';

interface ParameterDetail {
  name: string;
  symbol: string;
  unit: string;
  icon: React.ReactNode;
  summary: string;
  physicsExplanation: string;
  weldingImpact: string;
  formula: string;
}

export const PARAMETER_GLOSSARY: Record<string, ParameterDetail> = {
  heat_input: {
    name: 'Heat Input Rate',
    symbol: 'Q',
    unit: 'Watts (W)',
    icon: <Flame className="w-4 h-4 text-amber-400" />,
    summary: 'Thermal energy delivered to the metal melt pool per unit time.',
    physicsExplanation: 'Defines the volumetric heat source Q(x,t) in the 1D/2D transient heat equation. Higher wattage expands the thermal heat-affected zone (HAZ).',
    weldingImpact: 'Excessive heat input increases thermal strain and causes severe plate warping. Insufficient heat leads to incomplete joint penetration.',
    formula: 'Q(x,t) = η · V_arc · I_arc · exp(-(x - v·t)² / 2σ²)',
  },
  speed: {
    name: 'Welding Speed',
    symbol: 'v',
    unit: 'mm/s',
    icon: <Gauge className="w-4 h-4 text-cyan-400" />,
    summary: 'Linear traversal speed of the robotic welding torch tip along the seam.',
    physicsExplanation: 'Determines the dwell time of the Gaussian heat source at each spatial point x along the workpiece.',
    weldingImpact: 'Slower speed causes intense localized heat accumulation and severe angular buckling. Faster speed reduces overall thermal expansion but requires arc control.',
    formula: 'v = dx / dt',
  },
  thermal_diffusivity: {
    name: 'Thermal Diffusivity',
    symbol: 'α',
    unit: 'm²/s',
    icon: <Zap className="w-4 h-4 text-indigo-400" />,
    summary: 'Physical rate at which thermal energy conducts through the metal lattice.',
    physicsExplanation: 'Proportional to thermal conductivity k divided by density ρ and specific heat capacity c (α = k / ρc).',
    weldingImpact: 'High diffusivity (e.g. Aluminum) spreads heat rapidly across the plate, while low diffusivity (e.g. Stainless Steel) traps heat near the seam causing localized distortion.',
    formula: 'α = k / (ρ · c)',
  },
  thermal_expansion: {
    name: 'Thermal Expansion Coefficient',
    symbol: 'α_T',
    unit: '1/K (or µm/m·K)',
    icon: <Layers className="w-4 h-4 text-emerald-400" />,
    summary: 'Fractional change in material length per degree Kelvin temperature rise.',
    physicsExplanation: 'Calculates local thermal strain ε_thermal = α_T · (T - T_ambient), which drives structural displacement u_y and u_z.',
    weldingImpact: 'Directly scales the lateral S-curve warping and vertical bowing deformation magnitude.',
    formula: 'ε_thermal = α_T · (T - T_ambient)',
  },
  cooling_coeff: {
    name: 'Cooling Coefficient',
    symbol: 'h_cool',
    unit: '1/s',
    icon: <Wind className="w-4 h-4 text-sky-400" />,
    summary: 'Convective and radiative heat dissipation rate into surrounding air.',
    physicsExplanation: 'Models energy loss term -h_cool · (T - T_ambient) in the PDE thermal dissipation equation.',
    weldingImpact: 'Higher cooling speeds up thermal dissipation, returning workpiece to ambient state faster and limiting cumulative warping delay.',
    formula: 'dT/dt_loss = -h_cool · (T - T_ambient)',
  },
  ambient_temp: {
    name: 'Ambient Temperature',
    symbol: 'T_amb',
    unit: '°C',
    icon: <Thermometer className="w-4 h-4 text-rose-400" />,
    summary: 'Baseline initial temperature of the unheated metal workpiece.',
    physicsExplanation: 'Boundary initial condition T(x, 0) = T_ambient enforced by PINN initial condition loss L_ic.',
    weldingImpact: 'Preheating the plate (higher T_amb) reduces thermal gradients and minimizes peak localized thermal stress.',
    formula: 'T(x, 0) = T_ambient',
  },
};

export const ParameterGlossary: React.FC = () => {
  const [selectedKey, setSelectedKey] = useState<string>('heat_input');
  const activeParam = PARAMETER_GLOSSARY[selectedKey];

  return (
    <div className="bg-slate-900/80 backdrop-blur-md border border-slate-800 rounded-2xl p-5 shadow-xl space-y-4 font-inter">
      <div className="flex items-center justify-between border-b border-slate-800 pb-3">
        <div className="flex items-center gap-2">
          <Info className="w-4 h-4 text-cyan-400" />
          <h2 className="font-outfit font-semibold text-slate-200 text-sm tracking-wide">
            Physics Parameter Glossary & Real-World Impact
          </h2>
        </div>
        <span className="text-[10px] text-slate-400 bg-slate-800 px-2 py-0.5 rounded-full font-mono">
          Click any parameter to view equations & impacts
        </span>
      </div>

      {/* Parameter Selector Tabs */}
      <div className="flex flex-wrap gap-1.5">
        {Object.entries(PARAMETER_GLOSSARY).map(([key, item]) => (
          <button
            key={key}
            onClick={() => setSelectedKey(key)}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-xl border text-xs font-medium transition-all ${
              selectedKey === key
                ? 'bg-cyan-500/20 border-cyan-500/50 text-cyan-300 shadow-md shadow-cyan-500/10'
                : 'bg-slate-800/40 border-slate-800 text-slate-400 hover:border-slate-700 hover:text-slate-200'
            }`}
          >
            {item.icon}
            <span>{item.name}</span>
            <span className="text-[10px] font-mono text-slate-500">({item.symbol})</span>
          </button>
        ))}
      </div>

      {/* Detail Display Card */}
      {activeParam && (
        <div className="bg-slate-950/80 border border-slate-800/80 rounded-xl p-4 space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              {activeParam.icon}
              <span className="font-outfit font-semibold text-slate-200 text-sm">{activeParam.name}</span>
              <span className="font-mono text-xs text-cyan-400 bg-cyan-500/10 border border-cyan-500/30 px-2 py-0.5 rounded">
                Symbol: {activeParam.symbol} [{activeParam.unit}]
              </span>
            </div>
          </div>

          <p className="text-xs text-slate-300 font-inter leading-relaxed">
            {activeParam.summary}
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
            <div className="bg-slate-900/60 border border-slate-800 p-3 rounded-lg space-y-1">
              <span className="text-[11px] font-semibold text-indigo-400 block font-outfit uppercase tracking-wider">
                Thermo-Mechanical Physics Formula
              </span>
              <code className="text-xs font-mono text-cyan-300 block bg-slate-950 p-2 rounded border border-slate-800/80">
                {activeParam.formula}
              </code>
              <p className="text-[11px] text-slate-400 pt-1">{activeParam.physicsExplanation}</p>
            </div>

            <div className="bg-slate-900/60 border border-slate-800 p-3 rounded-lg space-y-1">
              <span className="text-[11px] font-semibold text-amber-400 block font-outfit uppercase tracking-wider">
                Welding Quality & Deformation Impact
              </span>
              <p className="text-[11px] text-slate-300 leading-relaxed">
                {activeParam.weldingImpact}
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
