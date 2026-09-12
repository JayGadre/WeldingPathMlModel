# Phase 1 Welding Simulation

## Project Purpose
This project is an analytical (non-FEA) simulation of the thermomechanical physics of welding. Its primary purpose is to generate a dataset that maps welding parameters and spatial coordinates to temperature fields and resulting thermal deformations over time. The generated dataset can be used to train machine learning models to predict welding outcomes.

## Installation
To install the required dependencies for this project, run the following command in your terminal:
```bash
pip install -r requirements.txt
```

## Running the Simulation
To generate the dataset, run the `main.py` script:
```bash
python main.py
```
This will start the simulation and generate a file named `welding_dataset.csv` in the project directory based on the configured number of samples.

## Running Tests
To verify that the simulation produces physically plausible results and to validate the dataset's structure, run the `verify.py` script:
```bash
python verify.py
```
This test runs a single sample simulation and checks that temperatures and deformations fall within realistic bounds, and that maxima occur near the weld line.

## Output Dataset
The simulation produces `welding_dataset.csv`, which contains spatial and temporal data points representing the state of the material during welding. The dataset includes:
- **Spatial Coordinates** (`x`, `y`, `z`) and **Time** (`t`).
- **Welding Parameters** such as welding speed, power, and heat input.
- **Physical States**, including the localized `temperature` in Celsius and the 3D deformation components (`u_x`, `u_y`, `u_z`).
- **Proximity Metrics** like `dist_to_weld` to help analyze effects relative to the heat source.
