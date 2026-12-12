# Loss and parameter study of an industrial PERC solar cell with Quokka 3

Simulation study of a p-type silicon PERC solar cell in **Quokka 3** (restricted free version 2.4.6). The study varies bulk lifetime, wafer thickness and rear contact pitch, and quantifies which recombination and resistive loss limits the cell most.

**Author:** Prathamesh Bhagwat, M.Sc. Sustainable Systems Engineering, University of Freiburg
**Date:** December 2026

## Key results

| Baseline cell | Value |
|---|---|
| Open-circuit voltage Voc | 650.9 mV |
| Short-circuit current density Jsc | 39.67 mA/cm² |
| Fill factor FF | 79.1 % |
| Efficiency | 20.42 % |

- **Front-surface recombination is the largest single loss.** Removing the front J0 raises the efficiency by 0.78 % absolute (Voc +25.1 mV), more than series resistance (+0.36), rear contact recombination (+0.35) or bulk recombination (+0.26).
- **Bulk lifetime has strongly diminishing returns.** Going from 37 µs to 371 µs gains 1.35 % absolute; going from 371 µs to 3710 µs gains only a further 0.24 %.
- **Thinner wafers cost little.** Reducing the thickness from 180 µm to 140 µm lowers the efficiency by only 0.06 % absolute. Efficiency is flat between 220 and 260 µm.
- **The rear contact pitch has a broad optimum.** Voc rises with the pitch while the fill factor falls. The efficiency is highest at 850 µm (20.42 %) and almost equal at 1000 µm (20.41 %).

## Method

- **Cell model:** PERC unit cell with localised rear contacts, from A. Fell et al., "Input parameters for the simulation of silicon solar cells in 2014", IEEE Journal of Photovoltaics (2015). The original input file is © Andreas Fell and is not redistributed here.
- **Simulation:** Quokka 3 core version 2.4.6 (restricted free version), light JV curve under AM1.5G, 100 mW/cm², 25 °C, coarse voltage step size.
- **Baseline parameters (from the input file):** wafer thickness 180 µm, resistivity 2 Ωcm (p-type), SRH lifetimes τn = 371 µs and τp = 3710 µs, rear contact pitch 850 µm and width 120 µm, front finger pitch 1700 µm, external series resistance 0.252 Ωcm².
- **Procedure:** one parameter is changed at a time while all others stay at the baseline. Each run's Quokka log is parsed with Python and collected in `results/results.csv`.
- **18 distinct simulations:** the baseline, 4 lifetime, 4 thickness, 4 rear pitch and 5 loss runs. The baseline run is the same as the 371 µs, 180 µm and 850 µm points of the sweeps, so they are shown as one result.

### Parameters changed

| Study | Input parameter | Values |
|---|---|---|
| Bulk lifetime | `Bulk.Electrical.Recombination.SRH(1).taun`, `taup` | τn = 37, 100, 371, 1000, 3710 µs, with τp = 10 × τn |
| Wafer thickness | `CellThickness` | 100, 140, 180, 220, 260 µm |
| Rear contact pitch | `RearContactPitch` | 400, 600, 700, 850, 1000 µm (width fixed at 120 µm) |

### Loss analysis runs

Each loss is removed on its own and the efficiency gain over the baseline is calculated.

| Run | Change |
|---|---|
| `no_front_J0` | Both front-surface J0 values set to 1e-17 A/cm² |
| `no_series_resistance` | External series resistance set to 0 |
| `no_rear_contact_J0` | J0 of the contacted rear surface set to 1e-17 A/cm² |
| `no_bulk_recombination` | τn = 100000 µs, τp = 1000000 µs |
| `no_rear_passivation_J0` | J0 of the passivated rear surface set to 1e-17 A/cm² |

## Results

### Loss analysis

![Loss analysis](plots/loss_analysis.png)

| Removed loss | Efficiency (%) | Gain (% abs.) | Voc (mV) | FF (%) |
|---|---|---|---|---|
| Baseline | 20.42 | | 650.9 | 79.10 |
| Front J0 | 21.20 | +0.78 | 676.0 | 79.07 |
| Series resistance | 20.78 | +0.36 | 650.9 | 80.49 |
| Rear contact J0 | 20.77 | +0.35 | 661.8 | 78.84 |
| Bulk recombination | 20.68 | +0.26 | 653.2 | 79.64 |
| Rear passivation J0 | 20.46 | +0.04 | 651.8 | 79.11 |

Front J0 and rear contact J0 act on Voc, series resistance acts on the fill factor. The rear passivation is already good, so removing its recombination gains almost nothing.

### Bulk lifetime

![Lifetime sweep](plots/sweep_lifetime.png)

