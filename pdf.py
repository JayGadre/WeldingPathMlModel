from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

OUTPUT_PATH = r"C:\Users\Jay Gadre\.gemini\antigravity\brain\d025cebc-2b36-4a6e-abcf-875f0d742ec6\Welding_Path_Optimization_Draft.docx"

doc = Document()

# ── Page margins ──────────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin   = Cm(3.0)
    section.right_margin  = Cm(2.5)

# ── Helper: set font on a run ─────────────────────────────────────────────────
def fmt(run, bold=False, italic=False, size=11, color=None, font_name="Calibri"):
    run.bold   = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.name = font_name
    if color:
        run.font.color.rgb = RGBColor(*color)

# ── Helper: add horizontal rule ───────────────────────────────────────────────
def add_hr(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '1A3C6E')
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p

# ── Helper: add a table with header row ──────────────────────────────────────
def add_table(doc, headers, rows):
    table = doc.add_table(rows=1+len(rows), cols=len(headers))
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        for run in hdr_cells[i].paragraphs[0].runs:
            run.bold = True
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(255, 255, 255)
        tc = hdr_cells[i]._tc
        tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), '1A3C6E')
        tcPr.append(shd)
    for r_idx, row_data in enumerate(rows):
        row_cells = table.rows[r_idx+1].cells
        fill = 'EBF0FA' if r_idx % 2 == 0 else 'FFFFFF'
        for c_idx, cell_text in enumerate(row_data):
            row_cells[c_idx].text = cell_text
            for run in row_cells[c_idx].paragraphs[0].runs:
                run.font.size = Pt(10)
            tc = row_cells[c_idx]._tc
            tcPr = tc.get_or_add_tcPr()
            shd = OxmlElement('w:shd')
            shd.set(qn('w:val'), 'clear')
            shd.set(qn('w:color'), 'auto')
            shd.set(qn('w:fill'), fill)
            tcPr.append(shd)
    doc.add_paragraph()

# ══════════════════════════════════════════════════════════════════════════════
#  TITLE PAGE
# ══════════════════════════════════════════════════════════════════════════════
doc.add_paragraph()
doc.add_paragraph()

title_p = doc.add_paragraph()
title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title_p.add_run("INTELLIGENT WELDING PATH OPTIMIZATION")
fmt(run, bold=True, size=22, color=(26, 60, 110), font_name="Calibri")

sub_p = doc.add_paragraph()
sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub_p.add_run("Using Machine Learning & Computer Vision")
fmt(run, bold=False, italic=True, size=14, color=(70, 100, 160), font_name="Calibri")

doc.add_paragraph()
add_hr(doc)
doc.add_paragraph()

meta_p = doc.add_paragraph()
meta_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = meta_p.add_run("Prototype Project — Technical Draft")
fmt(run, bold=True, size=12, color=(80, 80, 80))

date_p = doc.add_paragraph()
date_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = date_p.add_run("September 2026")
fmt(run, size=11, color=(120, 120, 120))

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  PROBLEM STATEMENT
# ══════════════════════════════════════════════════════════════════════════════
h = doc.add_heading("Problem Statement", level=1)
for run in h.runs:
    run.font.color.rgb = RGBColor(26, 60, 110)
    run.font.name = "Calibri"
    run.font.size = Pt(16)

problem_text = (
    "Robotic welding systems, while precise, suffer from a critical limitation: "
    "heat-induced metal deformation. As a weld is deposited, localized thermal "
    "gradients cause the workpiece to warp, shift, and distort in unpredictable ways. "
    "A robot following a pre-programmed rigid path has no awareness of this deformation "
    "— resulting in misaligned welds, structural weaknesses, increased rework costs, "
    "and part rejection.\n\n"
    "Current solutions rely on expensive real-time sensor setups or manual re-teaching "
    "of robot paths. There is a clear need for a proactive, data-driven system that can "
    "predict deformations before they occur and adapt the robot's welding path accordingly "
    "— combined with post-process vision-based quality inspection.\n\n"
    "This project proposes a five-phase prototype that builds such a system from the "
    "ground up: simulating the physics, learning from it using a Physics-Informed Neural "
    "Network (PINN), predicting outcomes, adapting robot paths, and finally closing the "
    "loop with visual defect detection."
)
p = doc.add_paragraph(problem_text)
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
for run in p.runs:
    run.font.size = Pt(11)
    run.font.name = "Calibri"

add_hr(doc)

