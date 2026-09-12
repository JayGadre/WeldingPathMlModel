"""
Main entry point for the welding simulation and dataset generation.

Usage:
    python main.py                 # Generate full dataset (NUM_SAMPLES scenarios)
    python main.py --verify-row    # Generate and print a single verification row
"""
import sys
import os

# Ensure the phase_1 directory is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dataset import generate_dataset, generate_verification_row
from config import NUM_SAMPLES, OUTPUT_CSV


def print_verification_row():
    """
    Generate a single data point near the welding arc and print
    every column value for human inspection.
    """
    print("=" * 72)
    print("  SINGLE-ROW VERIFICATION")
    print("  Point: plate centre, 2 mm from weld line, top surface,")
    print("         at the moment the arc passes overhead.")
    print("=" * 72)

    df = generate_verification_row()

    # Print each column vertically for easy reading
    print(f"\n{'Column':<30}  {'Value':>20}  {'Unit'}")
    print("-" * 72)
    units = {
        "sample_id": "-", "x": "m", "y": "m", "z": "m", "t": "s",
        "voltage": "V", "current": "A", "efficiency": "-",
        "weld_speed": "m/s", "power": "W", "heat_input": "J/m",
        "material": "-",
        "thermal_conductivity": "W/(m·K)", "specific_heat": "J/(kg·K)",
        "density": "kg/m³", "youngs_modulus": "Pa",
        "thermal_expansion_coeff": "1/K",
        "plate_length": "m", "plate_width": "m", "plate_thickness": "m",
        "weld_x_position": "m", "dist_to_weld": "m", "dist_to_arc": "m",
        "temperature": "°C",
        "thermal_strain": "-", "stress_approx": "MPa",
        "u_x": "mm", "u_y": "mm", "u_z": "mm",
        "displacement_magnitude": "mm",
        "temperature_obs": "°C",
        "u_x_obs": "mm", "u_y_obs": "mm", "u_z_obs": "mm",
        "is_boundary": "flag", "is_clamped": "flag",
    }

    row = df.iloc[0]
    for col in df.columns:
        val = row[col]
        unit = units.get(col, "")
        if isinstance(val, float):
            print(f"  {col:<28}  {val:>20.6f}  {unit}")
        else:
            print(f"  {col:<28}  {str(val):>20}  {unit}")

    print("-" * 72)
    print(f"  Total columns: {len(df.columns)}")

    # Save to CSV too
    out = "verification_row.csv"
    df.to_csv(out, index=False)
    print(f"  Saved to: {out}\n")

    return df


def run_full_pipeline():
    """
    Generate the full multi-sample dataset and print summary statistics.
    """
    print(f"Starting simulation with {NUM_SAMPLES} sample(s) ...")
    df = generate_dataset(NUM_SAMPLES, OUTPUT_CSV)

    print(f"\nDataset saved to: {OUTPUT_CSV}")
    print(f"Total rows:    {len(df):,}")
    print(f"Total columns: {len(df.columns)}")
    print(f"\nColumns: {', '.join(df.columns)}")
    print(f"\nKey ranges:")
    print(f"  Temperature:  {df['temperature'].min():.2f} to "
          f"{df['temperature'].max():.2f} °C")
    print(f"  u_x:          {df['u_x'].min():.4f} to "
          f"{df['u_x'].max():.4f} mm")
    print(f"  u_y:          {df['u_y'].min():.4f} to "
          f"{df['u_y'].max():.4f} mm")
    print(f"  u_z:          {df['u_z'].min():.4f} to "
          f"{df['u_z'].max():.4f} mm")
    print(f"  Max |u|:      {df['displacement_magnitude'].max():.4f} mm")
    print(f"  Stress:       {df['stress_approx'].min():.2f} to "
          f"{df['stress_approx'].max():.2f} MPa")


def main():
    """
    Main dispatch — runs verification row if --verify-row flag is
    passed, otherwise generates the full dataset.
    """
    if "--verify-row" in sys.argv:
        print_verification_row()
    else:
        run_full_pipeline()


if __name__ == "__main__":
    main()
