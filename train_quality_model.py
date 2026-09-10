#!/usr/bin/env python3
"""
AI-BASED ADAPTIVE ROBOTIC WELDING & QUALITY MONITORING SYSTEM
=============================================================
Machine Learning Weld Quality & Anomaly Predictor
Trains Random Forest and Gradient Boosting classifiers on extracted telemetry data.
"""

import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix

def train_weld_quality_model(csv_path="welding_telemetry_data.csv"):
    if not os.path.exists(csv_path):
        print(f"[ERROR] Telemetry CSV dataset file not found at {csv_path}. Run welding_simulation.py first.")
        return

    print("=" * 72)
    print("      TRAINING AI WELD QUALITY PREDICTION & ANOMALY MODEL")
    print("=" * 72)
    
    # 1. Load Telemetry Data
    df = pd.read_csv(csv_path)
    print(f"[INFO] Loaded telemetry dataset: {len(df)} rows from {csv_path}")
    
    # 2. Define Features & Target Label
    features = [
        'path_error_y_mm', 'path_error_z_mm', 'path_error_3d_mm',
        'laser_distance_mm', 'weld_temp_celsius', 'vibration_g',
        'arc_voltage_v', 'arc_current_a', 'cv_glare_flag',
        'ai_correction_active'
    ]
    target = 'quality_status'
    
    X = df[features]
    y = df[target]
    
    # 3. Train / Test Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    
    # 4. Train Random Forest Classifier
    rf_model = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42)
    rf_model.fit(X_train, y_train)
    y_pred_rf = rf_model.predict(X_test)
    acc_rf = accuracy_score(y_test, y_pred_rf)
    
    # 5. Train Gradient Boosting Classifier
    gb_model = GradientBoostingClassifier(n_estimators=100, max_depth=4, random_state=42)
    gb_model.fit(X_train, y_train)
    y_pred_gb = gb_model.predict(X_test)
    acc_gb = accuracy_score(y_test, y_pred_gb)
    
    print(f"\n[RESULTS] Model Accuracy Comparison:")
    print(f"  - Random Forest Classifier Accuracy:      {acc_rf * 100:.2f}%")
    print(f"  - Gradient Boosting Classifier Accuracy: {acc_gb * 100:.2f}%")
    
    print("\n" + "-" * 72)
    print("           RANDOM FOREST DETAILED CLASSIFICATION REPORT")
    print("-" * 72)
    print(classification_report(y_test, y_pred_rf))
    
    # 6. Feature Importances
    importances = rf_model.feature_importances_
    feat_imp = pd.Series(importances, index=features).sort_values(ascending=False)
    
    print("\n" + "-" * 72)
    print("                 AI MODEL FEATURE IMPORTANCE SCORES")
    print("-" * 72)
    for feat, imp in feat_imp.items():
        bar = "#" * int(imp * 40)
        print(f"  {feat:<24} | {imp * 100:5.2f}% {bar}")
    print("-" * 72)
    
    return rf_model, gb_model

if __name__ == '__main__':
    train_weld_quality_model()
