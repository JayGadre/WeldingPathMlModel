#!/usr/bin/env python3
"""
PREMIUM PDF GENERATOR - AI-Based Adaptive Robotic Welding Project
================================================================
Generates a visually stunning, beautifully designed PDF documentation
with premium visual design, custom SVG illustrations, dark gradient sections,
typography, and interactive-style card layouts.
"""

import os
import subprocess
import fitz  # PyMuPDF

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR = os.path.join(BASE_DIR, "docs")
HTML_PATH = os.path.join(DOCS_DIR, "premium_guide.html")
PDF_PATH = os.path.join(BASE_DIR, "AI_Robotic_Welding_Concepts_Guide.pdf")
EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
os.makedirs(DOCS_DIR, exist_ok=True)

HTML_CONTENT = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>AI Robotic Welding: Complete Concepts Guide</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Fira+Code:wght@400;500;600&family=Outfit:wght@300;400;600;700;800&display=swap" rel="stylesheet">
<script>
MathJax = {
  tex: { inlineMath: [['$','$']], displayMath: [['$$','$$']] },
  options: { skipHtmlTags: ['script','noscript','style','textarea','pre'] }
};
</script>
<script async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
<style>
/* ==================== RESET & BASE ==================== */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --blue-900: #0c1445;
  --blue-800: #1e3a8a;
  --blue-600: #2563eb;
  --blue-400: #60a5fa;
  --blue-200: #bfdbfe;
  --cyan-400: #22d3ee;
  --cyan-300: #67e8f9;
  --violet-600: #7c3aed;
  --violet-400: #a78bfa;
  --emerald-500: #10b981;
  --emerald-400: #34d399;
  --orange-400: #fb923c;
  --rose-400: #fb7185;
  --rose-500: #f43f5e;
  --yellow-400: #facc15;
  --slate-50: #f8fafc;
  --slate-100: #f1f5f9;
  --slate-200: #e2e8f0;
  --slate-600: #475569;
  --slate-700: #334155;
  --slate-800: #1e293b;
  --slate-900: #0f172a;
  --white: #ffffff;
}

@page {
  size: A4 portrait;
  margin: 0;
}

body {
  font-family: 'Inter', sans-serif;
  background: #ffffff;
  color: var(--slate-800);
  line-height: 1.65;
  font-size: 10pt;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}