# ══════════════════════════════════════════════════════════════════════════════
#  PHASE HELPER
# ══════════════════════════════════════════════════════════════════════════════
def phase_heading(doc, number, title):
    h = doc.add_heading("", level=1)
    run1 = h.add_run(f"Phase {number}  |  ")
    run1.font.color.rgb = RGBColor(200, 100, 0)
    run1.font.size = Pt(15)
    run1.font.name = "Calibri"
    run2 = h.add_run(title)
    run2.font.color.rgb = RGBColor(26, 60, 110)
    run2.font.size = Pt(15)
    run2.font.name = "Calibri"

def sub_heading(doc, text):
    h = doc.add_heading(text, level=2)
    for run in h.runs:
        run.font.color.rgb = RGBColor(50, 80, 140)
        run.font.size = Pt(12)
        run.font.name = "Calibri"

def sub_sub_heading(doc, text):
    h = doc.add_heading(text, level=3)
    for run in h.runs:
        run.font.color.rgb = RGBColor(80, 110, 170)
        run.font.size = Pt(11)
        run.font.name = "Calibri"

def body(doc, text, justify=True):
    p = doc.add_paragraph(text)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if justify else WD_ALIGN_PARAGRAPH.LEFT
    for run in p.runs:
        run.font.size = Pt(11)
        run.font.name = "Calibri"
    return p

def bullet(doc, text, level=0):
    p = doc.add_paragraph(style='List Bullet')
    run = p.add_run(text)
    run.font.size = Pt(11)
    run.font.name = "Calibri"
    p.paragraph_format.left_indent = Inches(0.25 * (level + 1))
    return p

def label_value(doc, label, value):
    p = doc.add_paragraph()
    r1 = p.add_run(f"{label}: ")
    r1.bold = True
    r1.font.size = Pt(11)
    r1.font.name = "Calibri"
    r2 = p.add_run(value)
    r2.font.size = Pt(11)
    r2.font.name = "Calibri"

