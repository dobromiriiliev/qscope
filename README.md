# Q-Scope

Q-Scope identifies which link changed in a simulated four-qubit chain and estimates by how much. I built the Qiskit simulation and the Bayesian policy that picks each new measurement. Our team won the **Georgia Tech Quantum Hackathon**.

[**Replay the diagnosis**](https://dobromiriiliev.github.io/#project-qscope) · [Run locally](#quick-start) · [Benchmark results](#off-grid-validation) · [Team roles](TEAM.md)

[![Four qubits with a weakened link between qubits 2 and 3. After seven rounds, the drift estimate reaches −0.3497 against a hidden value of −0.35.](docs/visuals/diagnosis.svg)](assets/results/qscope_results.json)

In the [recorded simulation](assets/results/qscope_results.json), Q-Scope located the change between qubits 2 and 3 in two rounds. By round seven, it estimated a drift of **−0.3497** against the hidden value of **−0.35**.

## How the next measurement is chosen

| Step | What the code does |
| --- | --- |
| [Predict outcomes](src/qscope/predictor.py) | Simulate 98 experiments for each of 60 possible faults. An experiment specifies an initial state, an evolution time and an observable. |
| [Locate the fault](src/qscope/inference.py) | Use [128 simulated shots](src/qscope/backend.py) to update the fault probabilities with Bayes’ rule. Repeat until one link reaches 90% probability. |
| [Estimate the drift](src/qscope/policies.py) | Choose measurements that narrow the range of plausible changes on that link. |

The [diagnosis engine](src/qscope/diagnosis.py) stops at 98% location probability and a 90% credible interval at most 0.05 wide, or after 15 rounds. The [algorithm notes](docs/ALGORITHM.md) explain how the policy ranks experiments.

<details>
<summary>Model and inference equations</summary>

## Model

The nominal Hamiltonian is

```text
H0 = sum_i J_i Z_i Z_(i+1) + sum_i h_i X_i
```

with

```text
J01 = J12 = J23 = 1.00
h0 = h1 = h2 = h3 = 0.50
```

A candidate drift model is

```text
H(r, delta) = H0 + delta P_r
```

where `r` is one of `ZZ_01`, `ZZ_12`, or `ZZ_23`. The default demonstration hides a drift at `ZZ_23` with `delta = -0.35`, so the true `J23` value is `0.65`.

The hypothesis grid contains 20 nonzero drift values per location from `-0.50` through `+0.50` in increments of `0.05`, giving 60 candidate Hamiltonians.

## Adaptive policy

Each experiment is a tuple

```text
e = (initial state, evolution time, observable)
```

from two initial states, seven evolution times, and seven observables. That produces 98 candidate experiments.

For each hypothesis and experiment, Qiskit predicts

```text
p(+1 | h, e) = (1 + <M>_(h,e)) / 2.
```

Each selected experiment is sampled with 128 shots. The observed `+1` count is modeled with a binomial likelihood and used to update the posterior in log space.

During `LOCALIZE`, Q-Scope maximizes expected information gain over the three fault locations. When the leading location reaches 90% posterior probability, the policy switches to `CALIBRATE` and maximizes expected information gain over drift magnitude at that location.

The default run stops when the location posterior reaches 98% and the 90% credible interval for drift is no wider than `0.05`, or after 15 rounds.

See [`docs/ALGORITHM.md`](docs/ALGORITHM.md) for the full derivation.

</details>

## Quick start

Use Python 3.11 through 3.13. The simulator runs locally without cloud credentials.

```bash
git clone https://github.com/dobromiriiliev/qscope.git
cd qscope
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
qscope inspect --config configs/mvp.json
qscope demo --config configs/mvp.json
```

The demo prints the inferred link, drift estimate and measurement history. Run `qscope benchmark --config configs/mvp.json --trials 2` to compare policies or `python -m pytest` to run the tests.

## Off-grid validation

The inference grid has steps of 0.05. We tested drifts of ±0.275, halfway between grid points, on each of the three links with two seeds per case. All policies used the same experiment bank, shot count, stopping rule and round budget.

A success requires meeting the stopping target, finding the right link and estimating the drift within 0.075. Each cell reports **successes out of 12** and **mean absolute drift error**.

| Run | Q-Scope | Fixed | Random |
| --- | --- | --- | --- |
| [Reference rerun](assets/results/qollab_reference.json) | 12/12, 0.01937 | 2/12, 0.11070 | 0/12, 0.05194 |
| [Archived figures and data](assets/results/qscope_results.json) | 11/12, 0.02530 | 2/12, 0.11070 | 0/12, 0.05194 |

The [Qollab submission](docs/QOLLAB_PROJECT_PAGE.md) uses the reference rerun. The [dashboard](assets/results/qscope_dashboard.png) shows the archived run. The reason for the one-case difference remains unresolved. To check the reference numbers, follow the [validation instructions](docs/VALIDATION.md#reproduce-the-reference-run) and run `python scripts/check_qollab.py`.

<details>
<summary>Diagnostic plots and explanatory animations</summary>

[Measurement](assets/results/qscope_measurement.png) · [Protocol](assets/results/qscope_protocol.png) · [Off-grid comparison](assets/results/qscope_offgrid_benchmark.png)

![Archived diagnostic dashboard with the hidden parameter, inferred location and measurement history.](assets/results/qscope_dashboard.png)

These Manim clips illustrate the method. The posterior examples use schematic values.

- [Hamiltonian drift](assets/animations/HamiltonianDrift.mp4)
- [Bayesian posterior update](assets/animations/BayesianPosterior.mp4)
- [Expected information gain](assets/animations/ExpectedInformationGain.mp4)
- [LOCALIZE to CALIBRATE](assets/animations/LocalizeCalibrate.mp4)

[Guide to the figures](docs/VISUALIZATIONS.md)

</details>

## Qollab

The [standalone entry point](main.py) uses Qiskit, NumPy, SciPy and Matplotlib. Run `python -c "import main; main.main()"` to write `qscope_results.json` and the dashboard, protocol, measurement and benchmark PNGs in the current directory. The [notebook](notebooks/qollab_demo.ipynb) and [package](src/qscope) offer two other ways to explore the model.

## Scope and team

We tested one drifting nearest-neighbor coupling in a simulated four-qubit Ising chain. Multiple faults, larger systems and physical hardware remain untested. The [research notes](docs/RESEARCH_NOTES.md) explain the connection to the Hafezi Group’s work on Meta Hamiltonian Learning.

I implemented the simulation, Bayesian updates and experiment selection, then integrated the system. Christian developed the physics model. Alex built the benchmarks and plots. Qollab and IonQ supported our work.

[Team](TEAM.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE) · [Dobromir Iliev](https://github.com/dobromiriiliev)

<!-- dobi-readme:v2 7f055206ca4c38a1347c21c7e26fe0b9b9a795b0 7b9edb4e38b889efa62e97c9c700adc7145005d0ae9943e13a02fa2687ead288 -->

## Feature walkthrough

I hid a change of −0.35 in the coupling between qubits 2 and 3. How close could Q-Scope get in seven experiments?

[Saved run](assets/results/qscope_results.json) · [Experiment runner](src/qscope/cli.py) · [Portfolio](https://dobromiriiliev.github.io/)

[![The estimate starts near zero, passes the simulated value of −0.35 in round three, then settles at −0.3497 by round seven.](docs/visuals/feature-guide.svg)](assets/results/qscope_results.json)

The dashed line marks the value I put into the simulation. The gold point is the last estimate, about 0.0003 away.

### How it works

**Find the link** · The first two rounds narrow down which coupling changed. The second estimate lands near −0.301.

**Measure the change** · Calibration starts in round three. The estimate goes as far as −0.386 in round four before settling near the simulated value.

<!-- /dobi-readme -->
