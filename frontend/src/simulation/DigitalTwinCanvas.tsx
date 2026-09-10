import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { TelemetryPoint } from '../types/simulation';
import { Maximize2, RotateCcw, Eye, Play, Pause, Flame, Zap } from 'lucide-react';

interface DigitalTwinCanvasProps {
  telemetry: TelemetryPoint[];
  scenario: string;
  currentStep?: number;
  onStepChange?: (step: number) => void;
}

export const DigitalTwinCanvas: React.FC<DigitalTwinCanvasProps> = ({
  telemetry,
  scenario,
  currentStep = 0,
  onStepChange,
}) => {
  const mountRef = useRef<HTMLDivElement>(null);
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  const [activeCameraAngle, setActiveCameraAngle] = useState<'perspective' | 'top' | 'front'>('perspective');

  const sceneRef = useRef<THREE.Scene | null>(null);
  const cameraRef = useRef<THREE.PerspectiveCamera | null>(null);
  const rendererRef = useRef<THREE.WebGLRenderer | null>(null);

  // Robot Arm Joints Ref
  const robotGroupRef = useRef<THREE.Group | null>(null);
  const torchTipRef = useRef<THREE.Mesh | null>(null);
  const arcLightRef = useRef<THREE.PointLight | null>(null);
  const sparkParticlesRef = useRef<THREE.Points | null>(null);

  // Heatmap Canvas Texture Ref
  const heatCanvasRef = useRef<HTMLCanvasElement | null>(null);
  const heatTextureRef = useRef<THREE.CanvasTexture | null>(null);

  const totalSteps = telemetry.length > 0 ? telemetry.length - 1 : 0;
  const safeStep = Math.min(Math.max(0, currentStep), totalSteps);
  const currentPt = telemetry.length > 0 ? telemetry[safeStep] : null;

  // Setup 3D Scene
  useEffect(() => {
    if (!mountRef.current) return;
    const container = mountRef.current;
    const width = container.clientWidth;
    const height = container.clientHeight;

    // Scene setup
    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#030712');
    scene.fog = new THREE.FogExp2('#030712', 0.8);
    sceneRef.current = scene;

    // Camera setup
    const camera = new THREE.PerspectiveCamera(42, width / height, 0.05, 50);
    camera.position.set(0.25, 0.42, 0.48);
    camera.lookAt(0.25, 0.0, 0.015);
    cameraRef.current = camera;

    // WebGL Renderer
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.25;
    rendererRef.current = renderer;

    container.innerHTML = '';
    container.appendChild(renderer.domElement);

    // Ambient & Directional Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.5);
    scene.add(ambientLight);

    const dirLight = new THREE.DirectionalLight(0x38bdf8, 1.8);
    dirLight.position.set(1.2, 2.5, 1.8);
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.width = 1024;
    dirLight.shadow.mapSize.height = 1024;
    scene.add(dirLight);

    const rimLight = new THREE.PointLight(0x818cf8, 1.2, 5);
    rimLight.position.set(-0.5, 0.8, -0.5);
    scene.add(rimLight);

    // Grid Floor
    const gridHelper = new THREE.GridHelper(1.6, 32, 0x0284c7, 0x1e293b);
    gridHelper.position.set(0.25, -0.06, 0.0);
    scene.add(gridHelper);

    // Build Heatmap Texture Canvas
    const heatCanvas = document.createElement('canvas');
    heatCanvas.width = 512;
    heatCanvas.height = 64;
    const ctx = heatCanvas.getContext('2d');
    if (ctx) {
      ctx.fillStyle = '#1e293b';
      ctx.fillRect(0, 0, 512, 64);
    }
    heatCanvasRef.current = heatCanvas;
    const heatTexture = new THREE.CanvasTexture(heatCanvas);
    heatTextureRef.current = heatTexture;

    // 1. Metal Workpiece Butt-Joint Plates
    const workpieceGroup = new THREE.Group();
    const plateGeo = new THREE.BoxGeometry(0.5, 0.12, 0.012);

    const plateMatLeft = new THREE.MeshStandardMaterial({
      color: 0x475569,
      roughness: 0.35,
      metalness: 0.85
    });

    const plateMatRight = new THREE.MeshStandardMaterial({
      color: 0x334155,
      roughness: 0.35,
      metalness: 0.85
    });

    const leftPlate = new THREE.Mesh(plateGeo, plateMatLeft);
    leftPlate.position.set(0.25, -0.062, 0.006);
    leftPlate.receiveShadow = true;
    workpieceGroup.add(leftPlate);

    const rightPlate = new THREE.Mesh(plateGeo, plateMatRight);
    rightPlate.position.set(0.25, 0.062, 0.006);
    rightPlate.receiveShadow = true;
    workpieceGroup.add(rightPlate);

    // Seam Center Strip Mesh (Thermo-map heat glow)
    const seamGeo = new THREE.PlaneGeometry(0.5, 0.016);
    const seamMat = new THREE.MeshBasicMaterial({
      map: heatTexture,
      side: THREE.DoubleSide,
      transparent: true
    });
    const seamMesh = new THREE.Mesh(seamGeo, seamMat);
    seamMesh.position.set(0.25, 0.0, 0.013);
    workpieceGroup.add(seamMesh);

    scene.add(workpieceGroup);

    // 2. Articulated 6-DOF Industrial Robot Arm Model
    const robotGroup = new THREE.Group();

    // Base Pedestal
    const baseMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, metalness: 0.9, roughness: 0.2 });
    const bodyMat = new THREE.MeshStandardMaterial({ color: 0x0284c7, metalness: 0.8, roughness: 0.3 });
    const jointMat = new THREE.MeshStandardMaterial({ color: 0x38bdf8, metalness: 0.9, roughness: 0.1 });
    const torchHeadMat = new THREE.MeshStandardMaterial({ color: 0xf59e0b, metalness: 0.95, roughness: 0.1 });

    const basePedestal = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.055, 0.04, 24), baseMat);
    basePedestal.position.set(0.0, -0.16, 0.02);
    basePedestal.castShadow = true;
    robotGroup.add(basePedestal);

    // LED Glow Ring on Robot Base
    const ringGeo = new THREE.TorusGeometry(0.047, 0.003, 16, 32);
    const ringMat = new THREE.MeshBasicMaterial({ color: 0x38bdf8 });
    const ledRing = new THREE.Mesh(ringGeo, ringMat);
    ledRing.rotation.x = Math.PI / 2;
    ledRing.position.set(0.0, -0.16, 0.04);
    robotGroup.add(ledRing);

    // Arm Link 1 (Shoulder)
    const link1 = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 0.18, 20), bodyMat);
    link1.position.set(0.08, -0.11, 0.09);
    link1.rotation.z = -Math.PI / 4;
    link1.castShadow = true;
    robotGroup.add(link1);

    // Joint 1 Sphere
    const joint1 = new THREE.Mesh(new THREE.SphereGeometry(0.022, 16, 16), jointMat);
    joint1.position.set(0.14, -0.05, 0.15);
    robotGroup.add(joint1);

    // Arm Link 2 (Elbow)
    const link2 = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.018, 0.16, 20), bodyMat);
    link2.position.set(0.20, -0.02, 0.11);
    link2.rotation.z = Math.PI / 6;
    link2.castShadow = true;
    robotGroup.add(link2);

    // Torch Flange Nozzle Head
    const torchHead = new THREE.Mesh(new THREE.ConeGeometry(0.012, 0.045, 20), torchHeadMat);
    torchHead.rotation.x = Math.PI;
    torchHead.position.set(0.25, 0.0, 0.038);
    torchHead.castShadow = true;
    torchTipRef.current = torchHead;
    robotGroup.add(torchHead);

    // 3. Welding Plasma Arc Light & Spark Particle System
    const arcLight = new THREE.PointLight(0x38bdf8, 2.5, 0.4);
    arcLight.position.set(0.25, 0.0, 0.015);
    arcLightRef.current = arcLight;
    scene.add(arcLight);

    // Spark Particles
    const sparkCount = 60;
    const sparkGeo = new THREE.BufferGeometry();
    const sparkPositions = new Float32Array(sparkCount * 3);
    for (let i = 0; i < sparkCount * 3; i += 3) {
      sparkPositions[i] = (Math.random() - 0.5) * 0.03;
      sparkPositions[i + 1] = (Math.random() - 0.5) * 0.03;
      sparkPositions[i + 2] = (Math.random() - 0.5) * 0.03;
    }
    sparkGeo.setAttribute('position', new THREE.BufferAttribute(sparkPositions, 3));
    const sparkMat = new THREE.PointsMaterial({
      color: 0xfacc15,
      size: 0.005,
      transparent: true,
      opacity: 0.9,
      blending: THREE.AdditiveBlending
    });
    const sparkParticles = new THREE.Points(sparkGeo, sparkMat);
    sparkParticles.position.set(0.25, 0.0, 0.015);
    sparkParticlesRef.current = sparkParticles;
    scene.add(sparkParticles);

    robotGroupRef.current = robotGroup;
    scene.add(robotGroup);

    // Mouse Controls Setup
    let isMouseDown = false;
    let prevX = 0;
    let prevY = 0;

    const onMouseDown = (e: MouseEvent) => {
      isMouseDown = true;
      prevX = e.clientX;
      prevY = e.clientY;
    };

    const onMouseMove = (e: MouseEvent) => {
      if (!isMouseDown) return;
      const dx = e.clientX - prevX;
      const dy = e.clientY - prevY;

      scene.rotation.y += dx * 0.004;
      scene.rotation.x += dy * 0.004;

      prevX = e.clientX;
      prevY = e.clientY;
    };

    const onMouseUp = () => {
      isMouseDown = false;
    };

    container.addEventListener('mousedown', onMouseDown);
    window.addEventListener('mousemove', onMouseMove);
    window.addEventListener('mouseup', onMouseUp);

    // Animation Loop
    let animId: number;
    const animate = () => {
      animId = requestAnimationFrame(animate);

      // Flickering arc light effect
      if (arcLightRef.current) {
        arcLightRef.current.intensity = 2.0 + Math.random() * 1.5;
      }

      // Animate spark particles
      if (sparkParticlesRef.current) {
        const positions = sparkParticlesRef.current.geometry.attributes.position.array as Float32Array;
        for (let i = 0; i < sparkCount * 3; i += 3) {
          positions[i + 2] += (Math.random() - 0.5) * 0.002;
          if (positions[i + 2] > 0.04) positions[i + 2] = 0.0;
        }
        sparkParticlesRef.current.geometry.attributes.position.needsUpdate = true;
      }

      renderer.render(scene, camera);
    };
    animate();

    return () => {
      cancelAnimationFrame(animId);
      container.removeEventListener('mousedown', onMouseDown);
      window.removeEventListener('mousemove', onMouseMove);
      window.removeEventListener('mouseup', onMouseUp);
      if (container.contains(renderer.domElement)) {
        container.removeChild(renderer.domElement);
      }
    };
  }, []);

  // Update Trajectory Lines & Heatmap when telemetry changes
  useEffect(() => {
    if (!sceneRef.current || !telemetry || telemetry.length === 0) return;
    const scene = sceneRef.current;

    // Remove existing trajectory lines
    const existingLines = scene.children.filter((c) => c.name && c.name.startsWith('traj_line_'));
    existingLines.forEach((l) => scene.remove(l));

    const createLineMesh = (points: [number, number, number][], colorHex: number, name: string, isDashed: boolean = false) => {
      const vecPts = points.map((p) => new THREE.Vector3(p[0], p[1], p[2]));
      const geo = new THREE.BufferGeometry().setFromPoints(vecPts);
      
      let mat: THREE.Material;
      if (isDashed) {
        mat = new THREE.LineDashedMaterial({ color: colorHex, dashSize: 0.006, gapSize: 0.003 });
      } else {
        mat = new THREE.LineBasicMaterial({ color: colorHex, linewidth: 3 });
      }
      
      const line = new THREE.Line(geo, mat);
      if (isDashed) (line as THREE.Line).computeLineDistances();
      line.name = name;
      return line;
    };

    const plannedPts = telemetry.map((pt) => pt.planned);
    const actualPts = telemetry.map((pt) => pt.actual);
    const pinnPts = telemetry.map((pt) => pt.pinn_predicted);
    const adaptivePts = telemetry.map((pt) => pt.adaptive_corrected);

    // YELLOW = Planned Path
    scene.add(createLineMesh(plannedPts, 0xfacc15, 'traj_line_planned'));

    // RED = Actual Deformed Seam
    scene.add(createLineMesh(actualPts, 0xef4444, 'traj_line_actual'));

    // BLUE = PINN Predicted Seam
    scene.add(createLineMesh(pinnPts, 0x38bdf8, 'traj_line_pinn', true));

    // GREEN = Adaptive Corrected Path
    scene.add(createLineMesh(adaptivePts, 0x10b981, 'traj_line_adaptive'));

    // Deviation Segment Vectors (Connecting Planned to Actual)
    for (let i = 0; i < telemetry.length; i += 6) {
      const p1 = new THREE.Vector3(...plannedPts[i]);
      const p2 = new THREE.Vector3(...actualPts[i]);
      const devGeo = new THREE.BufferGeometry().setFromPoints([p1, p2]);
      const devMat = new THREE.LineDashedMaterial({ color: 0xf43f5e, dashSize: 0.004, gapSize: 0.003 });
      const devLine = new THREE.Line(devGeo, devMat);
      devLine.computeLineDistances();
      devLine.name = `traj_line_dev_${i}`;
      scene.add(devLine);
    }
  }, [telemetry]);

  // Update Torch Position & Thermo Heatmap on Current Step Change
  useEffect(() => {
    if (!currentPt) return;

    // Target torch position (Adaptive Corrected or Planned)
    const targetPos = currentPt.adaptive_corrected;

    if (torchTipRef.current) {
      torchTipRef.current.position.set(targetPos[0], targetPos[1], targetPos[2] + 0.015);
    }

    if (arcLightRef.current) {
      arcLightRef.current.position.set(targetPos[0], targetPos[1], targetPos[2]);
    }

    if (sparkParticlesRef.current) {
      sparkParticlesRef.current.position.set(targetPos[0], targetPos[1], targetPos[2]);
    }

    // Update Heatmap Texture Canvas
    if (heatCanvasRef.current && heatTextureRef.current) {
      const canvas = heatCanvasRef.current;
      const ctx = canvas.getContext('2d');
      if (ctx) {
        ctx.fillStyle = '#1e293b';
        ctx.fillRect(0, 0, 512, 64);

        const torchNormX = currentPt.x_m / 0.5;
        const px = torchNormX * 512;

        // Melt Pool Hotspot Glow
        const grad = ctx.createRadialGradient(px, 32, 2, px, 32, 60);
        grad.addColorStop(0, '#ffffff');
        grad.addColorStop(0.2, '#facc15');
        grad.addColorStop(0.5, '#f97316');
        grad.addColorStop(0.8, '#ef4444');
        grad.addColorStop(1, 'transparent');

        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(px, 32, 60, 0, Math.PI * 2);
        ctx.fill();

        heatTextureRef.current.needsUpdate = true;
      }
    }
  }, [currentPt]);

  // Camera Angle Switcher
  const setCameraAngle = (angle: 'perspective' | 'top' | 'front') => {
    setActiveCameraAngle(angle);
    if (!cameraRef.current || !sceneRef.current) return;
    const cam = cameraRef.current;

    if (angle === 'top') {
      cam.position.set(0.25, 0.65, 0.0);
      cam.lookAt(0.25, 0.0, 0.0);
    } else if (angle === 'front') {
      cam.position.set(0.25, 0.0, 0.55);
      cam.lookAt(0.25, 0.0, 0.0);
    } else {
      cam.position.set(0.25, 0.42, 0.48);
      cam.lookAt(0.25, 0.0, 0.015);
    }
  };

  return (
    <div className="relative w-full h-full min-h-[460px] bg-slate-950 rounded-2xl border border-slate-800 overflow-hidden shadow-2xl font-inter">
      <div ref={mountRef} className="w-full h-full cursor-grab active:cursor-grabbing" />

      {/* Camera View Controls Overlay */}
      <div className="absolute top-4 right-4 flex items-center gap-1.5 bg-slate-900/90 backdrop-blur-md border border-slate-800 p-1.5 rounded-xl text-xs z-10 shadow-lg">
        <button
          onClick={() => setCameraAngle('perspective')}
          className={`px-2.5 py-1 rounded-lg font-medium transition-all ${
            activeCameraAngle === 'perspective' ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/40' : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          3D Perspective
        </button>
        <button
          onClick={() => setCameraAngle('top')}
          className={`px-2.5 py-1 rounded-lg font-medium transition-all ${
            activeCameraAngle === 'top' ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/40' : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          Top View
        </button>
        <button
          onClick={() => setCameraAngle('front')}
          className={`px-2.5 py-1 rounded-lg font-medium transition-all ${
            activeCameraAngle === 'front' ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/40' : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          Front Elevation
        </button>
      </div>

      {/* Live Simulation Plasma Status HUD */}
      {currentPt && (
        <div className="absolute top-4 left-4 bg-slate-900/90 backdrop-blur-md border border-slate-800 p-3 rounded-xl space-y-1 text-xs shadow-xl z-10">
          <div className="flex items-center gap-2 font-outfit font-semibold text-slate-200">
            <Zap className="w-3.5 h-3.5 text-cyan-400 animate-pulse" />
            <span>Robotic Welding Torch Plasma ARC</span>
          </div>
          <div className="font-mono text-slate-300 space-y-0.5 text-[11px] pt-0.5">
            <div>Torch Position X: <span className="text-cyan-300 font-bold">{currentPt.x_m.toFixed(3)} m</span></div>
            <div>Melt Pool Temp: <span className="text-amber-400 font-bold">{currentPt.temperature_ground_truth_c.toFixed(1)} °C</span></div>
            <div>Path Tracking Deviation: <span className="text-rose-400 font-bold">{currentPt.deviation_3d_mm.toFixed(3)} mm</span></div>
          </div>
        </div>
      )}

      {/* Trajectory Color Legend */}
      <div className="absolute bottom-4 left-4 bg-slate-900/90 backdrop-blur-md border border-slate-800 rounded-xl p-3 space-y-1.5 text-xs shadow-xl z-10">
        <div className="font-outfit font-semibold text-slate-300 text-[11px] uppercase tracking-wider mb-1">
          Trajectory Color Standards
        </div>
        <div className="flex items-center gap-2">
          <span className="w-3 h-3 rounded-full bg-yellow-400 border border-yellow-300 shadow-sm shadow-yellow-400/50" />
          <span className="text-slate-300 font-medium">Planned Trajectory (Nominal)</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="w-3 h-3 rounded-full bg-red-500 border border-red-400 shadow-sm shadow-red-500/50" />
          <span className="text-slate-300 font-medium">Actual Deformed Seam (Ground Truth)</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="w-3 h-3 rounded-full bg-sky-400 border border-sky-300 shadow-sm shadow-sky-400/50" />
          <span className="text-slate-300 font-medium">PINN Predicted Seam (Neural Net)</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="w-3 h-3 rounded-full bg-emerald-500 border border-emerald-400 shadow-sm shadow-emerald-500/50" />
          <span className="text-slate-300 font-medium">Adaptive Corrected Trajectory (PINN Torch Offset)</span>
        </div>
      </div>
    </div>
  );
};