def outcome_box(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(f"✦  Desired Outcome:  {text}")
    run.bold = True
    run.italic = True
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(26, 60, 110)
    run.font.name = "Calibri"

# ══════════════════════════════════════════════════════════════════════════════
#  PHASE 1
# ══════════════════════════════════════════════════════════════════════════════
phase_heading(doc, 1, "Heat Warping Simulation")

sub_heading(doc, "Overview")
body(doc,
    "Using Finite Element Analysis (FEA) — via tools such as CalculiX, ANSYS, or "
    "the open-source FEniCS framework — a digital twin of the metal workpiece is "
    "constructed. Thermal loads mimicking the welding arc are applied along predefined "
    "paths, and the resulting stress, strain, and displacement fields are computed "
    "over time across the full workpiece geometry."
)

sub_heading(doc, "Key Parameters Varied")
for item in [
    "Material type (mild steel, stainless steel, aluminium alloys)",
    "Weld speed, current, and voltage",
    "Joint geometry and fixturing conditions",
    "Ambient temperature and post-weld cooling rate",
]:
    bullet(doc, item)

sub_heading(doc, "What It Achieves")
body(doc,
    "Generates a large, labelled synthetic dataset of input welding parameters mapped "
    "to output deformation fields — without requiring physical trials or expensive "
    "experimental setups."
)

outcome_box(doc,
    "A library of thousands of simulated weld scenarios with corresponding 3D "
    "deformation fields, forming the training foundation for Phase 2."
)

add_hr(doc)

# ══════════════════════════════════════════════════════════════════════════════
#  PHASE 2
# ══════════════════════════════════════════════════════════════════════════════
phase_heading(doc, 2, "Data Collection & Model Training (PINN)")

sub_heading(doc, "Overview")
body(doc,
    "The simulation outputs from Phase 1 are used to train a Physics-Informed Neural "
    "Network (PINN) — a neural network whose training loss is governed not just by "
    "data error, but also by the underlying physical equations that describe heat "
    "transfer and structural mechanics. This ensures that the model's predictions "
    "are not only accurate to the training data, but also physically consistent and "
    "capable of generalizing beyond the training distribution."
)

sub_sub_heading(doc, "Network Architecture")
body(doc,
    "The PINN accepts spatiotemporal coordinates and welding conditions as inputs, "
    "and outputs the temperature and displacement fields across the workpiece:"
)
for item in [
    "Input:   [x, y, z, t,  weld_speed,  heat_input,  material_properties]",
    "Network: Multi-Layer Perceptron (MLP) or DeepONet for operator learning",
    "Output:  [Temperature T(x,y,z,t),  Displacement u(x,y,z,t)]",
]:
    bullet(doc, item)

sub_sub_heading(doc, "Physics-Embedded Loss Function")
body(doc, "The total training loss combines three complementary terms:")

bullet(doc, "Data Loss (L_data): Minimises error between predicted outputs and FEA-simulated ground truth.")
bullet(doc, "PDE Residual Loss (L_pde): Enforces the governing PDEs at collocation points sampled across the domain:")
bullet(doc, "Heat Equation:  ρCp(∂T/∂t) = ∇·(k∇T) + Q_weld", level=1)
bullet(doc, "Mechanical Equilibrium:  ∇·σ + f = 0,   σ = C:ε(u)", level=1)
bullet(doc, "Boundary & Initial Condition Loss (L_bc): Enforces known boundary states (clamped fixtures, ambient temperature, zero displacement at constraints).")

body(doc, "Total Loss:   L = λ₁·L_data + λ₂·L_pde + λ₃·L_bc")
body(doc,
    "The weights λ₁, λ₂, λ₃ are tuned during training to balance data fidelity "
    "against physics compliance. Training uses PyTorch with automatic differentiation "
    "(autograd) to compute PDE residuals analytically."
)

sub_sub_heading(doc, "Advantage of PINN over Pure Data-Driven ML")
add_table(doc,
    ["Property", "Pure Data-Driven ML", "PINN"],
    [
        ["Data requirement",      "Large dataset needed",    "Works with sparse data"],
        ["Physical consistency",  "Not guaranteed",          "Enforced via PDE loss"],
        ["Extrapolation quality", "Poor",                    "Better (physics-constrained)"],
        ["Interpretability",      "Low",                     "Higher (physics grounded)"],
        ["Training complexity",   "Lower",                   "Higher, but justified"],
    ]
)

sub_heading(doc, "What It Achieves")
body(doc,
    "A physics-consistent, generalizable model that not only fits training data but "
    "respects the laws of thermomechanics — enabling reliable deformation prediction "
    "even for weld scenarios not encountered during training."
)

outcome_box(doc,
    "Trained PINN with deformation RMSE < 0.5 mm on held-out FEA cases, near-zero "
    "PDE residual loss, and inference time < 100 ms per query."
)

add_hr(doc)

# ══════════════════════════════════════════════════════════════════════════════
#  PHASE 3
# ══════════════════════════════════════════════════════════════════════════════
phase_heading(doc, 3, "Predicting Deformations")

sub_heading(doc, "Overview")
body(doc,
    "The trained PINN from Phase 2 is deployed as an inference engine. Before any "
    "physical weld is executed, the system accepts the planned weld path (from CAD/CAM) "
    "and material configuration as inputs. In milliseconds, the PINN predicts the "
    "expected deformation field across the entire workpiece as the weld progresses — "
    "effectively simulating the future state of the part before a single arc is struck."
)

sub_heading(doc, "What It Achieves")
body(doc,
    "Transforms deformation from an unpredictable side effect into a quantified, "
    "actionable variable — enabling the system to act proactively rather than reactively."
)

outcome_box(doc,
    "For a given weld plan, a deformation prediction map is produced showing which "
    "regions will shift, by how much, and in which direction — available in under 100 ms."
)

add_hr(doc)

# ══════════════════════════════════════════════════════════════════════════════
#  PHASE 4
# ══════════════════════════════════════════════════════════════════════════════
phase_heading(doc, 4, "Robot Path Optimization")

sub_heading(doc, "Overview")
body(doc,
    "Using the deformation predictions from Phase 3, a path correction algorithm "
    "computes an adjusted welding trajectory that pre-compensates for the expected "
    "distortions before the robot begins welding."
)

sub_heading(doc, "Optimization Approach")
for item in [
    "Inverse Compensation: If a region is predicted to shift by Δx, the robot path is offset by −Δx at that point.",
    "Iterative Refinement: The corrected path is re-fed into the PINN to verify reduced deformation; repeated until convergence.",
    "Optimization Objective: Minimise total weld deviation from target geometry, subject to robot kinematic constraints (joint limits, speed, reachability).",
    "Solver Options: Gradient descent, genetic algorithm, or Reinforcement Learning (RL) with the PINN acting as the environment model.",
]:
    bullet(doc, item)

sub_heading(doc, "What It Achieves")
body(doc,
    "The robot no longer follows a blind, rigid path. It executes a deformation-aware, "
    "pre-corrected trajectory that accounts for how the metal will move during welding — "
    "significantly reducing geometric error in the finished weld."
)

outcome_box(doc,
    "Corrected robot waypoints (compatible with ROS 2 MoveIt!, FANUC Karel, or KUKA KRL) "
    "that produce welds closer to the target geometry than an uncorrected path."
)

add_hr(doc)

# ══════════════════════════════════════════════════════════════════════════════
#  PHASE 5
# ══════════════════════════════════════════════════════════════════════════════
phase_heading(doc, 5, "Computer Vision for Defect Detection")

sub_heading(doc, "Overview")
body(doc,
    "After each weld is completed, a camera system (RGB, structured light, or thermal) "
    "captures the weld bead and the surrounding area. A trained computer vision model "
    "analyses the imagery to detect and classify surface defects in real time."
)

sub_heading(doc, "Detectable Defect Types")
for item in [
    "Porosity and pinholes",
    "Undercut or underfill",
    "Surface cracks and spatter",
    "Incomplete fusion / missed joint",
    "Geometric deviation from the target weld profile",
]:
    bullet(doc, item)

sub_heading(doc, "Feedback Loop")
body(doc, "Detected defect data is fed back into the system to:")
for item in [
    "Flag the part for rework or rejection and generate a structured quality report.",
    "Update the training dataset for continuous model improvement (active learning).",
    "Refine path corrections for future similar weld jobs.",
]:
    bullet(doc, item)

sub_heading(doc, "What It Achieves")
body(doc,
    "Provides automated, objective quality assurance at the end of each weld cycle, "
    "replacing or augmenting manual visual inspection and closing the feedback loop "
    "for ongoing system improvement."
)

outcome_box(doc,
    "Vision pipeline detecting and classifying common weld defects with >85% accuracy, "
    "producing per-weld quality reports and optionally triggering localized re-weld commands."
)

add_hr(doc)

# ══════════════════════════════════════════════════════════════════════════════
#  END-TO-END FLOW
# ══════════════════════════════════════════════════════════════════════════════
h = doc.add_heading("End-to-End System Flow", level=1)
for run in h.runs:
    run.font.color.rgb = RGBColor(26, 60, 110)
    run.font.size = Pt(16)

flow_steps = [
    ("1", "CAD/CAM Weld Plan Input", "The planned weld path and material configuration are provided as system input."),
    ("2", "FEA Simulation (Phase 1)", "Simulates heat-induced deformation across thousands of weld scenarios to build the training dataset."),
    ("3", "PINN Training (Phase 2)", "Physics-Informed Neural Network is trained on FEA data with embedded governing PDEs."),
    ("4", "Deformation Prediction (Phase 3)", "PINN predicts the deformation field for the planned weld in under 100 ms."),
    ("5", "Path Optimization (Phase 4)", "A corrected, deformation-compensated robot path is computed and validated."),
    ("6", "Robot Executes Corrected Weld", "The robot follows the optimized path, minimising geometric error."),
    ("7", "CV Defect Detection (Phase 5)", "Post-weld camera inspection classifies defects and generates a quality report."),
    ("8", "Feedback Loop", "Defect data and real-world results are fed back to improve the PINN and path optimizer."),
]
for num, title, desc in flow_steps:
    p = doc.add_paragraph()
    r1 = p.add_run(f"Step {num} — {title}:  ")
    r1.bold = True
    r1.font.size = Pt(11)
    r1.font.color.rgb = RGBColor(200, 100, 0)
    r1.font.name = "Calibri"
    r2 = p.add_run(desc)
    r2.font.size = Pt(11)
    r2.font.name = "Calibri"

add_hr(doc)

# ══════════════════════════════════════════════════════════════════════════════
#  TECHNOLOGY STACK
# ══════════════════════════════════════════════════════════════════════════════
h = doc.add_heading("Prototype Technology Stack", level=1)
for run in h.runs:
    run.font.color.rgb = RGBColor(26, 60, 110)
    run.font.size = Pt(16)

add_table(doc,
    ["Phase", "Component", "Tools / Libraries"],
    [
        ["Phase 1", "FEA Simulation",       "CalculiX, ANSYS, FEniCS"],
        ["Phase 2", "PINN Training",         "PyTorch (autograd), DeepXDE, NVIDIA Modulus"],
        ["Phase 3", "Inference Engine",      "FastAPI, ONNX Runtime"],
        ["Phase 4", "Path Optimization",     "SciPy optimize, ROS 2 MoveIt!"],
        ["Phase 5", "Computer Vision",       "YOLOv8, OpenCV, PyTorch"],
        ["All",     "Robot Interface",       "ROS 2, FANUC Karel, KUKA KRL"],
    ]
)

# ══════════════════════════════════════════════════════════════════════════════
#  FOOTER NOTE
# ══════════════════════════════════════════════════════════════════════════════
doc.add_paragraph()
note_p = doc.add_paragraph()
note_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = note_p.add_run(
    "This document is a prototype project draft. Each phase is designed to be "
    "independently demonstrable, allowing incremental validation and stakeholder review."
)
run.italic = True
run.font.size = Pt(10)
run.font.color.rgb = RGBColor(130, 130, 130)
run.font.name = "Calibri"

# ── Save ──────────────────────────────────────────────────────────────────────
doc.save(OUTPUT_PATH)
print(f"Document saved to: {OUTPUT_PATH}")