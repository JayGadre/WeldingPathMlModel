import React, { useState, useEffect } from 'react';
import { Header } from './components/Header';
import { ControlPanel } from './components/ControlPanel';
import { MetricsPanel } from './components/MetricsPanel';
import { PINNPanel } from './components/PINNPanel';
import { PlotsPanel } from './components/PlotsPanel';
import { ParameterGlossary } from './components/ParameterGlossary';
import { TrainingStudio } from './components/TrainingStudio';
import { TimelinePlayback } from './components/TimelinePlayback';
import { DigitalTwinCanvas } from './simulation/DigitalTwinCanvas';
import { fetchHealth, runSimulation, fetchLatestResults, fetchPINNMetrics } from './services/apiService';
import { SimulationConfig, SimulationResponse, PINNEvalResponse, PINNLossStep } from './types/simulation';
import { Sliders, Cpu, Activity, Info, Database } from 'lucide-react';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'digital_twin' | 'training_studio' | 'glossary'>('digital_twin');

  const [config, setConfig] = useState<SimulationConfig>({
    scenario: 'THERMAL_WARPING',
    heat_input: 2500.0,
    speed: 0.005,
    thermal_diffusivity: 1.2e-5,
    thermal_expansion: 1.2e-5,
    seam_length: 0.5,
    num_points: 100,
  });

  const [simData, setSimData] = useState<SimulationResponse | null>(null);
  const [pinnMetrics, setPinnMetrics] = useState<PINNEvalResponse | null>(null);
  const [currentStep, setCurrentStep] = useState<number>(0);

  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [isTraining, setIsTraining] = useState<boolean>(false);
  const [pinnLoaded, setPinnLoaded] = useState<boolean>(true);

  // Load initial simulation state & PINN metrics on startup
  useEffect(() => {
    const loadInitialData = async () => {
      try {
        const health = await fetchHealth();
        setPinnLoaded(health.pinn_loaded);

        const latest = await fetchLatestResults();
        setSimData(latest);
        if (latest && latest.telemetry) {
          setCurrentStep(0);
        }

        const metrics = await fetchPINNMetrics();
        setPinnMetrics(metrics);
      } catch (err) {
        console.warn('Backend API connection warning (running fallback mode):', err);
      }
    };
    loadInitialData();
  }, []);

  const handleRunSimulation = async () => {
    setIsLoading(true);
    try {
      const data = await runSimulation(config);
      setSimData(data);
      setCurrentStep(0);

      const metrics = await fetchPINNMetrics();
      setPinnMetrics(metrics);
    } catch (err) {
      console.error('Simulation execution error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleStartTraining = async (weights: {
    w_pde: number;
    w_ic: number;
    w_bc: number;
    w_data: number;
    w_mech: number;
    epochs: number;
  }) => {
    setIsTraining(true);
    try {
      const res = await fetch('/api/pinn/train', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(weights),
      });

      if (!res.ok) {
        throw new Error('Training request failed');
      }

      const metrics = await fetchPINNMetrics();
      setPinnMetrics(metrics);
      setPinnLoaded(true);

      // Re-run simulation with newly trained PINN weights
      handleRunSimulation();
    } catch (err) {
      console.error('PINN training error:', err);
    } finally {
      setIsTraining(false);
    }
  };

  const handleReset = () => {
    const defaultConfig: SimulationConfig = {
      scenario: 'THERMAL_WARPING',
      heat_input: 2500.0,
      speed: 0.005,
      thermal_diffusivity: 1.2e-5,
      thermal_expansion: 1.2e-5,
      seam_length: 0.5,
      num_points: 100,
    };
    setConfig(defaultConfig);
  };

  const handleExportCSV = () => {
    if (!simData || !simData.telemetry) return;
    const headers = [
      'step', 'x_m', 't_s',
      'planned_x', 'planned_y', 'planned_z',
      'actual_x', 'actual_y', 'actual_z',
      'pinn_x', 'pinn_y', 'pinn_z',
      'corrected_x', 'corrected_y', 'corrected_z',
      'deviation_3d_mm', 'temp_gt_c', 'temp_pinn_c'
    ].join(',');

    const rows = simData.telemetry.map((pt) => [
      pt.step, pt.x_m, pt.t_s,
      pt.planned[0], pt.planned[1], pt.planned[2],
      pt.actual[0], pt.actual[1], pt.actual[2],
      pt.pinn_predicted[0], pt.pinn_predicted[1], pt.pinn_predicted[2],
      pt.adaptive_corrected[0], pt.adaptive_corrected[1], pt.adaptive_corrected[2],
      pt.deviation_3d_mm, pt.temperature_ground_truth_c, pt.temperature_pinn_c
    ].join(','));

    const csvContent = 'data:text/csv;charset=utf-8,' + [headers, ...rows].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `digital_twin_telemetry_${config.scenario}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-950 text-slate-100 font-inter">
      <Header isRunning={isLoading} pinnLoaded={pinnLoaded} scenario={config.scenario} />

      {/* Navigation Tabs Bar */}
      <div className="bg-slate-900/60 border-b border-slate-800 px-6 py-2 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <button
            onClick={() => setActiveTab('digital_twin')}
            className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold font-outfit transition-all ${
              activeTab === 'digital_twin'
                ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/40 shadow-lg shadow-cyan-500/10'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
            }`}
          >
            <Activity className="w-4 h-4" />
            <span>3D DIGITAL TWIN & SIMULATION</span>
          </button>

          <button
            onClick={() => setActiveTab('training_studio')}
            className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold font-outfit transition-all ${
              activeTab === 'training_studio'
                ? 'bg-indigo-500/20 text-indigo-300 border border-indigo-500/40 shadow-lg shadow-indigo-500/10'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
            }`}
          >
            <Cpu className="w-4 h-4" />
            <span>PINN TRAINING STUDIO</span>
          </button>

          <button
            onClick={() => setActiveTab('glossary')}
            className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold font-outfit transition-all ${
              activeTab === 'glossary'
                ? 'bg-amber-500/20 text-amber-300 border border-amber-500/40 shadow-lg shadow-amber-500/10'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
            }`}
          >
            <Info className="w-4 h-4" />
            <span>PHYSICS PARAMETER GLOSSARY</span>
          </button>
        </div>

        <button
          onClick={handleExportCSV}
          className="flex items-center gap-1.5 px-3 py-1.5 bg-slate-800/80 hover:bg-slate-800 text-cyan-300 border border-cyan-500/30 text-xs font-medium rounded-xl transition-all"
        >
          <Database className="w-3.5 h-3.5" />
          <span>EXPORT TELEMETRY CSV</span>
        </button>
      </div>

      <main className="flex-1 p-4 md:p-6 space-y-6 max-w-[1600px] w-full mx-auto">
        {activeTab === 'digital_twin' && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Main 3D Viewport & Playback Timeline */}
            <div className="lg:col-span-8 flex flex-col gap-4">
              <DigitalTwinCanvas
                telemetry={simData ? simData.telemetry : []}
                scenario={config.scenario}
              />

              {simData && (
                <TimelinePlayback
                  telemetry={simData.telemetry}
                  currentStep={currentStep}
                  onStepChange={setCurrentStep}
                />
              )}

              {simData && <PlotsPanel telemetry={simData.telemetry} />}
            </div>

            {/* Sidebar Controls & Metrics */}
            <div className="lg:col-span-4 flex flex-col gap-5">
              <ControlPanel
                config={config}
                onChange={setConfig}
                onRun={handleRunSimulation}
                onReset={handleReset}
                onExport={handleExportCSV}
                isLoading={isLoading}
              />

              {simData && <MetricsPanel metrics={simData.metrics} />}

              <PINNPanel pinnData={pinnMetrics} />
            </div>
          </div>
        )}

        {activeTab === 'training_studio' && (
          <div className="space-y-6">
            <TrainingStudio
              onStartTraining={handleStartTraining}
              trainingHistory={pinnMetrics ? pinnMetrics.training_history : []}
              isTraining={isTraining}
            />

            <PINNPanel pinnData={pinnMetrics} />
          </div>
        )}

        {activeTab === 'glossary' && (
          <div className="space-y-6">
            <ParameterGlossary />
          </div>
        )}
      </main>
    </div>
  );
};
export default App;
