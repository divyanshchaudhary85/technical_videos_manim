# Understanding Power-System State Estimation Using the IEEE 14-Bus System

A beginner-friendly educational document (Grade 12 → first-year college)
explaining what a power-system state estimator does, why grids need one, and
exactly how the mathematics works — built as a progressive learning journey
that ends with a full weighted-least-squares estimation run on the standard
IEEE 14-bus test system.

## Contents

| File | What it is |
|:--|:--|
| [`STATE_ESTIMATION_IEEE14.md`](STATE_ESTIMATION_IEEE14.md) | The document: fundamentals → purpose → math toolkit → WLS machinery → power-flow equations → three fully worked numerical examples → convergence & troubleshooting → observability, weights, bad-data detection → end-to-end walkthrough, pseudocode, practice questions, glossary, summary sheet. |
| [`compute_examples.py`](compute_examples.py) | Companion script that generates **every number** quoted in the worked examples: the 3-bus DC estimator, the 2-bus AC Gauss–Newton estimator (all iterations), and the IEEE 14-bus run (power flow "truth," 61-measurement WLS estimation, chi-square test, and a bad-data detection demo). |

## Reproducing the numbers

```bash
pip install numpy scipy
python3 compute_examples.py
```

The script uses the standard published IEEE 14-bus data (University of
Washington test case archive / MATPOWER `case14`); its power-flow solution
matches the published solution of that case. Measurements are synthesized
from that solution with fixed-seed Gaussian noise, so every run reproduces
the document's numbers exactly.