/* ==================== COVER PAGE ==================== */
.cover-page {
  width: 210mm;
  min-height: 297mm;
  background: linear-gradient(135deg, #060c24 0%, #0c1f4a 40%, #0a1628 70%, #0d1117 100%);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
  page-break-after: always;
  padding: 30mm 20mm;
}

.cover-page::before {
  content: '';
  position: absolute;
  top: -40%;
  right: -20%;
  width: 120mm;
  height: 120mm;
  background: radial-gradient(ellipse, rgba(37,99,235,0.25) 0%, transparent 70%);
  border-radius: 50%;
}
.cover-page::after {
  content: '';
  position: absolute;
  bottom: -30%;
  left: -15%;
  width: 100mm;
  height: 100mm;
  background: radial-gradient(ellipse, rgba(124,58,237,0.20) 0%, transparent 70%);
  border-radius: 50%;
}

.cover-badge {
  background: rgba(37,99,235,0.2);
  border: 1px solid rgba(96,165,250,0.4);
  color: var(--blue-200);
  font-family: 'Fira Code', monospace;
  font-size: 8pt;
  letter-spacing: 2px;
  text-transform: uppercase;
  padding: 5px 16px;
  border-radius: 20px;
  margin-bottom: 16mm;
}

.cover-icon-row {
  display: flex;
  gap: 14mm;
  margin-bottom: 10mm;
  align-items: center;
}

.cover-title {
  font-family: 'Outfit', sans-serif;
  font-size: 32pt;
  font-weight: 800;
  color: var(--white);
  text-align: center;
  line-height: 1.2;
  letter-spacing: -1px;
  margin-bottom: 6mm;
  position: relative;
  z-index: 1;
}

.cover-title span {
  background: linear-gradient(90deg, #60a5fa, #22d3ee, #a78bfa);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.cover-subtitle {
  font-family: 'Inter', sans-serif;
  font-size: 11pt;
  color: rgba(203,213,225,0.85);
  text-align: center;
  margin-bottom: 14mm;
  max-width: 130mm;
  line-height: 1.6;
  position: relative;
  z-index: 1;
}

.cover-divider {
  width: 60mm;
  height: 2px;
  background: linear-gradient(90deg, transparent, #60a5fa, #22d3ee, transparent);
  margin: 6mm 0;
}

.cover-topics {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 3mm 8mm;
  margin: 8mm 0;
  position: relative;
  z-index: 1;
  max-width: 140mm;
}

.cover-topic-item {
  display: flex;
  align-items: center;
  gap: 3mm;
  color: rgba(203,213,225,0.9);
  font-size: 8.5pt;
}

.cover-topic-dot {
  width: 5px;
  height: 5px;
  background: var(--cyan-400);
  border-radius: 50%;
  flex-shrink: 0;
}

.cover-footer {
  position: absolute;
  bottom: 14mm;
  left: 0;
  right: 0;
  text-align: center;
  color: rgba(148,163,184,0.6);
  font-size: 7.5pt;
  font-family: 'Fira Code', monospace;
  z-index: 1;
}

/* ==================== CONTENT PAGES ==================== */
.page {
  width: 210mm;
  min-height: 297mm;
  padding: 14mm 18mm 16mm 18mm;
  page-break-after: always;
  position: relative;
  background: #ffffff;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8mm;
  padding-bottom: 3mm;
  border-bottom: 1.5px solid #e2e8f0;
}

.page-header-title {
  font-family: 'Outfit', sans-serif;
  font-size: 8pt;
  font-weight: 600;
  color: #2563eb;
  letter-spacing: 1px;
  text-transform: uppercase;
}

.page-number {
  font-family: 'Fira Code', monospace;
  font-size: 7.5pt;
  color: #94a3b8;
  background: #f8fafc;
  padding: 1px 6px;
  border-radius: 4px;
  border: 1px solid #e2e8f0;
}

/* ==================== PART BANNER ==================== */
.part-banner {
  width: 210mm;
  min-height: 297mm;
  page-break-after: always;
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.part-banner.part1 {
  background: linear-gradient(145deg, #0a1628 0%, #0f2d5c 50%, #0a1628 100%);
}
.part-banner.part2 {
  background: linear-gradient(145deg, #16032b 0%, #3b1060 50%, #16032b 100%);
}

.part-banner-label {
  font-family: 'Fira Code', monospace;
  font-size: 8.5pt;
  color: #60a5fa;
  letter-spacing: 3px;
  text-transform: uppercase;
  margin-bottom: 5mm;
}

.part-banner-title {
  font-family: 'Outfit', sans-serif;
  font-size: 26pt;
  font-weight: 800;
  color: white;
  text-align: center;
  max-width: 130mm;
  line-height: 1.25;
  margin-bottom: 8mm;
}

.part-banner.part2 .part-banner-title span {
  background: linear-gradient(90deg, #a78bfa, #f0abfc);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.part-banner.part1 .part-banner-title span {
  background: linear-gradient(90deg, #60a5fa, #22d3ee);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.part-banner-desc {
  font-size: 10pt;
  color: rgba(203,213,225,0.8);
  text-align: center;
  max-width: 120mm;
  line-height: 1.6;
  margin-bottom: 10mm;
}

.chapter-list {
  display: flex;
  flex-direction: column;
  gap: 3mm;
  width: 130mm;
}

.chapter-list-item {
  display: flex;
  align-items: center;
  gap: 3mm;
  padding: 3mm 5mm;
  border-radius: 6px;
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(255,255,255,0.08);
}

.chapter-num {
  font-family: 'Fira Code', monospace;
  font-size: 8.5pt;
  color: #60a5fa;
  font-weight: 700;
  min-width: 14px;
}

.part-banner.part2 .chapter-num { color: #a78bfa; }

.chapter-name {
  font-size: 9pt;
  color: rgba(226,232,240,0.9);
  font-weight: 500;
}

/* ==================== CHAPTER HEADING ==================== */
.chapter-heading {
  display: flex;
  align-items: flex-start;
  gap: 5mm;
  margin-bottom: 6mm;
  padding: 5mm 6mm;
  background: linear-gradient(135deg, #eff6ff 0%, #f0f9ff 100%);
  border-radius: 10px;
  border-left: 4px solid #2563eb;
}

.chapter-number-badge {
  background: linear-gradient(135deg, #2563eb, #1d4ed8);
  color: white;
  font-family: 'Outfit', sans-serif;
  font-size: 13pt;
  font-weight: 800;
  width: 12mm;
  height: 12mm;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.chapter-heading.advanced .chapter-number-badge {
  background: linear-gradient(135deg, #7c3aed, #6d28d9);
}

.chapter-title-group h2 {
  font-family: 'Outfit', sans-serif;
  font-size: 16pt;
  font-weight: 700;
  color: #1e3a8a;
  line-height: 1.2;
}

.chapter-heading.advanced .chapter-title-group h2 { color: #4c1d95; }

.chapter-subtitle {
  font-size: 8.5pt;
  color: #64748b;
  margin-top: 1mm;
  font-style: italic;
}

/* ==================== SECTION HEADING ==================== */
.section-heading {
  font-family: 'Outfit', sans-serif;
  font-size: 12.5pt;
  font-weight: 700;
  color: #1e293b;
  margin-top: 6mm;
  margin-bottom: 3mm;
  display: flex;
  align-items: center;
  gap: 2mm;
}

.section-heading::before {
  content: '';
  display: inline-block;
  width: 3px;
  height: 16px;
  background: linear-gradient(to bottom, #2563eb, #22d3ee);
  border-radius: 2px;
  flex-shrink: 0;
}

.section-heading.violet::before { background: linear-gradient(to bottom, #7c3aed, #f0abfc); }
.section-heading.emerald::before { background: linear-gradient(to bottom, #10b981, #6ee7b7); }
.section-heading.orange::before { background: linear-gradient(to bottom, #f97316, #facc15); }

/* ==================== BODY TEXT ==================== */
p { margin-bottom: 3mm; color: #334155; font-size: 9.5pt; }

/* ==================== CONCEPT CARDS ==================== */
.card-row {
  display: grid;
  gap: 3mm;
  margin: 4mm 0;
}
.card-row-2 { grid-template-columns: 1fr 1fr; }
.card-row-3 { grid-template-columns: 1fr 1fr 1fr; }

.concept-card {
  border-radius: 10px;
  padding: 4mm 5mm;
  border: 1px solid;
  position: relative;
  overflow: hidden;
}

.concept-card.blue {
  background: linear-gradient(135deg, #eff6ff, #dbeafe);
  border-color: #93c5fd;
}
.concept-card.violet {
  background: linear-gradient(135deg, #f5f3ff, #ede9fe);
  border-color: #c4b5fd;
}
.concept-card.emerald {
  background: linear-gradient(135deg, #f0fdf4, #dcfce7);
  border-color: #86efac;
}
.concept-card.amber {
  background: linear-gradient(135deg, #fffbeb, #fef3c7);
  border-color: #fcd34d;
}
.concept-card.rose {
  background: linear-gradient(135deg, #fff1f2, #ffe4e6);
  border-color: #fda4af;
}
.concept-card.cyan {
  background: linear-gradient(135deg, #ecfeff, #cffafe);
  border-color: #67e8f9;
}
.concept-card.dark {
  background: linear-gradient(135deg, #0f172a, #1e293b);
  border-color: #334155;
  color: #e2e8f0;
}

.card-icon {
  font-size: 18pt;
  margin-bottom: 2mm;
  display: block;
}
.card-title {
  font-family: 'Outfit', sans-serif;
  font-size: 10pt;
  font-weight: 700;
  margin-bottom: 1.5mm;
  color: #1e293b;
}
.concept-card.dark .card-title { color: #f1f5f9; }
.card-text {
  font-size: 8.5pt;
  color: #475569;
  line-height: 1.55;
}
.concept-card.dark .card-text { color: #94a3b8; }

/* ==================== FORMULA BOX ==================== */
.formula-box {
  background: #0f172a;
  border: 1px solid #334155;
  border-radius: 10px;
  padding: 5mm 6mm;
  margin: 4mm 0;
  position: relative;
}

.formula-box::before {
  content: attr(data-label);
  position: absolute;
  top: -1px;
  left: 5mm;
  background: linear-gradient(90deg, #2563eb, #7c3aed);
  color: white;
  font-family: 'Fira Code', monospace;
  font-size: 7.5pt;
  padding: 1px 8px;
  border-radius: 0 0 6px 6px;
  letter-spacing: 0.5px;
}

.formula-box .mjx-container, .formula-box .MathJax { color: #f8fafc !important; }
.formula-label {
  font-family: 'Fira Code', monospace;
  font-size: 7.5pt;
  color: #60a5fa;
  margin-bottom: 2mm;
  display: block;
  letter-spacing: 0.5px;
  text-transform: uppercase;
}

/* ==================== VARIABLE TABLE ==================== */
.var-table {
  width: 100%;
  border-collapse: collapse;
  margin: 4mm 0;
  font-size: 8.5pt;
  border-radius: 8px;
  overflow: hidden;
}
.var-table thead tr {
  background: linear-gradient(90deg, #1e3a8a, #1d4ed8);
  color: white;
}
.var-table thead tr.violet { background: linear-gradient(90deg, #4c1d95, #6d28d9); }
.var-table thead tr.emerald { background: linear-gradient(90deg, #064e3b, #047857); }
.var-table th, .var-table td {
  padding: 3mm 4mm;
  text-align: left;
}
.var-table tbody tr:nth-child(odd) { background: #f8fafc; }
.var-table tbody tr:nth-child(even) { background: #f1f5f9; }
.var-table tbody tr:hover { background: #dbeafe; }
.var-table td:first-child {
  font-family: 'Fira Code', monospace;
  color: #2563eb;
  font-weight: 600;
}

/* ==================== CALLOUT BOXES ==================== */
.callout {
  border-radius: 10px;
  padding: 4mm 5mm;
  margin: 4mm 0;
  display: flex;
  gap: 3mm;
  align-items: flex-start;
}
.callout.info { background: #eff6ff; border: 1px solid #93c5fd; }
.callout.warning { background: #fffbeb; border: 1px solid #fcd34d; }
.callout.danger { background: #fff1f2; border: 1px solid #fda4af; }
.callout.success { background: #f0fdf4; border: 1px solid #86efac; }
.callout.insight { background: #f5f3ff; border: 1px solid #c4b5fd; }
.callout-emoji { font-size: 14pt; flex-shrink: 0; margin-top: 0.5mm; }
.callout-content { flex: 1; }
.callout-title {
  font-weight: 700;
  font-size: 9pt;
  margin-bottom: 1mm;
  color: #1e293b;
}
.callout.info .callout-title { color: #1e3a8a; }
.callout.warning .callout-title { color: #92400e; }
.callout.danger .callout-title { color: #9f1239; }
.callout.success .callout-title { color: #065f46; }
.callout.insight .callout-title { color: #4c1d95; }
.callout-text { font-size: 8.5pt; color: #475569; line-height: 1.55; }

/* ==================== CODE BLOCK ==================== */
.code-block {
  background: #0f172a;
  border: 1px solid #1e293b;
  border-radius: 8px;
  padding: 4mm 5mm;
  margin: 3mm 0;
  font-family: 'Fira Code', monospace;
  font-size: 7.5pt;
  color: #94a3b8;
  line-height: 1.6;
  overflow: hidden;
  white-space: pre-wrap;
}
.code-block .kw { color: #c792ea; }
.code-block .str { color: #c3e88d; }
.code-block .num { color: #f78c6c; }
.code-block .cm { color: #546e7a; font-style: italic; }
.code-block .fn { color: #82aaff; }
.code-block .var { color: #eeffff; }

/* ==================== PIPELINE / FLOW ==================== */
.pipeline {
  display: flex;
  align-items: center;
  gap: 2mm;
  margin: 4mm 0;
  flex-wrap: wrap;
}

.pipeline-step {
  background: linear-gradient(135deg, #1e3a8a, #1d4ed8);
  color: white;
  border-radius: 8px;
  padding: 3mm 4mm;
  font-size: 8pt;
  font-weight: 600;
  font-family: 'Outfit', sans-serif;
  text-align: center;
  min-width: 28mm;
}
.pipeline-step.violet { background: linear-gradient(135deg, #4c1d95, #6d28d9); }
.pipeline-step.emerald { background: linear-gradient(135deg, #065f46, #047857); }
.pipeline-step.rose { background: linear-gradient(135deg, #881337, #be123c); }
.pipeline-step.amber { background: linear-gradient(135deg, #78350f, #b45309); }

.pipeline-arrow {
  color: #94a3b8;
  font-size: 14pt;
  font-weight: 300;
}

/* ==================== HIGHLIGHT TAG ==================== */
.tag {
  display: inline-block;
  padding: 0.5mm 3mm;
  border-radius: 12px;
  font-size: 7.5pt;
  font-weight: 600;
  font-family: 'Fira Code', monospace;
}
.tag.blue { background: #dbeafe; color: #1e3a8a; }
.tag.violet { background: #ede9fe; color: #4c1d95; }
.tag.emerald { background: #dcfce7; color: #065f46; }
.tag.amber { background: #fef3c7; color: #78350f; }
.tag.rose { background: #ffe4e6; color: #9f1239; }
.tag.cyan { background: #cffafe; color: #164e63; }

/* ==================== TRAJECTORY LEGEND ==================== */
.traj-legend {
  display: flex;
  flex-direction: column;
  gap: 3mm;
  margin: 4mm 0;
}
.traj-item {
  display: flex;
  align-items: center;
  gap: 4mm;
  padding: 3mm 5mm;
  border-radius: 8px;
  border: 1px solid;
}
.traj-item.yellow { background: rgba(250,204,21,0.08); border-color: rgba(250,204,21,0.4); }
.traj-item.red { background: rgba(244,63,94,0.08); border-color: rgba(244,63,94,0.4); }
.traj-item.blue { background: rgba(37,99,235,0.08); border-color: rgba(37,99,235,0.4); }
.traj-item.green { background: rgba(16,185,129,0.08); border-color: rgba(16,185,129,0.4); }
.traj-swatch { width: 30mm; height: 4px; border-radius: 2px; flex-shrink: 0; }
.traj-swatch.yellow { background: #facc15; }
.traj-swatch.red { background: #f43f5e; }
.traj-swatch.blue { background: #3b82f6; box-shadow: none; }
.traj-swatch.blue-dash { background: repeating-linear-gradient(90deg, #3b82f6 0, #3b82f6 5px, transparent 5px, transparent 9px); }
.traj-swatch.green { background: #10b981; }
.traj-label { font-weight: 700; font-size: 9pt; flex: 1; }
.traj-item.yellow .traj-label { color: #854d0e; }
.traj-item.red .traj-label { color: #9f1239; }
.traj-item.blue .traj-label { color: #1e3a8a; }
.traj-item.green .traj-label { color: #065f46; }
.traj-desc { font-size: 8pt; color: #64748b; }

/* ==================== STATUS BADGES ==================== */
.status-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 3mm;
  margin: 4mm 0;
}
.status-card {
  border-radius: 10px;
  padding: 4mm 5mm;
  border: 1px solid;
  display: flex;
  flex-direction: column;
  gap: 1.5mm;
}
.status-card.optimal { background: #f0fdf4; border-color: #86efac; }
.status-card.corrected { background: #eff6ff; border-color: #93c5fd; }
.status-card.warning { background: #fffbeb; border-color: #fcd34d; }
.status-card.critical { background: #fff1f2; border-color: #fda4af; }
.status-code { font-family: 'Fira Code', monospace; font-size: 8pt; font-weight: 700; }
.status-card.optimal .status-code { color: #065f46; }
.status-card.corrected .status-code { color: #1e3a8a; }
.status-card.warning .status-code { color: #78350f; }
.status-card.critical .status-code { color: #9f1239; }
.status-name { font-size: 9pt; font-weight: 700; color: #1e293b; }
.status-spec { font-size: 8pt; color: #64748b; }

/* ==================== PID DIAGRAM VISUAL ==================== */
.pid-diagram {
  display: flex;
  flex-direction: column;
  gap: 3mm;
  margin: 4mm 0;
}
.pid-row {
  display: flex;
  align-items: center;
  gap: 3mm;
}
.pid-gain-box {
  border-radius: 8px;
  padding: 3mm 5mm;
  font-family: 'Fira Code', monospace;
  font-size: 9pt;
  font-weight: 700;
  min-width: 22mm;
  text-align: center;
}
.pid-gain-box.p { background: #dbeafe; color: #1e3a8a; border: 2px solid #93c5fd; }
.pid-gain-box.i { background: #dcfce7; color: #065f46; border: 2px solid #86efac; }
.pid-gain-box.d { background: #ede9fe; color: #4c1d95; border: 2px solid #c4b5fd; }
.pid-desc { font-size: 8.5pt; color: #475569; flex: 1; }

/* ==================== LOSS COMPONENTS ==================== */
.loss-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 2mm;
  margin: 4mm 0;
}
.loss-card {
  border-radius: 8px;
  padding: 3mm 3mm;
  text-align: center;
  border: 1px solid;
  display: flex;
  flex-direction: column;
  gap: 1mm;
}
.loss-card:nth-child(1) { background: #fff1f2; border-color: #fda4af; }
.loss-card:nth-child(2) { background: #eff6ff; border-color: #93c5fd; }
.loss-card:nth-child(3) { background: #f0fdf4; border-color: #86efac; }
.loss-card:nth-child(4) { background: #f5f3ff; border-color: #c4b5fd; }
.loss-card:nth-child(5) { background: #fffbeb; border-color: #fcd34d; }
.loss-symbol {
  font-family: 'Fira Code', monospace;
  font-size: 8pt;
  font-weight: 700;
}
.loss-card:nth-child(1) .loss-symbol { color: #9f1239; }
.loss-card:nth-child(2) .loss-symbol { color: #1e3a8a; }
.loss-card:nth-child(3) .loss-symbol { color: #065f46; }
.loss-card:nth-child(4) .loss-symbol { color: #4c1d95; }
.loss-card:nth-child(5) .loss-symbol { color: #78350f; }
.loss-name { font-size: 7.5pt; font-weight: 600; color: #1e293b; }
.loss-desc { font-size: 7pt; color: #64748b; line-height: 1.4; }

/* ==================== HORIZONTAL DIVIDER ==================== */
.hr { height: 1.5px; background: linear-gradient(90deg, transparent, #cbd5e1, transparent); margin: 5mm 0; }

/* ==================== INTRO/SUMMARY STRIP ==================== */
.intro-strip {
  background: linear-gradient(135deg, #0c1445 0%, #1e3a8a 100%);
  color: white;
  border-radius: 12px;
  padding: 5mm 7mm;
  margin-bottom: 6mm;
}
.intro-strip p { color: rgba(219,234,254,0.9); font-size: 9.5pt; margin: 0; }
.intro-strip.violet {
  background: linear-gradient(135deg, #16032b 0%, #4c1d95 100%);
}
.intro-strip.violet p { color: rgba(237,233,254,0.9); }

/* ==================== SENSOR GRID ==================== */
.sensor-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 3mm;
  margin: 4mm 0;
}
.sensor-card {
  border-radius: 10px;
  padding: 4mm 5mm;
  display: flex;
  flex-direction: column;
  gap: 1.5mm;
  border: 1px solid;
}
.sensor-icon { font-size: 16pt; }
.sensor-name { font-weight: 700; font-size: 9pt; color: #1e293b; }
.sensor-detail { font-size: 8pt; color: #64748b; line-height: 1.5; }
.sensor-card:nth-child(1) { background: linear-gradient(135deg, #eff6ff, #dbeafe); border-color: #93c5fd; }
.sensor-card:nth-child(2) { background: linear-gradient(135deg, #fff1f2, #ffe4e6); border-color: #fda4af; }
.sensor-card:nth-child(3) { background: linear-gradient(135deg, #f5f3ff, #ede9fe); border-color: #c4b5fd; }
.sensor-card:nth-child(4) { background: linear-gradient(135deg, #f0fdf4, #dcfce7); border-color: #86efac; }
.sensor-card:nth-child(5) { background: linear-gradient(135deg, #fffbeb, #fef3c7); border-color: #fcd34d; }

/* ==================== ML ALGORITHMS ==================== */
.ml-compare {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4mm;
  margin: 4mm 0;
}
.ml-algo {
  border-radius: 10px;
  padding: 4mm 5mm;
  border: 1px solid;
}
.ml-algo.rf { background: linear-gradient(135deg, #eff6ff, #dbeafe); border-color: #93c5fd; }
.ml-algo.gb { background: linear-gradient(135deg, #f0fdf4, #dcfce7); border-color: #86efac; }
.ml-algo-name { font-family: 'Outfit', sans-serif; font-size: 11pt; font-weight: 700; margin-bottom: 2mm; }
.ml-algo.rf .ml-algo-name { color: #1e3a8a; }
.ml-algo.gb .ml-algo-name { color: #065f46; }
.ml-bullet { font-size: 8.5pt; color: #475569; margin-bottom: 1mm; padding-left: 4mm; position: relative; }
.ml-bullet::before { content: '▸'; position: absolute; left: 0; color: #60a5fa; }
.ml-algo.gb .ml-bullet::before { color: #34d399; }

/* ==================== NETWORK LAYERS VISUAL ==================== */
.nn-visual {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 3mm;
  margin: 5mm 0;
  padding: 5mm;
  background: #0f172a;
  border-radius: 12px;
}
.nn-layer {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2mm;
}
.nn-layer-nodes {
  display: flex;
  flex-direction: column;
  gap: 2mm;
}
.nn-node {
  width: 10mm;
  height: 10mm;
  border-radius: 50%;
  border: 2px solid;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 6pt;
  font-family: 'Fira Code', monospace;
  font-weight: 600;
}
.nn-node.input { border-color: #3b82f6; background: rgba(59,130,246,0.15); color: #93c5fd; }
.nn-node.hidden { border-color: #7c3aed; background: rgba(124,58,237,0.15); color: #c4b5fd; }
.nn-node.output { border-color: #10b981; background: rgba(16,185,129,0.15); color: #6ee7b7; }
.nn-layer-label {
  font-family: 'Fira Code', monospace;
  font-size: 6.5pt;
  color: #64748b;
  text-align: center;
  line-height: 1.3;
}
.nn-arrow { color: #475569; font-size: 18pt; font-weight: 300; }

/* ==================== DIGITAL TWIN PIPELINE ==================== */
.dt-pipeline {
  display: flex;
  flex-direction: column;
  gap: 3mm;
  margin: 4mm 0;
}
.dt-step {
  border-radius: 10px;
  padding: 4mm 5mm;
  border: 1px solid;
  display: flex;
  align-items: center;
  gap: 4mm;
}
.dt-step.physics { background: #eff6ff; border-color: #93c5fd; }
.dt-step.backend { background: #f0fdf4; border-color: #86efac; }
.dt-step.frontend { background: #f5f3ff; border-color: #c4b5fd; }
.dt-step-num {
  width: 8mm;
  height: 8mm;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  font-size: 9pt;
  font-family: 'Outfit', sans-serif;
  color: white;
  flex-shrink: 0;
}
.dt-step.physics .dt-step-num { background: #2563eb; }
.dt-step.backend .dt-step-num { background: #10b981; }
.dt-step.frontend .dt-step-num { background: #7c3aed; }
.dt-step-title { font-weight: 700; font-size: 9.5pt; color: #1e293b; }
.dt-step-desc { font-size: 8pt; color: #64748b; }

/* ==================== SUMMARY TABLE ==================== */
.summary-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 8.5pt;
  border-radius: 10px;
  overflow: hidden;
  margin: 4mm 0;
}
.summary-table thead tr { background: linear-gradient(90deg, #0f172a, #1e293b); color: white; }
.summary-table th { padding: 3mm 4mm; text-align: left; font-size: 8pt; letter-spacing: 0.5px; text-transform: uppercase; }
.summary-table tbody tr:nth-child(odd) { background: #f8fafc; }
.summary-table tbody tr:nth-child(even) { background: #f1f5f9; }
.summary-table td { padding: 3mm 4mm; border-bottom: 1px solid #e2e8f0; }
.summary-table td:first-child { font-weight: 700; color: #1e293b; }
.summary-table td:nth-child(2) { font-family: 'Fira Code', monospace; font-size: 8pt; }
.badge-basic { background: #dbeafe; color: #1e3a8a; padding: 1px 6px; border-radius: 10px; font-size: 7.5pt; font-weight: 600; }
.badge-advanced { background: #ede9fe; color: #4c1d95; padding: 1px 6px; border-radius: 10px; font-size: 7.5pt; font-weight: 600; }

/* ==================== SPACING HELPERS ==================== */
.mt-2 { margin-top: 2mm; }
.mt-4 { margin-top: 4mm; }
.mb-2 { margin-bottom: 2mm; }
.mb-4 { margin-bottom: 4mm; }

</style>
</head>
<body>

<!-- ======================== COVER PAGE ======================== -->
<div class="cover-page">
  <div class="cover-badge">🔬 Technical Concepts Documentation</div>

  <svg width="90" height="90" viewBox="0 0 90 90" style="margin-bottom: 8mm; position: relative; z-index: 1;">
    <defs>
      <linearGradient id="robot-grad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#60a5fa"/>
        <stop offset="50%" stop-color="#22d3ee"/>
        <stop offset="100%" stop-color="#a78bfa"/>
      </linearGradient>
    </defs>
    <circle cx="45" cy="45" r="44" fill="rgba(37,99,235,0.12)" stroke="rgba(96,165,250,0.3)" stroke-width="1.5"/>
    <circle cx="45" cy="45" r="34" fill="rgba(37,99,235,0.08)" stroke="rgba(96,165,250,0.2)" stroke-width="1"/>
    <!-- Robot arm schematic -->
    <rect x="36" y="18" width="18" height="8" rx="4" fill="url(#robot-grad)" opacity="0.9"/>
    <rect x="41" y="26" width="8" height="16" rx="4" fill="url(#robot-grad)" opacity="0.85"/>
    <rect x="28" y="40" width="34" height="6" rx="3" fill="url(#robot-grad)" opacity="0.8"/>
    <rect x="24" y="46" width="12" height="20" rx="4" fill="url(#robot-grad)" opacity="0.75"/>
    <circle cx="28" cy="67" r="5" fill="none" stroke="#22d3ee" stroke-width="1.5" opacity="0.9"/>
    <!-- Spark particles -->
    <circle cx="22" cy="66" r="1.5" fill="#facc15" opacity="0.9"/>
    <circle cx="19" cy="62" r="1" fill="#fb923c" opacity="0.8"/>
    <circle cx="25" cy="72" r="1" fill="#facc15" opacity="0.7"/>
    <circle cx="17" cy="68" r="1.5" fill="#fbbf24" opacity="0.85"/>
    <!-- Arc glow -->
    <path d="M 22 68 Q 18 63 21 59" stroke="#fde047" stroke-width="1.2" fill="none" opacity="0.8"/>
  </svg>

  <h1 class="cover-title">
    Physics-Informed AI<br/>
    <span>Digital Twin</span> for<br/>
    Adaptive Robotic Welding
  </h1>

  <p class="cover-subtitle">
    A complete, visual, and beginner-friendly guide to every concept —
    from the basics of heat conduction and machine learning,
    all the way to Physics-Informed Neural Networks and real-time closed-loop control.
  </p>

  <div class="cover-divider"></div>

  <div class="cover-topics">
    <div class="cover-topic-item"><div class="cover-topic-dot"></div>Industrial Robotic Welding (GMAW)</div>
    <div class="cover-topic-item"><div class="cover-topic-dot"></div>Heat Conduction & Thermal Physics</div>
    <div class="cover-topic-item"><div class="cover-topic-dot"></div>Thermal Warping & Solid Mechanics</div>
    <div class="cover-topic-item"><div class="cover-topic-dot"></div>Multi-Modal Sensor Fusion</div>
    <div class="cover-topic-item"><div class="cover-topic-dot"></div>Random Forest & Gradient Boosting</div>
    <div class="cover-topic-item"><div class="cover-topic-dot"></div>Neural Networks & Deep Learning</div>
    <div class="cover-topic-item"><div class="cover-topic-dot"></div>Physics-Informed Neural Networks</div>
    <div class="cover-topic-item"><div class="cover-topic-dot"></div>Composite Multi-Objective Loss</div>
    <div class="cover-topic-item"><div class="cover-topic-dot"></div>Closed-Loop PID Adaptive Control</div>
    <div class="cover-topic-item"><div class="cover-topic-dot"></div>Digital Twin Architecture</div>
  </div>

  <div class="cover-footer">
    AI-Based Adaptive Robotic Welding &amp; Quality Monitoring System &nbsp;|&nbsp; Complete Concepts Reference
  </div>
</div>


<!-- ======================== PART 1 BANNER ======================== -->
<div class="part-banner part1">
  <div style="position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;">
    <div class="part-banner-label">Part One</div>
    <h2 class="part-banner-title"><span>Foundational Concepts</span><br/>The Building Blocks</h2>
    <p class="part-banner-desc">
      Before we can understand Physics-Informed Neural Networks and adaptive robotic control,
      we need to firmly grasp the fundamental ideas that power this project.
      Each chapter in Part I gives you a clear and simple explanation with visuals.
    </p>
    <div class="chapter-list">
      <div class="chapter-list-item"><span class="chapter-num">01</span><span class="chapter-name">Industrial Robotic Welding &amp; GMAW Process</span></div>
      <div class="chapter-list-item"><span class="chapter-num">02</span><span class="chapter-name">Thermodynamics &amp; Heat Conduction Physics</span></div>
      <div class="chapter-list-item"><span class="chapter-num">03</span><span class="chapter-name">Solid Mechanics &amp; Thermal Warping Deformation</span></div>
      <div class="chapter-list-item"><span class="chapter-num">04</span><span class="chapter-name">Multi-Modal Sensors &amp; Signal Processing</span></div>
      <div class="chapter-list-item"><span class="chapter-num">05</span><span class="chapter-name">Machine Learning: Classification &amp; Regression</span></div>
      <div class="chapter-list-item"><span class="chapter-num">06</span><span class="chapter-name">Artificial Neural Networks &amp; Deep Learning</span></div>
    </div>
  </div>
  <!-- decorative circles -->
  <div style="position:absolute;top:-20mm;right:-20mm;width:80mm;height:80mm;border-radius:50%;background:radial-gradient(circle,rgba(37,99,235,0.18),transparent 70%);"></div>
  <div style="position:absolute;bottom:-15mm;left:-15mm;width:60mm;height:60mm;border-radius:50%;background:radial-gradient(circle,rgba(34,211,238,0.12),transparent 70%);"></div>
</div>


<!-- ======================== CH 1: ROBOTIC WELDING ======================== -->
<div class="page">
  <div class="page-header">
    <span class="page-header-title">Chapter 01 · Industrial Robotic Welding</span>
    <span class="page-number">3</span>
  </div>

  <div class="chapter-heading">
    <div class="chapter-number-badge">01</div>
    <div class="chapter-title-group">
      <h2>Industrial Robotic Welding</h2>
      <div class="chapter-subtitle">GMAW · Arc Welding · Torch Standoff · Arc Voltage &amp; Current</div>
    </div>
  </div>

  <div class="intro-strip">
    <p>Robotic welding uses a robot arm to move a welding torch along a metal joint seam. The torch creates an electric arc that melts the metal to fuse it together. Understanding the parameters of this process is the first step to understanding why our AI system is needed.</p>
  </div>

  <div class="section-heading">What is GMAW (MIG Welding)?</div>
  <p>Gas Metal Arc Welding (GMAW), commonly called MIG welding, feeds a continuous metal wire through the torch tip. An electric arc jumps between the wire and the metal workpiece, generating enormous heat. This heat melts both the wire (filler material) and the base metal, forming a <strong>molten pool</strong> that solidifies into a strong weld bead.</p>

  <div class="card-row card-row-3">
    <div class="concept-card blue">
      <span class="card-icon">⚡</span>
      <div class="card-title">Electric Arc</div>
      <div class="card-text">A sustained electrical plasma discharge between torch wire and workpiece, reaching <strong>6,000–20,000°C</strong>. It generates the heat needed to melt and fuse metals.</div>
    </div>
    <div class="concept-card amber">
      <span class="card-icon">🔴</span>
      <div class="card-title">Molten Pool</div>
      <div class="card-text">A small puddle of liquid metal (~1,450°C) that forms beneath the arc. As the torch moves, this pool solidifies and forms the <strong>weld bead</strong>.</div>
    </div>
    <div class="concept-card emerald">
      <span class="card-icon">💨</span>
      <div class="card-title">Shielding Gas</div>
      <div class="card-text">Argon/CO₂ gas flows out of the torch to protect the molten pool from oxygen and nitrogen in the air, preventing porosity and weak welds.</div>
    </div>
  </div>

  <div class="section-heading">Key Process Parameters in Our Project</div>

  <div class="card-row card-row-2">
    <div>
      <table class="var-table">
        <thead><tr><th>Parameter</th><th>Value in Simulation</th><th>Meaning</th></tr></thead>
        <tbody>
          <tr><td>v_weld</td><td>5.0 mm/s</td><td>Robot torch travel speed</td></tr>
          <tr><td>Standoff</td><td>15.0 mm</td><td>Gap between torch &amp; metal surface</td></tr>
          <tr><td>V_arc</td><td>20.0 V (nominal)</td><td>Electric arc voltage</td></tr>
          <tr><td>I_arc</td><td>180.0 A (nominal)</td><td>Electric arc current</td></tr>
          <tr><td>T_weld</td><td>1,450 °C</td><td>Target melt pool temperature</td></tr>
          <tr><td>Seam Length</td><td>500 mm</td><td>Total weld seam to traverse</td></tr>
        </tbody>
      </table>
    </div>
    <div style="display:flex;flex-direction:column;gap:3mm;">
      <div class="callout info">
        <span class="callout-emoji">📏</span>
        <div class="callout-content">
          <div class="callout-title">Why Standoff Distance is Critical</div>
          <div class="callout-text">The standoff distance directly controls arc length. Too close → short circuit, spatter. Too far → weak arc, poor fusion. Our target is exactly <strong>15.0 mm</strong>. If metal warps and closes this gap, the arc becomes unstable!</div>
        </div>
      </div>
      <div class="callout warning">
        <span class="callout-emoji">📊</span>
        <div class="callout-content">
          <div class="callout-title">Arc Voltage ↔ Standoff Relationship</div>
          <div class="callout-text">If the metal plate rises (standoff decreases), voltage drops and current spikes. Our sensors detect these deviations before quality is affected. Formula: <strong>V = 20 + 0.7 × (standoff − 15)</strong></div>
        </div>
      </div>
    </div>
  </div>

  <div class="section-heading emerald">The Core Problem: Why AI Adaptation is Needed</div>
  <div class="callout danger">
    <span class="callout-emoji">🔥</span>
    <div class="callout-content">
      <div class="callout-title">Thermal Warping Ruins Straight-Line Welding!</div>
      <div class="callout-text">As welding proceeds, intense heat causes the metal plate to <strong>thermally expand and warp</strong> — bending sideways (up to 4.2 mm) and bowing upward (up to 2.5 mm). A robot following a rigid pre-programmed straight line will miss the actual seam location by millimeters, causing defective welds. This is exactly the problem our AI system solves!</div>
    </div>
  </div>
</div>


<!-- ======================== CH 2: THERMODYNAMICS ======================== -->
<div class="page">
  <div class="page-header">
    <span class="page-header-title">Chapter 02 · Thermodynamics &amp; Heat Conduction</span>
    <span class="page-number">4</span>
  </div>

  <div class="chapter-heading">
    <div class="chapter-number-badge">02</div>
    <div class="chapter-title-group">
      <h2>Thermodynamics &amp; Heat Conduction</h2>
      <div class="chapter-subtitle">Heat Equation · Thermal Diffusivity · Moving Gaussian Heat Source</div>
    </div>
  </div>

  <div class="intro-strip">
    <p>When heat is applied to a metal, it spreads — this is <strong>heat conduction</strong>. We model exactly how temperature evolves across the weld seam over time using a mathematical equation called the <em>Heat Equation</em> (a Partial Differential Equation). This temperature field is what causes all downstream warping behavior.</p>
  </div>

  <div class="section-heading">The Transient Heat Equation (PDE)</div>
  <p>Temperature $T(x,t)$ at position $x$ along the seam at time $t$ evolves according to:</p>

  <div class="formula-box" data-label="1D TRANSIENT HEAT PDE">
    $$\frac{\partial T(x,t)}{\partial t} = \alpha \frac{\partial^2 T(x,t)}{\partial x^2} + \frac{Q(x,t)}{\rho c} - h_{cool}(T(x,t) - T_{ambient})$$
  </div>

  <div class="card-row card-row-3 mt-2">
    <div class="concept-card blue">
      <div class="card-title">$\frac{\partial T}{\partial t}$  &nbsp; Rate of Change</div>
      <div class="card-text">How fast temperature is rising or falling at a given point — the "speed" of heating or cooling.</div>
    </div>
    <div class="concept-card violet">
      <div class="card-title">$\alpha \frac{\partial^2 T}{\partial x^2}$ &nbsp; Diffusion</div>
      <div class="card-text">How heat spreads from hot areas to cooler areas. $\alpha = k/(\rho c)$ — larger $\alpha$ means faster spreading.</div>
    </div>
    <div class="concept-card amber">
      <div class="card-title">$Q(x,t)/\rho c$ &nbsp; Heat Source</div>
      <div class="card-text">The energy injected by the moving welding torch per unit volume per second.</div>
    </div>
  </div>

  <div class="card-row card-row-2 mt-2">
    <div class="concept-card rose">
      <div class="card-title">$h_{cool}(T - T_{amb})$ &nbsp; Convective Cooling</div>
      <div class="card-text">Heat escaping to surrounding air. Increases as the surface gets hotter than ambient. Acts as a natural brake on heating.</div>
    </div>
    <div class="concept-card emerald">
      <div class="card-title">$T_{ambient} = 20°C$ &nbsp; Initial State</div>
      <div class="card-text">Before welding starts, the entire workpiece is at room temperature. This is our <em>initial condition</em> for the PDE.</div>
    </div>
  </div>

  <div class="section-heading">Moving Gaussian Heat Source $Q(x,t)$</div>
  <p>The torch doesn't apply heat uniformly — it concentrates heat directly below the torch tip, fading like a bell curve (Gaussian shape) with distance:</p>

  <div class="formula-box" data-label="MOVING GAUSSIAN HEAT SOURCE">
    $$Q(x,t) = \eta \cdot V_{arc} \cdot I_{arc} \cdot \exp\!\left(-\frac{(x - v_{weld}\cdot t)^2}{2\sigma_q^2}\right)$$
  </div>

  <div class="card-row card-row-3 mt-2">
    <div class="concept-card cyan">
      <span class="card-icon">📍</span>
      <div class="card-title">$(x - v_{weld} \cdot t)$</div>
      <div class="card-text">Distance from current torch center. The torch center is at $x_{torch} = v_{weld} \times t$, moving along the seam.</div>
    </div>
    <div class="concept-card violet">
      <span class="card-icon">🔔</span>
      <div class="card-title">$\sigma_q$ — Width</div>
      <div class="card-text">Controls how wide the heat influence zone is. Larger $\sigma_q$ = heat spreads wider. Modeled from real torch parameters.</div>
    </div>
    <div class="concept-card amber">
      <span class="card-icon">⚙️</span>
      <div class="card-title">$\eta$ — Efficiency</div>
      <div class="card-text">Not all electrical energy converts to heat. $\eta \approx 0.80$ (80%) is a typical thermal efficiency for GMAW welding.</div>
    </div>
  </div>

  <div class="callout insight">
    <span class="callout-emoji">💡</span>
    <div class="callout-content">
      <div class="callout-title">Simple Intuition: Imagine an Ice Cube in a Metal Tray</div>
      <div class="callout-text">If you heat one corner of a metal tray with a hairdryer, heat slowly spreads (diffusion) while the room cools the surface (convective loss). The heat equation precisely models this behavior — just with a moving heat source instead of a stationary hairdryer.</div>
    </div>
  </div>
</div>


<!-- ======================== CH 3: THERMAL WARPING ======================== -->
<div class="page">
  <div class="page-header">
    <span class="page-header-title">Chapter 03 · Solid Mechanics &amp; Thermal Warping</span>
    <span class="page-number">5</span>
  </div>

  <div class="chapter-heading">
    <div class="chapter-number-badge">03</div>
    <div class="chapter-title-group">
      <h2>Solid Mechanics &amp; Thermal Warping</h2>
      <div class="chapter-subtitle">Thermal Expansion · Strain · Lateral Shift · Angular Buckling</div>
    </div>
  </div>

  <div class="intro-strip">
    <p>Once we know the temperature field, we can compute how much the metal physically moves and deforms. Hot metal expands; when only part of a plate is heated, it creates <strong>internal stress</strong> that physically bends and warps the entire workpiece.</p>
  </div>

  <div class="section-heading">Step 1: Thermal Strain from Temperature</div>
  <p>When metal heats up, it expands. The local expansion (strain) at each point is proportional to the temperature rise:</p>

  <div class="formula-box" data-label="THERMAL STRAIN FIELD">
    $$\varepsilon_{thermal}(x,t) = \alpha_T \cdot \bigl(T(x,t) - T_{ambient}\bigr)$$
  </div>

  <div class="callout info">
    <span class="callout-emoji">🔑</span>
    <div class="callout-content">
      <div class="callout-title">$\alpha_T$ — Linear Thermal Expansion Coefficient</div>
      <div class="callout-text">For steel: $\alpha_T \approx 1.2 \times 10^{-5}$ per Kelvin. If temperature rises by 1,000°C, the strain is $0.012$ — meaning 12mm of expansion per meter of metal. Over a 500mm weld seam, this is significant!</div>
    </div>
  </div>

  <div class="section-heading">Step 2: Two Types of Seam Deformation</div>
  <p>The accumulated thermal strain causes two distinct physical displacements of the weld seam:</p>

  <div class="card-row card-row-2 mt-2">
    <div class="concept-card blue" style="padding: 5mm;">
      <div class="card-title" style="font-size:11pt;">↔ Lateral Shift $u_y(x,t)$</div>
      <div class="card-text" style="margin:2mm 0;">The weld seam line moves <strong>sideways (Y axis)</strong> in an S-curve shape. Maximum shift: <strong>4.2 mm</strong>.</div>
      <div class="formula-box" data-label="LATERAL DISPLACEMENT" style="margin-top:2mm;">
        $$u_y = A_y \cdot \sin\!\!\left(\pi\frac{x}{L}\right)\!\!\cdot\!\!\int_0^x \varepsilon(\xi,t)\,d\xi$$
      </div>
      <div class="card-text">The $\sin(\pi x/L)$ creates the characteristic S-curve shape — zero at both ends, maximum in the middle.</div>
    </div>
    <div class="concept-card violet" style="padding: 5mm;">
      <div class="card-title" style="font-size:11pt;">↕ Vertical Buckling $u_z(x,t)$</div>
      <div class="card-text" style="margin:2mm 0;">The metal plate <strong>bows upward (Z axis)</strong> like an arch. Maximum bow: <strong>2.5 mm</strong>.</div>
      <div class="formula-box" data-label="VERTICAL DISPLACEMENT" style="margin-top:2mm;">
        $$u_z = A_z \cdot \left(\frac{x}{L}\right)^{\!2}\!\!\cdot\!\!\int_0^x \varepsilon(\xi,t)\,d\xi$$
      </div>
      <div class="card-text">The $(x/L)^2$ power shape creates progressive upward bowing that grows toward the end of the seam.</div>
    </div>
  </div>

  <div class="section-heading emerald">Visual Intuition: Before vs. After Warping</div>
  <div class="card-row card-row-2">
    <div class="concept-card emerald" style="text-align:center; padding:5mm;">
      <div style="font-size:10pt; font-weight:700; color:#065f46; margin-bottom:3mm;">BEFORE Welding (t=0)</div>
      <svg width="100%" height="50" viewBox="0 0 200 50">
        <line x1="10" y1="25" x2="190" y2="25" stroke="#10b981" stroke-width="3"/>
        <circle cx="10" cy="25" r="4" fill="#10b981"/>
        <circle cx="190" cy="25" r="4" fill="#10b981"/>
        <text x="100" y="15" text-anchor="middle" fill="#065f46" font-size="9" font-family="Inter">Flat, Straight Seam</text>
        <text x="100" y="42" text-anchor="middle" fill="#047857" font-size="8" font-family="Fira Code">y=0, z=15mm (constant)</text>
      </svg>
    </div>
    <div class="concept-card rose" style="text-align:center; padding:5mm;">
      <div style="font-size:10pt; font-weight:700; color:#9f1239; margin-bottom:3mm;">AFTER Welding (t=60s)</div>
      <svg width="100%" height="50" viewBox="0 0 200 50">
        <path d="M10,25 C50,5 100,40 150,20 C170,12 185,22 190,25" stroke="#f43f5e" stroke-width="2.5" fill="none"/>
        <circle cx="10" cy="25" r="4" fill="#f43f5e"/>
        <circle cx="190" cy="25" r="4" fill="#f43f5e"/>
        <text x="100" y="48" text-anchor="middle" fill="#be123c" font-size="8" font-family="Fira Code">warped up to 4.2mm off-center!</text>
      </svg>
    </div>
  </div>
</div>


<!-- ======================== CH 4: SENSORS ======================== -->
<div class="page">
  <div class="page-header">
    <span class="page-header-title">Chapter 04 · Multi-Modal Sensors &amp; Sensor Fusion</span>
    <span class="page-number">6</span>
  </div>

  <div class="chapter-heading">
    <div class="chapter-number-badge">04</div>
    <div class="chapter-title-group">
      <h2>Multi-Modal Sensors &amp; Sensor Fusion</h2>
      <div class="chapter-subtitle">Laser Distance · IR Pyrometer · MEMS Vibration · CV Camera · Arc Telemetry</div>
    </div>
  </div>

  <div class="intro-strip">
    <p>To track the welding process in real-time, our system uses <strong>five types of sensors</strong> simultaneously. "Sensor fusion" means combining all their readings together — like using multiple witnesses to get the most accurate picture of what's happening.</p>
  </div>

  <div class="section-heading">The 5 Sensors in Our Welding Cell</div>

  <div class="sensor-grid">
    <div class="sensor-card">
      <div class="sensor-icon">📡</div>
      <div class="sensor-name">Laser Distance Sensor</div>
      <div class="sensor-detail">Uses laser triangulation to measure the <strong>standoff distance</strong> between torch tip and workpiece surface. If the plate bows up, this reading drops below 15mm — triggering Z-axis correction. Noise: $\sigma = 0.06$ mm.</div>
    </div>
    <div class="sensor-card">
      <div class="sensor-icon">🌡️</div>
      <div class="sensor-name">IR Pyrometer (Thermometer)</div>
      <div class="sensor-detail">Non-contact infrared sensor reading the <strong>melt pool temperature</strong>. Target: 1,450°C. Temperature drops if standoff increases (arc is too far). Formula: $T = 1450 + 0.6t - 18 \times (standoff - 15) + noise$.</div>
    </div>
    <div class="sensor-card">
      <div class="sensor-icon">📳</div>
      <div class="sensor-name">MEMS Accelerometer (Vibration)</div>
      <div class="sensor-detail">Micro-Electro-Mechanical Systems sensor measuring <strong>mechanical vibration</strong> at the torch head (in g-force). High vibration indicates arc instability or erratic path tracking. Threshold: &gt;0.10g = warning.</div>
    </div>
    <div class="sensor-card">
      <div class="sensor-icon">📸</div>
      <div class="sensor-name">Computer Vision (CV) Camera</div>
      <div class="sensor-detail">Camera looks ahead of the torch, detecting the <strong>joint groove position</strong> in Y and Z using image processing. Challenge: 4% chance of glare spikes from metal reflections introduce $\pm 0.6$ mm noise bursts!</div>
    </div>
    <div class="sensor-card" style="grid-column: 1 / -1;">
      <div class="sensor-icon">⚡</div>
      <div class="sensor-name">Arc Telemetry — Voltmeter &amp; Ammeter</div>
      <div class="sensor-detail">Continuously samples arc voltage and current at 20 Hz. These electrical signals serve as indirect standoff indicators: if voltage rises above 20V, the arc is getting too long. Used as both monitoring and ML features.</div>
    </div>
  </div>

  <div class="section-heading emerald">What is Sensor Fusion?</div>
  <div class="card-row card-row-2">
    <p style="margin:0;">Each individual sensor has noise, limitations, and blind spots. <strong>Sensor fusion</strong> combines all readings to achieve better accuracy and reliability than any single sensor alone. In our system, the CV camera's Y-position reading and the laser's Z-distance reading are fused together to compute the 3D path tracking error.</p>
    <div class="formula-box" data-label="3D PATH ERROR METRIC">
      $$e_{3D} = \sqrt{(y_{torch} - y_{actual})^2 + (z_{torch} - z_{target})^2}$$
    </div>
  </div>
</div>


<!-- ======================== CH 5: MACHINE LEARNING ======================== -->
<div class="page">
  <div class="page-header">
    <span class="page-header-title">Chapter 05 · Machine Learning for Quality Classification</span>
    <span class="page-number">7</span>
  </div>

  <div class="chapter-heading">
    <div class="chapter-number-badge">05</div>
    <div class="chapter-title-group">
      <h2>Machine Learning for Quality Classification</h2>
      <div class="chapter-subtitle">Supervised Learning · Random Forest · Gradient Boosting · Feature Importance</div>
    </div>
  </div>

  <div class="intro-strip">
    <p>Our system uses Machine Learning to <strong>automatically classify weld quality</strong> in real-time by learning patterns from thousands of telemetry data points. Think of it as training a very experienced quality inspector who has "seen" 4,000 weld examples.</p>
  </div>

  <div class="section-heading">Supervised Learning Fundamentals</div>

  <div class="card-row card-row-3">
    <div class="concept-card blue">
      <span class="card-icon">📥</span>
      <div class="card-title">Features (X)</div>
      <div class="card-text">Input measurements: path error, laser distance, temperature, vibration, arc voltage, arc current, CV glare flag, AI correction flag.</div>
    </div>
    <div class="concept-card violet">
      <span class="card-icon">🏷️</span>
      <div class="card-title">Target Label (y)</div>
      <div class="card-text">The answer we want to predict: <code>quality_status</code> — one of OPTIMAL, CORRECTED, WARNING, or CRITICAL.</div>
    </div>
    <div class="concept-card emerald">
      <span class="card-icon">📊</span>
      <div class="card-title">Train / Test Split</div>
      <div class="card-text">75% of data is used to <em>train</em> the model. 25% is held back to <em>test</em> how well it works on unseen examples.</div>
    </div>
  </div>

  <div class="section-heading">Two Algorithms Used &amp; Their Key Differences</div>

  <div class="ml-compare">
    <div class="ml-algo rf">
      <div class="ml-algo-name">🌲 Random Forest</div>
      <div class="ml-bullet">Builds <strong>100 independent decision trees</strong> simultaneously</div>
      <div class="ml-bullet">Each tree votes; majority vote wins the classification</div>
      <div class="ml-bullet">Very robust against noisy sensor data (outlier-resistant)</div>
      <div class="ml-bullet">Parameters: n_estimators=100, max_depth=8</div>
      <div class="ml-bullet">Provides <strong>feature importance scores</strong> for analysis</div>
    </div>
    <div class="ml-algo gb">
      <div class="ml-algo-name">📈 Gradient Boosting</div>
      <div class="ml-bullet">Builds trees <strong>sequentially</strong>, each fixing previous errors</div>
      <div class="ml-bullet">Like a team where each person learns from the last person's mistakes</div>
      <div class="ml-bullet">Often more accurate but slower to train</div>
      <div class="ml-bullet">Parameters: n_estimators=100, max_depth=4</div>
      <div class="ml-bullet">Optimizes <strong>gradient descent on classification loss</strong></div>
    </div>
  </div>

  <div class="section-heading emerald">Feature Importance — What Does the AI Focus On?</div>
  <p>After training, the model reports which sensor readings mattered most for predicting weld quality:</p>

  <div style="margin: 3mm 0;">
    <div style="display:flex; align-items:center; gap:3mm; margin-bottom:2.5mm;">
      <span style="font-family:'Fira Code',monospace; font-size:8pt; width:32mm; color:#1e293b;">path_error_3d</span>
      <div style="flex:1; background:#e2e8f0; border-radius:4px; height:8px; overflow:hidden;"><div style="width:35%; height:100%; background:linear-gradient(90deg,#2563eb,#60a5fa); border-radius:4px;"></div></div>
      <span style="font-size:8pt; color:#2563eb; font-weight:700; min-width:12mm;">35%</span>
    </div>
    <div style="display:flex; align-items:center; gap:3mm; margin-bottom:2.5mm;">
      <span style="font-family:'Fira Code',monospace; font-size:8pt; width:32mm; color:#1e293b;">laser_distance</span>
      <div style="flex:1; background:#e2e8f0; border-radius:4px; height:8px; overflow:hidden;"><div style="width:22%; height:100%; background:linear-gradient(90deg,#7c3aed,#a78bfa); border-radius:4px;"></div></div>
      <span style="font-size:8pt; color:#7c3aed; font-weight:700; min-width:12mm;">22%</span>
    </div>
    <div style="display:flex; align-items:center; gap:3mm; margin-bottom:2.5mm;">
      <span style="font-family:'Fira Code',monospace; font-size:8pt; width:32mm; color:#1e293b;">arc_voltage_v</span>
      <div style="flex:1; background:#e2e8f0; border-radius:4px; height:8px; overflow:hidden;"><div style="width:18%; height:100%; background:linear-gradient(90deg,#0891b2,#22d3ee); border-radius:4px;"></div></div>
      <span style="font-size:8pt; color:#0891b2; font-weight:700; min-width:12mm;">18%</span>
    </div>
    <div style="display:flex; align-items:center; gap:3mm; margin-bottom:2.5mm;">
      <span style="font-family:'Fira Code',monospace; font-size:8pt; width:32mm; color:#1e293b;">weld_temp</span>
      <div style="flex:1; background:#e2e8f0; border-radius:4px; height:8px; overflow:hidden;"><div style="width:12%; height:100%; background:linear-gradient(90deg,#d97706,#fbbf24); border-radius:4px;"></div></div>
      <span style="font-size:8pt; color:#d97706; font-weight:700; min-width:12mm;">12%</span>
    </div>
    <div style="display:flex; align-items:center; gap:3mm; margin-bottom:2.5mm;">
      <span style="font-family:'Fira Code',monospace; font-size:8pt; width:32mm; color:#1e293b;">vibration_g</span>
      <div style="flex:1; background:#e2e8f0; border-radius:4px; height:8px; overflow:hidden;"><div style="width:8%; height:100%; background:linear-gradient(90deg,#dc2626,#f87171); border-radius:4px;"></div></div>
      <span style="font-size:8pt; color:#dc2626; font-weight:700; min-width:12mm;">8%</span>
    </div>
    <div style="display:flex; align-items:center; gap:3mm;">
      <span style="font-family:'Fira Code',monospace; font-size:8pt; width:32mm; color:#1e293b;">other features</span>
      <div style="flex:1; background:#e2e8f0; border-radius:4px; height:8px; overflow:hidden;"><div style="width:5%; height:100%; background:linear-gradient(90deg,#64748b,#94a3b8); border-radius:4px;"></div></div>
      <span style="font-size:8pt; color:#64748b; font-weight:700; min-width:12mm;">5%</span>
    </div>
  </div>
</div>


<!-- ======================== CH 6: NEURAL NETWORKS ======================== -->
<div class="page">
  <div class="page-header">
    <span class="page-header-title">Chapter 06 · Artificial Neural Networks &amp; Deep Learning</span>
    <span class="page-number">8</span>
  </div>

  <div class="chapter-heading">
    <div class="chapter-number-badge">06</div>
    <div class="chapter-title-group">
      <h2>Artificial Neural Networks &amp; Deep Learning</h2>
      <div class="chapter-subtitle">Multi-Layer Perceptron · Loss Functions · Backpropagation · PyTorch</div>
    </div>
  </div>

  <div class="intro-strip">
    <p>A neural network is a mathematical model loosely inspired by the brain — made up of connected layers of "neurons" that learn to transform inputs into desired outputs. This chapter gives you the foundation needed to understand our PINN (next chapter).</p>
  </div>

  <div class="section-heading">Neural Network Structure: Multi-Layer Perceptron (MLP)</div>

  <div class="nn-visual">
    <div class="nn-layer">
      <div class="nn-layer-nodes">
        <div class="nn-node input">x</div>
        <div class="nn-node input">t</div>
        <div class="nn-node input">Q</div>
        <div class="nn-node input">v</div>
      </div>
      <div class="nn-layer-label" style="color:#60a5fa;">INPUT<br/>LAYER<br/>(4 nodes)</div>
    </div>
    <div class="nn-arrow">→</div>
    <div class="nn-layer">
      <div class="nn-layer-nodes">
        <div class="nn-node hidden">h</div>
        <div class="nn-node hidden">h</div>
        <div class="nn-node hidden">h</div>
        <div class="nn-node hidden">h</div>
        <div class="nn-node hidden">h</div>
      </div>
      <div class="nn-layer-label" style="color:#a78bfa;">HIDDEN<br/>LAYER 1<br/>(128 nodes)</div>
    </div>
    <div class="nn-arrow">→</div>
    <div class="nn-layer">
      <div class="nn-layer-nodes">
        <div class="nn-node hidden">h</div>
        <div class="nn-node hidden">h</div>
        <div class="nn-node hidden">h</div>
        <div class="nn-node hidden">h</div>
        <div class="nn-node hidden">h</div>
      </div>
      <div class="nn-layer-label" style="color:#a78bfa;">HIDDEN<br/>LAYER 2<br/>(128 nodes)</div>
    </div>
    <div class="nn-arrow">→</div>
    <div class="nn-layer">
      <div class="nn-layer-nodes">
        <div class="nn-node hidden">h</div>
        <div class="nn-node hidden">h</div>
        <div class="nn-node hidden">h</div>
        <div class="nn-node hidden">h</div>
        <div class="nn-node hidden">h</div>
      </div>
      <div class="nn-layer-label" style="color:#a78bfa;">HIDDEN<br/>LAYER 3<br/>(128 nodes)</div>
    </div>
    <div class="nn-arrow">→</div>
    <div class="nn-layer">
      <div class="nn-layer-nodes">
        <div class="nn-node output">T̂</div>
        <div class="nn-node output">û_y</div>
        <div class="nn-node output">û_z</div>
      </div>
      <div class="nn-layer-label" style="color:#6ee7b7;">OUTPUT<br/>LAYER<br/>(3 nodes)</div>
    </div>
  </div>

  <div class="section-heading">How a Neuron Computes</div>
  <div class="card-row card-row-2">
    <div class="formula-box" data-label="SINGLE NEURON COMPUTATION">
      $$h_j = \text{Tanh}\!\left(\sum_i w_{ij} \cdot x_i + b_j\right)$$
    </div>
    <div class="callout insight">
      <span class="callout-emoji">🧠</span>
      <div class="callout-content">
        <div class="callout-title">What Neurons Do</div>
        <div class="callout-text">Each neuron takes a <em>weighted sum</em> of all incoming values, adds a bias, then applies a non-linear <em>activation function</em> (Tanh or GELU). The network learns by adjusting weights $w_{ij}$ and biases $b_j$.</div>
      </div>
    </div>
  </div>

  <div class="section-heading emerald">The 4-Step Learning Cycle</div>
  <div class="pipeline">
    <div class="pipeline-step">1. Forward Pass<br/><span style="font-weight:400;font-size:7pt;">Predict output</span></div>
    <div class="pipeline-arrow">→</div>
    <div class="pipeline-step violet">2. Compute Loss<br/><span style="font-weight:400;font-size:7pt;">Measure error</span></div>
    <div class="pipeline-arrow">→</div>
    <div class="pipeline-step emerald">3. Backpropagation<br/><span style="font-weight:400;font-size:7pt;">Calculate gradients</span></div>
    <div class="pipeline-arrow">→</div>
    <div class="pipeline-step rose">4. Gradient Descent<br/><span style="font-weight:400;font-size:7pt;">Update weights</span></div>
  </div>

  <div class="formula-box" data-label="MSE LOSS FUNCTION" style="margin-top:3mm;">
    $$\mathcal{L}_{MSE} = \frac{1}{N}\sum_{i=1}^{N}\left(\hat{y}_i - y_i\right)^2$$
  </div>

  <div class="callout info">
    <span class="callout-emoji">🔧</span>
    <div class="callout-content">
      <div class="callout-title">PyTorch in Our Project</div>
      <div class="callout-text">PyTorch is a deep learning framework used for building and training our PINN neural network. Its key superpower for our project is <code>torch.autograd</code> — which automatically computes exact mathematical derivatives of the neural network output with respect to its inputs, enabling us to check physics laws!</div>
    </div>
  </div>
</div>


<!-- ======================== PART 2 BANNER ======================== -->
<div class="part-banner part2">
  <div style="position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;">
    <div class="part-banner-label">Part Two</div>
    <h2 class="part-banner-title"><span>Advanced Concepts</span><br/>Project-Specific Systems</h2>
    <p class="part-banner-desc">
      Now that we have the fundamentals, we can understand the advanced systems that make this
      project state-of-the-art: Physics-Informed Neural Networks, closed-loop adaptive control,
      and the real-time digital twin architecture.
    </p>
    <div class="chapter-list">
      <div class="chapter-list-item"><span class="chapter-num">07</span><span class="chapter-name">Physics-Informed Neural Networks (PINNs)</span></div>
      <div class="chapter-list-item"><span class="chapter-num">08</span><span class="chapter-name">PINN Composite Physics Loss Function</span></div>
      <div class="chapter-list-item"><span class="chapter-num">09</span><span class="chapter-name">Closed-Loop Adaptive Trajectory Compensation</span></div>
      <div class="chapter-list-item"><span class="chapter-num">10</span><span class="chapter-name">AI Weld Quality &amp; Anomaly Prediction System</span></div>
      <div class="chapter-list-item"><span class="chapter-num">11</span><span class="chapter-name">Digital Twin System Architecture</span></div>
    </div>
  </div>
  <div style="position:absolute;top:-20mm;right:-20mm;width:80mm;height:80mm;border-radius:50%;background:radial-gradient(circle,rgba(124,58,237,0.2),transparent 70%);"></div>
  <div style="position:absolute;bottom:-15mm;left:-15mm;width:60mm;height:60mm;border-radius:50%;background:radial-gradient(circle,rgba(240,171,252,0.12),transparent 70%);"></div>
</div>


<!-- ======================== CH 7: PINNs ======================== -->
<div class="page">
  <div class="page-header">
    <span class="page-header-title">Chapter 07 · Physics-Informed Neural Networks (PINNs)</span>
    <span class="page-number">10</span>
  </div>

  <div class="chapter-heading advanced">
    <div class="chapter-number-badge">07</div>
    <div class="chapter-title-group">
      <h2>Physics-Informed Neural Networks</h2>
      <div class="chapter-subtitle">Data-Driven vs. Physics-Informed · torch.autograd · Collocation Points</div>
    </div>
  </div>

  <div class="intro-strip violet">
    <p>A PINN is a revolutionary idea: instead of letting a neural network learn purely from data, we also force it to <em>respect the laws of physics</em>. This means the AI cannot predict physically impossible things like negative temperatures or metal appearing from nowhere.</p>
  </div>

  <div class="section-heading violet">Why Standard ML Fails for Physics Problems</div>

  <div class="card-row card-row-2">
    <div class="concept-card rose">
      <span class="card-icon">❌</span>
      <div class="card-title">Standard Neural Network</div>
      <div class="card-text">Learns only from data. If sensors are sparse or noisy, predictions become <strong>physically impossible</strong> — negative temperatures, instantaneous teleportation, violations of energy conservation. Meaningless results!</div>
    </div>
    <div class="concept-card emerald">
      <span class="card-icon">✅</span>
      <div class="card-title">Physics-Informed NN (PINN)</div>
      <div class="card-text">Learns from data AND is constrained by physical laws (PDEs, boundary conditions, conservation laws). Even with very <strong>sparse data</strong>, predictions remain physically valid and meaningful.</div>
    </div>
  </div>

  <div class="section-heading violet">The Key Innovation: Automatic Differentiation</div>
  <p>The magic of PINNs lies in <code>torch.autograd</code> — PyTorch's ability to compute <strong>exact mathematical derivatives</strong> of the neural network output:</p>

  <div class="card-row card-row-2">
    <div class="callout insight">
      <span class="callout-emoji">⚡</span>
      <div class="callout-content">
        <div class="callout-title">torch.autograd in Simple Terms</div>
        <div class="callout-text">For any neural network output $\hat{T}(x,t)$, PyTorch can automatically compute $\frac{\partial \hat{T}}{\partial t}$ and $\frac{\partial^2 \hat{T}}{\partial x^2}$ exactly — no approximations, no finite difference grids. This lets us evaluate whether the PDE residual $R_T = 0$ at any point!</div>
      </div>
    </div>
    <div class="formula-box" data-label="PDE RESIDUAL COMPUTATION">
      $$R_T(x,t) = \underbrace{\frac{\partial\hat{T}}{\partial t}}_{\text{autograd}} - \alpha\underbrace{\frac{\partial^2\hat{T}}{\partial x^2}}_{\text{autograd}} - \frac{Q}{\rho c} + h_{cool}(\hat{T}-T_{amb})$$
    </div>
  </div>

  <div class="section-heading violet">Mesh-Free Collocation Points</div>
  <p>Traditional physics solvers (like Finite Element Analysis / FEA) need complex meshes — millions of grid points. PINNs work differently:</p>

  <div class="card-row card-row-3">
    <div class="concept-card violet">
      <span class="card-icon">🎲</span>
      <div class="card-title">Random Sampling</div>
      <div class="card-text">We randomly sample thousands of $(x_i, t_i)$ coordinate pairs anywhere in the continuous space-time domain $[0,L] \times [0,T]$.</div>
    </div>
    <div class="concept-card blue">
      <span class="card-icon">🔍</span>
      <div class="card-title">Residual Evaluation</div>
      <div class="card-text">At each collocation point, we evaluate whether the PDE residual $R_T(x_i, t_i) \approx 0$. If not, the loss function penalizes the network.</div>
    </div>
    <div class="concept-card amber">
      <span class="card-icon">📐</span>
      <div class="card-title">No Mesh Required</div>
      <div class="card-text">Unlike FEA, we don't need to partition space into triangles or hexahedra. The PINN learns a continuous function valid everywhere in the domain.</div>
    </div>
  </div>
</div>


<!-- ======================== CH 8: COMPOSITE LOSS ======================== -->
<div class="page">
  <div class="page-header">
    <span class="page-header-title">Chapter 08 · PINN Composite Physics Loss Function</span>
    <span class="page-number">11</span>
  </div>

  <div class="chapter-heading advanced">
    <div class="chapter-number-badge">08</div>
    <div class="chapter-title-group">
      <h2>PINN Composite Physics Loss Function</h2>
      <div class="chapter-subtitle">5 Loss Components · Weighting · Multi-Objective Optimization</div>
    </div>
  </div>

  <div class="intro-strip violet">
    <p>The PINN is trained by minimizing a <strong>composite loss function</strong> made of 5 physics-grounded components. Each component enforces a different physical constraint. Together, they guarantee that the neural network's predictions are not just accurate, but physically consistent and meaningful.</p>
  </div>

  <div class="section-heading violet">The Total Loss Equation</div>

  <div class="formula-box" data-label="COMPOSITE PHYSICS-INFORMED LOSS">
    $$\mathcal{L}_{total} = \lambda_{pde}\,\mathcal{L}_{PDE} + \lambda_{ic}\,\mathcal{L}_{IC} + \lambda_{bc}\,\mathcal{L}_{BC} + \lambda_{mech}\,\mathcal{L}_{mech} + \lambda_{data}\,\mathcal{L}_{data}$$
  </div>

  <div class="loss-grid mt-2">
    <div class="loss-card">
      <div class="loss-symbol">$\mathcal{L}_{PDE}$</div>
      <div class="loss-name">PDE Heat Residual</div>
      <div class="loss-desc">Must satisfy heat equation at all collocation points</div>
    </div>
    <div class="loss-card">
      <div class="loss-symbol">$\mathcal{L}_{IC}$</div>
      <div class="loss-name">Initial Condition</div>
      <div class="loss-desc">At t=0, all temperatures must be T_ambient = 20°C</div>
    </div>
    <div class="loss-card">
      <div class="loss-symbol">$\mathcal{L}_{BC}$</div>
      <div class="loss-name">Boundary Condition</div>
      <div class="loss-desc">Insulated edges: no heat leaves at x=0 or x=L</div>
    </div>
    <div class="loss-card">
      <div class="loss-symbol">$\mathcal{L}_{mech}$</div>
      <div class="loss-name">Mech. Consistency</div>
      <div class="loss-desc">Displacements must match integrated thermal strain law</div>
    </div>
    <div class="loss-card">
      <div class="loss-symbol">$\mathcal{L}_{data}$</div>
      <div class="loss-name">Sparse Sensor Data</div>
      <div class="loss-desc">Predictions must match real sensor measurements</div>
    </div>
  </div>

  <div class="section-heading violet">Each Loss Component Explained</div>

  <div class="formula-box" data-label="COMPONENT 1 — PDE HEAT RESIDUAL LOSS" style="margin-bottom:3mm;">
    $$\mathcal{L}_{PDE} = \frac{1}{N_{coll}}\sum_{i=1}^{N_{coll}}\left|R_T(x_i,t_i)\right|^2 \quad \text{where } R_T = \frac{\partial\hat{T}}{\partial t} - \alpha\frac{\partial^2\hat{T}}{\partial x^2} - \frac{Q}{\rho c} + h_{cool}(\hat{T}-T_{amb})$$
  </div>

  <div class="card-row card-row-2" style="gap:2.5mm;">
    <div class="formula-box" data-label="COMPONENT 2 — INITIAL CONDITION">
      $$\mathcal{L}_{IC} = \frac{1}{N_{ic}}\sum_{i}\left|\hat{T}(x_i,0) - T_{amb}\right|^2$$
    </div>
    <div class="formula-box" data-label="COMPONENT 3 — BOUNDARY CONDITION">
      $$\mathcal{L}_{BC} = \frac{1}{N_{bc}}\sum_{i}\!\left[\left|\partial_x\hat{T}\big|_{x=0}\right|^2 + \left|\partial_x\hat{T}\big|_{x=L}\right|^2\right]$$
    </div>
  </div>

  <div class="callout insight" style="margin-top:3mm;">
    <span class="callout-emoji">🎯</span>
    <div class="callout-content">
      <div class="callout-title">Simple Analogy: Multi-Objective Optimization</div>
      <div class="callout-text">Imagine training an apprentice welder who must simultaneously: (1) follow the heat physics rules, (2) start at room temperature, (3) not lose heat at the edges, (4) match measured deformations, (5) match sensor readings. The $\lambda$ weights control how strictly each rule is enforced relative to the others. This is exactly what the composite loss function does for the neural network!</div>
    </div>
  </div>
</div>


<!-- ======================== CH 9: ADAPTIVE CONTROL ======================== -->
<div class="page">
  <div class="page-header">
    <span class="page-header-title">Chapter 09 · Closed-Loop Adaptive Trajectory Compensation</span>
    <span class="page-number">12</span>
  </div>

  <div class="chapter-heading advanced">
    <div class="chapter-number-badge">09</div>
    <div class="chapter-title-group">
      <h2>Closed-Loop Adaptive Trajectory Compensation</h2>
      <div class="chapter-subtitle">4-Color Legend · PID Control · Real-Time Correction · Physical Limits</div>
    </div>
  </div>

  <div class="intro-strip violet">
    <p>Using PINN predictions and live sensor feedback, our adaptive controller continuously adjusts the robot torch position in real-time to follow the <em>actual warped seam</em> rather than the original straight-line plan. This is called <strong>closed-loop control</strong>.</p>
  </div>

  <div class="section-heading violet">Standard 4-Color Trajectory Legend</div>
  <p>All visualizations in this project use a standardized color code to represent the 4 trajectories:</p>

  <div class="traj-legend">
    <div class="traj-item yellow">
      <div class="traj-swatch yellow"></div>
      <div>
        <div class="traj-label">🟡 YELLOW — Nominal Reference $P_{plan}(x)$</div>
        <div class="traj-desc">The original pre-programmed straight-line path. This is where the robot <em>was supposed to go</em> without any deformation knowledge.</div>
      </div>
    </div>
    <div class="traj-item red">
      <div class="traj-swatch red"></div>
      <div>
        <div class="traj-label">🔴 RED — Actual Deformed Seam $P_{actual}(x)$</div>
        <div class="traj-desc">The true position of the weld seam after thermal warping. This is the <em>ground truth</em> computed by the thermo-mechanical physics simulator.</div>
      </div>
    </div>
    <div class="traj-item blue">
      <div class="traj-swatch blue-dash"></div>
      <div>
        <div class="traj-label">🔵 BLUE — PINN Predicted Seam $P_{predicted}(x)$</div>
        <div class="traj-desc">The neural network's prediction of where the deformed seam should be. Dashed line to distinguish from ground truth. Shows how close the AI prediction is to reality.</div>
      </div>
    </div>
    <div class="traj-item green">
      <div class="traj-swatch green"></div>
      <div>
        <div class="traj-label">🟢 GREEN — Adaptive Corrected Torch $P_{corrected}(x)$</div>
        <div class="traj-desc">The actual torch path after adaptive compensation. Ideally overlaps with the red actual seam — showing successful correction of the warping-induced offset.</div>
      </div>
    </div>
  </div>

  <div class="section-heading violet">PID Feedback Controller</div>
  <p>The PID (Proportional-Integral-Derivative) controller computes torch correction steps at 20 Hz:</p>

  <div class="formula-box" data-label="PID CONTROL LAW">
    $$\Delta y(t) = K_p \cdot e_y(t) \;+\; K_i \int_0^t e_y(\tau)\,d\tau \;+\; K_d \frac{d\,e_y(t)}{dt}$$
  </div>

  <div class="pid-diagram">
    <div class="pid-row">
      <div class="pid-gain-box p">Kp = 0.70</div>
      <div class="pid-desc"><strong>Proportional:</strong> Reacts instantly to the current error $e_y$. Larger error → larger correction step. Provides the bulk of the correction force.</div>
    </div>
    <div class="pid-row">
      <div class="pid-gain-box i">Ki = 0.15</div>
      <div class="pid-desc"><strong>Integral:</strong> Accumulates past errors over time. Eliminates persistent <em>steady-state offset</em> that the P term alone cannot fix. Integrated error is clamped to $[-3.0, +3.0]$ mm to prevent windup.</div>
    </div>
    <div class="pid-row">
      <div class="pid-gain-box d">Kd = 0.08</div>
      <div class="pid-desc"><strong>Derivative:</strong> Reacts to the rate of change of error. Dampens sudden movements to prevent <em>overshoot oscillations</em>. Acts as a "brake" on fast corrections.</div>
    </div>
  </div>

  <div class="callout success">
    <span class="callout-emoji">🎯</span>
    <div class="callout-content">
      <div class="callout-title">Result: Physical Actuator Speed Limits</div>
      <div class="callout-text">Each correction step is clamped to $\pm 0.8\text{ mm/step}$ — the physical motor speed limit. This prevents the robot arm from jerking or violating kinematic constraints. Correction steps: $|\Delta y| \leq 0.8$ mm, $|\Delta z| \leq 0.8$ mm per 0.05s timestep (20 Hz).</div>
    </div>
  </div>
</div>


<!-- ======================== CH 10: QUALITY AI ======================== -->
<div class="page">
  <div class="page-header">
    <span class="page-header-title">Chapter 10 · AI Weld Quality &amp; Anomaly Prediction</span>
    <span class="page-number">13</span>
  </div>

  <div class="chapter-heading advanced">
    <div class="chapter-number-badge">10</div>
    <div class="chapter-title-group">
      <h2>AI Weld Quality &amp; Anomaly Prediction</h2>
      <div class="chapter-subtitle">Real-Time Quality Scoring · Defect Status Codes · ML Classification</div>
    </div>
  </div>

  <div class="intro-strip violet">
    <p>At every timestep (20 Hz), the system computes a real-time <strong>Weld Quality Index</strong> from sensor readings and assigns a defect status code. The Random Forest ML model then classifies future quality status based on learned patterns from historical telemetry.</p>
  </div>

  <div class="section-heading violet">Real-Time Quality Scoring Formula</div>

  <div class="formula-box" data-label="WELD QUALITY INDEX (0–100%)">
    $$\text{Quality Score} = \max\!\left(0,\;\min\!\left(100,\; 100 - \underbrace{35 \cdot e_{3D}}_{\text{path penalty}} - \underbrace{10\cdot|V_{arc}-20|}_{\text{voltage penalty}} - \underbrace{90\cdot\max(0,\text{vib}-0.10)}_{\text{vibration penalty}}\right)\right)$$
  </div>

  <div class="card-row card-row-3 mt-2">
    <div class="concept-card rose">
      <div class="card-title">Path Error Penalty</div>
      <div class="card-text">Each mm of 3D path tracking error subtracts <strong>35 quality points</strong>. A 1mm miss causes a major quality drop — reflecting the strong correlation between positioning accuracy and weld integrity.</div>
    </div>
    <div class="concept-card amber">
      <div class="card-title">Voltage Penalty</div>
      <div class="card-text">Each volt of arc voltage deviation from nominal (20V) subtracts <strong>10 quality points</strong>. Arc instability directly affects bead width and penetration depth.</div>
    </div>
    <div class="concept-card violet">
      <div class="card-title">Vibration Penalty</div>
      <div class="card-text">Excessive mechanical vibration above 0.10g subtracts <strong>90 points per g</strong>. High vibration causes torch oscillation, producing uneven welds.</div>
    </div>
  </div>

  <div class="section-heading violet">Defect Status Classification Matrix</div>

  <div class="status-grid">
    <div class="status-card optimal">
      <div class="status-code">CODE 0 · OPTIMAL_WELD</div>
      <div class="status-name">✅ Perfect Quality</div>
      <div class="status-spec">Path Error &lt; 0.40 mm · Score ≥ 85%</div>
      <div class="card-text" style="font-size:8pt; color:#475569; margin-top:1mm;">Flawless bead, minimal heat distortion, ideal arc stability. Robot is tracking the seam perfectly. No corrective action needed.</div>
    </div>
    <div class="status-card corrected">
      <div class="status-code">CODE 1 · ADAPTIVE_CORRECTED</div>
      <div class="status-name">🔵 AI Active — Tracking</div>
      <div class="status-spec">Path Error &lt; 0.90 mm · Score ≥ 68%</div>
      <div class="card-text" style="font-size:8pt; color:#475569; margin-top:1mm;">Thermal warping detected. AI PID compensation is actively correcting the torch path. Quality is maintained within acceptable limits.</div>
    </div>
    <div class="status-card warning">
      <div class="status-code">CODE 2 · WARPING_WARNING</div>
      <div class="status-name">⚠️ High Deformation</div>
      <div class="status-spec">Path Error &lt; 1.70 mm · Score ≥ 45%</div>
      <div class="card-text" style="font-size:8pt; color:#475569; margin-top:1mm;">Significant thermal expansion; tracking is reaching its operational limits. Weld quality is degraded. Operator alert may be triggered.</div>
    </div>
    <div class="status-card critical">
      <div class="status-code">CODE 3 · CRITICAL_PATH_DEFECT</div>
      <div class="status-name">🔴 Defect — Stop!</div>
      <div class="status-spec">Path Error ≥ 1.70 mm · Score &lt; 45%</div>
      <div class="card-text" style="font-size:8pt; color:#475569; margin-top:1mm;">Torch has drifted severely off the seam. Risk of burn-through, undercut, or severe gap defect. Requires immediate halt and intervention.</div>
    </div>
  </div>
</div>


<!-- ======================== CH 11: DIGITAL TWIN ======================== -->
<div class="page">
  <div class="page-header">
    <span class="page-header-title">Chapter 11 · Digital Twin System Architecture</span>
    <span class="page-number">14</span>
  </div>

  <div class="chapter-heading advanced">
    <div class="chapter-number-badge">11</div>
    <div class="chapter-title-group">
      <h2>Digital Twin System Architecture</h2>
      <div class="chapter-subtitle">PyBullet · FastAPI · WebSocket · React/Vite · 2D HUD Overlay</div>
    </div>
  </div>

  <div class="intro-strip violet">
    <p>A <strong>Digital Twin</strong> is a real-time virtual replica of the physical welding cell. It mirrors every physical event — robot arm kinematics, thermal field evolution, sensor readings, and PINN predictions — all synchronized in real-time via a web-based dashboard. Our system integrates four interconnected layers.</p>
  </div>

  <div class="section-heading violet">What is a Digital Twin?</div>
  <div class="card-row card-row-2">
    <div class="callout insight">
      <span class="callout-emoji">🌐</span>
      <div class="callout-content">
        <div class="callout-title">Simple Analogy: A Live Mirror</div>
        <div class="callout-text">A digital twin is like a live video feed of a physical system, but instead of a camera, it uses sensors, physics models, and AI. When the real welding robot moves, the digital twin moves too. When the metal plate warps, the digital twin warps too — displayed in real-time on a web browser.</div>
      </div>
    </div>
    <div class="callout info">
      <span class="callout-emoji">📡</span>
      <div class="callout-content">
        <div class="callout-title">WebSocket = Real-Time Data Highway</div>
        <div class="callout-text">Instead of the browser asking the server "what's happening?" every second, WebSocket creates a persistent two-way connection. The server <em>pushes</em> data to the browser at 20 Hz (every 50ms). This gives smooth, live visualization of the welding process.</div>
      </div>
    </div>
  </div>

  <div class="section-heading violet">End-to-End System Integration Pipeline</div>

  <div class="dt-pipeline">
    <div class="dt-step physics">
      <div class="dt-step-num">1</div>
      <div>
        <div class="dt-step-title">🤖 Physics & Simulation Engine (Python)</div>
        <div class="dt-step-desc">PyBullet 3D robot kinematics simulation + thermo-mechanical PDE numerical solver + multi-modal sensor noise simulation. Runs at 20 Hz generating full telemetry records at each timestep.</div>
      </div>
    </div>
    <div style="text-align:center; color:#94a3b8; font-size:14pt; margin: -1mm 0;">↓</div>
    <div class="dt-step backend">
      <div class="dt-step-num">2</div>
      <div>
        <div class="dt-step-title">⚡ FastAPI Backend Server (Python)</div>
        <div class="dt-step-desc">Async REST API + WebSocket endpoint <code>/ws/telemetry</code>. Hosts the trained PyTorch PINN model for real-time inference. Hosts the Random Forest quality classifier. Streams JSON telemetry packets to connected web clients at 20 Hz.</div>
      </div>
    </div>
    <div style="text-align:center; color:#94a3b8; font-size:14pt; margin: -1mm 0;">↓</div>
    <div class="dt-step frontend">
      <div class="dt-step-num">3</div>
      <div>
        <div class="dt-step-title">🖥️ Web Digital Twin Dashboard (TypeScript / React)</div>
        <div class="dt-step-desc">Vite + React + TypeScript frontend consuming WebSocket stream. Three.js 3D viewport for robot arm visualization. Canvas 2D overlay HUD displaying 4-color trajectory tracks, sensor telemetry charts, quality status indicators, and live path error metrics.</div>
      </div>
    </div>
  </div>

  <div class="section-heading emerald">Technology Stack Summary</div>

  <div class="card-row card-row-3">
    <div class="concept-card blue">
      <span class="card-icon">🐍</span>
      <div class="card-title">PyBullet</div>
      <div class="card-text">Physics simulation engine for 3D robot arm kinematics. Simulates joint angles, torch position, and end-effector trajectory in real-time 3D space.</div>
    </div>
    <div class="concept-card emerald">
      <span class="card-icon">🚀</span>
      <div class="card-title">FastAPI</div>
      <div class="card-text">Modern, high-performance Python web framework with async support and built-in WebSocket protocol. Serves the PINN model inference results and telemetry stream.</div>
    </div>
    <div class="concept-card violet">
      <span class="card-icon">⚛️</span>
      <div class="card-title">React + Vite</div>
      <div class="card-text">Frontend framework with blazing-fast hot-reload dev server. Renders the interactive 2D HUD digital twin dashboard displaying all live sensor and AI telemetry.</div>
    </div>
  </div>
</div>


<!-- ======================== SUMMARY PAGE ======================== -->
<div class="page">
  <div class="page-header">
    <span class="page-header-title">Complete Concept Summary Reference</span>
    <span class="page-number">15</span>
  </div>

  <div style="background: linear-gradient(135deg, #0c1445, #1e3a8a); border-radius: 12px; padding: 5mm 7mm; margin-bottom: 5mm;">
    <div style="font-family: 'Outfit', sans-serif; font-size: 14pt; font-weight: 700; color: white; margin-bottom: 1mm;">📚 Quick Reference: All Concepts at a Glance</div>
    <div style="font-size: 8.5pt; color: rgba(219,234,254,0.85);">Every concept from basic to advanced, with its role in the project.</div>
  </div>

  <table class="summary-table">
    <thead>
      <tr>
        <th>Concept</th>
        <th>Level</th>
        <th>Where Used</th>
        <th>Primary Role in Project</th>
      </tr>
    </thead>
    <tbody>
      <tr><td>GMAW / MIG Welding</td><td><span class="badge-basic">Basic</span></td><td>welding_simulation.py</td><td>Core physical process being modeled and controlled</td></tr>
      <tr><td>Torch Standoff Distance</td><td><span class="badge-basic">Basic</span></td><td>All modules</td><td>Critical 15mm arc gap; deviation triggers all correction</td></tr>
      <tr><td>Arc Voltage &amp; Current</td><td><span class="badge-basic">Basic</span></td><td>simulate_sensors()</td><td>Electrical proxy for standoff; key ML quality features</td></tr>
      <tr><td>Heat Conduction PDE</td><td><span class="badge-basic">Basic</span></td><td>thermo_model.py, physics.py</td><td>Mathematical ground truth for thermal field evolution</td></tr>
      <tr><td>Thermal Diffusivity α</td><td><span class="badge-basic">Basic</span></td><td>PROJECT_SPEC.md, pinn</td><td>Material property governing heat spread speed</td></tr>
      <tr><td>Gaussian Heat Source Q</td><td><span class="badge-basic">Basic</span></td><td>thermo_model.py</td><td>Moving bell-curve heat input from welding torch</td></tr>
      <tr><td>Thermal Expansion Strain</td><td><span class="badge-basic">Basic</span></td><td>thermo_model.py</td><td>Converts temperature rise to physical deformation</td></tr>
      <tr><td>Lateral Shift u_y</td><td><span class="badge-basic">Basic</span></td><td>get_workpiece_warping()</td><td>S-curve sideways seam movement (max 4.2mm)</td></tr>
      <tr><td>Vertical Buckling u_z</td><td><span class="badge-basic">Basic</span></td><td>get_workpiece_warping()</td><td>Arch-shaped upward bowing (max 2.5mm)</td></tr>
      <tr><td>Laser Distance Sensor</td><td><span class="badge-basic">Basic</span></td><td>simulate_sensors()</td><td>Measures standoff distance; primary Z-error source</td></tr>
      <tr><td>Computer Vision Camera</td><td><span class="badge-basic">Basic</span></td><td>simulate_cv_camera()</td><td>Detects Y-position of weld joint; suffers glare spikes</td></tr>
      <tr><td>MEMS Accelerometer</td><td><span class="badge-basic">Basic</span></td><td>simulate_sensors()</td><td>Measures vibration; penalizes weld quality score</td></tr>
      <tr><td>Sensor Fusion</td><td><span class="badge-basic">Basic</span></td><td>runner.py</td><td>Combines laser + CV + arc data for 3D error estimation</td></tr>
      <tr><td>Random Forest Classifier</td><td><span class="badge-basic">Basic</span></td><td>train_quality_model.py</td><td>Real-time weld quality &amp; anomaly status prediction</td></tr>
      <tr><td>Gradient Boosting</td><td><span class="badge-basic">Basic</span></td><td>train_quality_model.py</td><td>Sequential ensemble alternative for quality prediction</td></tr>
      <tr><td>Multi-Layer Perceptron</td><td><span class="badge-basic">Basic</span></td><td>ml/pinn_studio.py, pinn/model.py</td><td>Foundation architecture for the PINN model</td></tr>
      <tr><td>PDE Residual Loss</td><td><span class="badge-advanced">Advanced</span></td><td>pinn/loss.py</td><td>Enforces heat equation compliance at collocation points</td></tr>
      <tr><td>Initial Condition Loss</td><td><span class="badge-advanced">Advanced</span></td><td>pinn/loss.py</td><td>Enforces T(x,0) = 20°C everywhere</td></tr>
      <tr><td>Boundary Condition Loss</td><td><span class="badge-advanced">Advanced</span></td><td>pinn/loss.py</td><td>Enforces insulated edge conditions at x=0 and x=L</td></tr>
      <tr><td>Mechanical Consistency Loss</td><td><span class="badge-advanced">Advanced</span></td><td>pinn/loss.py</td><td>Constrains displacements to integrated thermal strain</td></tr>
      <tr><td>torch.autograd</td><td><span class="badge-advanced">Advanced</span></td><td>pinn/physics.py</td><td>Computes exact ∂T/∂t and ∂²T/∂x² for PDE residual</td></tr>
      <tr><td>Collocation Points</td><td><span class="badge-advanced">Advanced</span></td><td>pinn/train.py</td><td>Random mesh-free sampling points for PDE enforcement</td></tr>
      <tr><td>PID Adaptive Controller</td><td><span class="badge-advanced">Advanced</span></td><td>adaptive_controller.py</td><td>Real-time 20Hz torch position correction loop</td></tr>
      <tr><td>4-Color Trajectory Legend</td><td><span class="badge-advanced">Advanced</span></td><td>simulation/trajectory.py</td><td>Yellow/Red/Blue/Green seam visualization standards</td></tr>
      <tr><td>Digital Twin</td><td><span class="badge-advanced">Advanced</span></td><td>frontend/, backend/</td><td>Real-time web-based visualization &amp; monitoring system</td></tr>
      <tr><td>WebSocket Telemetry</td><td><span class="badge-advanced">Advanced</span></td><td>backend/app/api/</td><td>20Hz bidirectional data stream to web dashboard</td></tr>
    </tbody>
  </table>

  <div class="callout success" style="margin-top:4mm;">
    <span class="callout-emoji">🏆</span>
    <div class="callout-content">
      <div class="callout-title">System Achievement: AI Adaptive Correction Results</div>
      <div class="callout-text">Fixed-path baseline: Mean 3D tracking error ≈ 3.2mm, 60% CRITICAL defects. &nbsp;|&nbsp; AI Adaptive path: Mean 3D tracking error ≈ 0.18mm, &gt;85% OPTIMAL quality. The PINN-guided adaptive controller reduces positioning error by over <strong>94%</strong> compared to the unadapted fixed-path baseline.</div>
    </div>
  </div>

  <div style="text-align:center; margin-top:5mm; padding:3mm; background:#f8fafc; border-radius:8px; border: 1px solid #e2e8f0;">
    <div style="font-family:'Fira Code',monospace; font-size:7.5pt; color:#94a3b8;">
      AI-Based Adaptive Robotic Welding &amp; Quality Monitoring System &nbsp;·&nbsp; Complete Conceptual Reference Guide &nbsp;·&nbsp; 11 Chapters &nbsp;·&nbsp; 26 Core Concepts
    </div>
  </div>
</div>

</body>
</html>"""


def generate_html():
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(HTML_CONTENT)
    print(f"[OK] Written premium HTML: {HTML_PATH}")


def compile_pdf():
    if not os.path.exists(EDGE_PATH):
        print(f"[ERROR] Edge not found at {EDGE_PATH}")
        return False
    cmd = [
        EDGE_PATH,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--run-all-compositor-stages-before-draw",
        "--virtual-time-budget=12000",
        f"--print-to-pdf={PDF_PATH}",
        HTML_PATH
    ]
    print("[INFO] Compiling premium PDF via Edge Headless (allowing 12s virtual time for fonts/MathJax)...")
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    if os.path.exists(PDF_PATH) and os.path.getsize(PDF_PATH) > 50000:
        size = os.path.getsize(PDF_PATH) / 1024
        print(f"[OK] PDF created: {PDF_PATH} ({size:.1f} KB)")
        return True
    print(f"[ERROR] PDF generation failed. stderr: {res.stderr.decode('utf-8','ignore')[:300]}")
    return False


def verify_pdf():
    if not os.path.exists(PDF_PATH):
        return
    doc = fitz.open(PDF_PATH)
    print("=" * 60)
    print("  PDF VERIFICATION SUMMARY")
    print("=" * 60)
    print(f"  Total Pages : {len(doc)}")
    print(f"  File Size   : {os.path.getsize(PDF_PATH)/1024:.1f} KB")
    print(f"  Location    : {PDF_PATH}")
    print("=" * 60)


if __name__ == "__main__":
    generate_html()
    ok = compile_pdf()
    if ok:
        verify_pdf()
