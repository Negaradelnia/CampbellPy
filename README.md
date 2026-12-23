# CampbellPy — Rotating Machinery Resonance Analyzer

#### Video Demo: https://youtu.be/o9WVnsw2eSQ

#### Description:

CampbellPy is a Python application designed to visualize the vibration characteristics of rotating machinery and identify potential resonance conditions. It generates Campbell diagrams from rotational-speed-dependent modal-frequency data and compares the natural-frequency curves with engine-order excitation frequencies.

The project was developed as the final project for Harvard's CS50 Introduction to Programming with Python. It connects programming concepts such as functions, file handling, input validation, exceptions, and automated testing with mechanical engineering applications.

Campbell diagrams are commonly used to examine the vibration behavior of rotating components, including turbine blades and rotors. They show how natural frequencies vary with rotational speed and where those frequencies may coincide with periodic excitation frequencies.

## Features

The application provides the following functionality:

1. Imports rotational speeds and modal frequencies from CSV files.
2. Supports multiple modal-frequency branches.
3. Accepts a user-defined list of positive integer engine orders.
4. Calculates excitation frequencies for each engine order.
5. Generates Campbell diagrams showing modal and excitation curves.
6. Detects potential resonance crossings using piecewise-linear interpolation.
7. Marks detected crossings on the diagram.
8. Exports a resonance summary to a CSV file.
9. Validates input data and reports common errors.

## Project Files

**project.py**

Contains the main application and its helper functions.

- `main()` controls the program and communicates with the user.
- `calculate_eo_frequency()` calculates an excitation frequency from rotational speed and engine order.
- `read_modal_data()` imports and validates a CSV dataset.
- `parse_engine_orders()` converts comma-separated engine orders into a list of integers.
- `find_resonances()` detects intersections between modal and excitation curves.
- `plot_campbell()` generates and saves the diagram.
- `save_resonances()` exports the detected crossings to a CSV file.

**test_project.py**

Contains automated unit tests written using pytest. The tests verify calculations, input validation, CSV processing, resonance detection, and the creation of output files.

**modal_data.csv**

Contains a small example dataset with rotational speeds and three modal-frequency branches. These frequencies are synthetic and provided for software demonstration.

**requirements.txt**

Lists the external Python libraries required to run and test the project.

**outputs/**

Contains the generated Campbell diagram and resonance summary after the program runs.

## Installation

The project requires Python 3 and the packages listed in `requirements.txt`.

Install the dependencies by running:

```bash
python -m pip install -r requirements.txt
```

## Usage

Place the input CSV file in the project directory, or provide its path relative to the current working directory.

Run:

```bash
python project.py
```

Enter the CSV filename when prompted:

```text
Enter CSV filename: modal_data.csv
```

Then enter the engine orders:

```text
Engine orders (e.g. 2,4,6): 2,4,6
```

The program generates two files:

```text
outputs/campbell_diagram.png
outputs/resonance_summary.csv
```

## Input CSV Format

The expected CSV format has one column named `RPM` and one or more modal-frequency columns beginning with `Mode_`.

Example:

```csv
RPM,Mode_1,Mode_2,Mode_3
0,200,390,610
1000,210,400,625
2000,220,420,650
3000,240,450,685
```

Rotational speeds must be non-negative and strictly increasing. Modal frequencies must be non-negative finite numbers. All modal-frequency values must be expressed in hertz.

Each mode column is assumed to represent the same modal branch across all rotational speeds.

## Mathematical Method

An engine-order excitation frequency is calculated as:

\[
f_{\mathrm{EO}}=\frac{\mathrm{EO}\times\mathrm{RPM}}{60}
\]

where EO is the engine order and RPM is the rotational speed in revolutions per minute.

Potential resonance conditions are identified when an excitation frequency coincides with a natural frequency.

The program calculates the difference between the modal frequency and the excitation frequency at each sampled rotational speed.

When the difference changes sign between two neighboring samples, the program estimates the crossing location using linear interpolation:

\[
R_c=R_1-D_1\frac{R_2-R_1}{D_2-D_1}
\]

where \(D_1\) and \(D_2\) are the frequency differences at consecutive speeds.

Exact crossings at sampled speeds are also detected.

## Design Decisions

The application uses a dictionary to store modal-frequency branches. This enables it to accommodate different numbers of modes without hardcoding individual mode names.

CSV was selected as the input and output format because it is simple, readable, and compatible with numerical simulation workflows.

Matplotlib was selected for creating plots because it supports scientific visualization and export to image files.

Resonance detection uses piecewise-linear interpolation rather than a more advanced interpolation algorithm. This method is straightforward to implement, explain, and test, and it provides estimated crossing locations for sufficiently sampled curves.

Calculations, file processing, and plotting are implemented as separate functions to improve readability and testability.

## Limitations

CampbellPy identifies frequency coincidences, which indicate potential resonance conditions. It does not calculate forced-response amplitudes or guarantee that a significant vibration response will occur.

Its current implementation does not evaluate damping, excitation amplitude, modal participation, nodal-diameter compatibility, or mode-shape tracking.

The input data must already contain speed-dependent modal frequencies. The software does not perform finite-element analysis and does not automatically account for centrifugal stiffening or prestress.

The crossing detector uses linear interpolation between neighboring samples. Consequently, it may miss multiple crossings or tangential contacts occurring between sampled points.

## Testing

The project includes pytest tests for numerical calculations, engine-order parsing, CSV validation, resonance-crossing detection, CSV export, and plot generation.

Run the tests using:

```bash
pytest test_project.py
```

## Possible Future Improvements

Future development could include importing Abaqus output data, automatically tracking modal branches, displaying nodal-diameter information, highlighting resonance margins, and incorporating surrogate models for predicting speed-dependent natural frequencies.

These additions could make the program suitable for more advanced rotating-machinery vibration studies.
