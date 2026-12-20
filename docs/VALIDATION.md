# Validation

The validation benchmark is designed to avoid an exact grid lookup.

## Held-out drift values

The inference grid uses `0.05` increments, while the benchmark hides

```text
delta_true in {-0.275, +0.275}.
```

Each value lies exactly halfway between adjacent grid points. The benchmark crosses those two drift values with the three candidate locations `ZZ_01`, `ZZ_12`, and `ZZ_23`.

The single-file Qollab benchmark uses two paired seeds, producing 12 cases per policy.

## Policies

- **Q-Scope:** hierarchical expected information gain.
- **Random:** random selection from the same experiment bank.
- **Fixed:** a predetermined schedule from the same experiment bank.

All policies receive the same shots per round, experiment bank, hypothesis grid, stopping rule, and 15-round budget.

## Success definition

A case is successful only if

```text
stopping target reached
and inferred location == true location
and |delta_hat - delta_true| <= 0.075.
```

The benchmark also reports mean absolute drift error and 90% credible-interval coverage.

## Recorded results

The single-file benchmark in [main.py](../main.py) uses seeds `101` and `202` with a scenario offset of `1000 × scenario_id`. Each round uses 128 simulated shots. The following counts and mean absolute drift errors (MAE) refer to these 12 trials per policy.

| Policy | Reference successes | Reference MAE | Archive successes | Archive MAE |
| --- | ---: | ---: | ---: | ---: |
| Adaptive | 12/12 | 0.01936915 | 11/12 | 0.02530456 |
| Fixed | 2/12 | 0.11069655 | 2/12 | 0.11069655 |
| Random | 0/12 | 0.05193775 | 0/12 | 0.05193775 |

The [reference JSON](../assets/results/qollab_reference.json) is the output of two matching local runs of the single-file demo at commit `92922b21e55acf921de0c2ea0298be26703a5d3e`. The resulting counts and rounded errors agree with the [Qollab project page](QOLLAB_PROJECT_PAGE.md). In this run the adaptive policy reduced MAE by 82.50% relative to the fixed schedule, using `100 × (1 − adaptive_MAE / fixed_MAE)` on the unrounded errors.

The [archived JSON](../assets/results/qscope_results.json) and [benchmark chart](../assets/results/qscope_offgrid_benchmark.png) record a separate result. Its adaptive success rate rounds to 92%. The archive lacks the original environment and individual trial traces, so the cause of the discrepancy is unresolved. These figures describe small simulated benchmarks and do not establish hardware performance.

## Reproduce the reference run

Both reference runs used CPython 3.12.14 on x86-64 Linux. Start in the repository root. The following commands install the core library versions used in those runs.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install qiskit==2.5.2 numpy==2.3.5 scipy==1.17.0 matplotlib==3.10.8
python scripts/check_qollab.py
```

The checker runs [scripts/run_qollab.py](../scripts/run_qollab.py) in a temporary directory with Matplotlib's Agg backend and a single thread for OpenMP, OpenBLAS and MKL. It compares the scenario metadata, trial counts, success rates and mean errors for all three policies. The absolute tolerance for mean errors is `1e-9`. The checker exits with status 0 for a match, 1 for a difference and 2 for a run or input error. The demo's own `Validation: PASS` checks the single hidden system separately from the off-grid benchmark.

To check an existing output without running the simulator, pass a path to a JSON file. Checking the archive will report the two adaptive differences and return status 1.

```bash
python scripts/check_qollab.py --results assets/results/qollab_reference.json
python scripts/check_qollab.py --results assets/results/qscope_results.json
```

Use `python scripts/run_qollab.py` from the repository root to generate plots and JSON in the current directory. The `qscope benchmark` command exercises the separate package implementation and uses a different seed schedule.