| τn (µs) | Efficiency (%) | Voc (mV) | Jsc (mA/cm²) | FF (%) |
|---|---|---|---|---|
| 37 | 19.07 | 631.6 | 38.91 | 77.60 |
| 100 | 19.88 | 644.8 | 39.43 | 78.22 |
| 371 (baseline) | 20.42 | 650.9 | 39.67 | 79.10 |
| 1000 | 20.58 | 652.4 | 39.72 | 79.43 |
| 3710 | 20.66 | 653.0 | 39.75 | 79.58 |

Efficiency and Voc rise with the lifetime and then flatten, because surface and contact recombination take over from the bulk as the dominant mechanism. The baseline is already close to this plateau.

### Wafer thickness

![Thickness sweep](plots/sweep_thickness.png)

| Thickness (µm) | Efficiency (%) | Voc (mV) | Jsc (mA/cm²) | FF (%) | Jgen (mA/cm²) |
|---|---|---|---|---|---|
| 100 | 20.23 | 651.1 | 39.15 | 79.37 | 39.58 |
| 140 | 20.36 | 651.1 | 39.47 | 79.24 | 39.95 |
| 180 (baseline) | 20.42 | 650.9 | 39.67 | 79.10 | 40.20 |
| 220 | 20.45 | 650.7 | 39.80 | 78.97 | 40.39 |
| 260 | 20.45 | 650.3 | 39.88 | 78.86 | 40.54 |

The generated current (Jgen) grows with thickness, so the optical model responds to the wafer thickness. Thicker wafers absorb more light (higher Jsc) but lose a little Voc and fill factor, which is consistent with more bulk recombination and a longer current path. The two effects roughly cancel above 220 µm.

### Rear contact pitch

![Rear pitch sweep](plots/sweep_rear_pitch.png)

| Pitch (µm) | Efficiency (%) | Voc (mV) | Jsc (mA/cm²) | FF (%) |
|---|---|---|---|---|
| 400 | 20.18 | 643.9 | 39.48 | 79.39 |
| 600 | 20.35 | 648.3 | 39.59 | 79.27 |
| 700 | 20.38 | 649.6 | 39.63 | 79.19 |
| 850 (baseline) | 20.42 | 650.9 | 39.67 | 79.10 |
| 1000 | 20.41 | 652.3 | 39.68 | 78.85 |

A larger pitch means a smaller metal contact fraction and less contact recombination (higher Voc and Jsc), but the current has to travel farther to a contact (lower fill factor). The result is a broad optimum around 850 to 1000 µm. The 0.01 % difference between these two points is too small to separate them.

## Limitations

- **Simulation only.** No results are validated with measurements.
- **Mesh differs between runs.** Quokka generates the mesh automatically. The baseline-type geometries use 266 to 304 elements, but the rear pitch runs at 400, 600, 700 and 1000 µm use 1680 to 2512 elements. Part of the difference between the baseline (850 µm) and the other pitch values could therefore be a numerical effect. The smooth, monotonic trends suggest it is small, but I have not tested it.
- **Rear pitch range.** The pitches 1200 µm and 1600 µm could not be simulated in the restricted free version of Quokka, so the optimum above 1000 µm is not covered.
- **Series resistance run is partial.** It removes only the external series resistance (0.252 Ωcm²). The remaining resistive losses from contacts, emitter, metal and bulk stay in the model (the reported RsLoss falls from 0.841 to 0.590 Ωcm²).
- **Bulk run keeps intrinsic recombination.** Only the SRH lifetime is made very large.
- **One-at-a-time changes.** Interactions between parameters, for example thickness and lifetime together, are not studied.
- **Fixed optics for the pitch and lifetime runs.** The optical model uses the published parameters of the commercial cell.
- **Single cell design** with a coarse voltage step size, not an optimised cell.

## Reproducing the analysis

Requirements: Python 3 with `pandas` and `matplotlib` (`pip install -r requirements.txt`).

The Quokka logs of all runs are in `logs/`. To regenerate the table, the summary and the plots from them:

```
python quokka_study.py
```

To recreate the input files for the simulations from your own copy of the baseline cell file (saved as `baseline.txt` next to the script):

```
python quokka_study.py prepare
```

The files appear in `inputs/`. Run each one in Quokka, save its output as `logs/<name>.log` or `logs/<name>_results.log`, and run the analysis command again.

## Repository structure

```
README.md
quokka_study.py        input file generator and analysis script
requirements.txt
logs/                  Quokka output logs of all runs
results/results.csv    all results in one table
results/summary.txt    baseline, loss ranking and sweep ranges
plots/                 figures used above
```

## References

- A. Fell et al., "Input parameters for the simulation of silicon solar cells in 2014", IEEE Journal of Photovoltaics, 2015.
- Quokka 3 simulation software by Andreas Fell (restricted free version 2.4.6).
