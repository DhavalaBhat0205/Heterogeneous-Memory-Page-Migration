# Cost-aware page migration in heterogeneous memory
ECSE 6320 Advanced Computer Systems | Track B, Topic 3 | Dhavala Bhat

This project evaluates when migrating pages between a limited fast DRAM tier and a larger slow CXL-like memory tier repays its copying cost. It uses a serial, trace-driven analytical simulator, not gem5 or measured CXL hardware.

## Reproduce
Python 3.10+ is recommended. From the repository root:

```bash
python -m pip install -r requirements.txt
python run_all.py
```

Alternatively run `python -m unittest discover -s tests -v`, `python -m scripts.run_experiments`, and `python -m scripts.generate_plots` separately. The script regenerates traces, all CSV results and figures deterministically for the specified seeds; no external dataset is needed. Report and slides are snapshots of the included default configuration; if you change it, regenerate/review them separately.

## Model
256 logical pages, initially pages 0–31 local (default), with all others remote. A demand reference completes in 100 ns locally or 300 ns remotely. Every 512 accesses, dynamic policies may swap hot remote pages with cold local pages. All demand and migration times are serialized; each swap copies two pages and costs `2 * (fixed_ns + page_bytes / bandwidth_GBs)` ns. Decimal GB/s equals bytes/ns. Default 4 KiB, 8 GB/s, 200 ns per transfer overhead gives 1424 ns per swap. Migration batches are charged to the last demand of the epoch. No migration after the final reference. Total time is memory-service time, not full application runtime.

Policies: **static** never moves; **count** pairs hottest remote and coldest local pages with positive recent count differences; **adaptive** additionally requires a count gap of at least 4, estimated two-epoch savings at least 1.25 times swap cost, and a two-epoch cooldown for both pages. Only past references inform decisions. The heuristic does not know phase boundaries.

## Workloads and evaluation
Each of 3 seeds generates 32,768 page references for each workload, with 90% probability of a reference to one of 24 hot pages. Stable stays in one hot set; phase rotates among four disjoint sets every 8192 references; rapid rotates every 512. Hot sets start remote for every tested local capacity, intentionally modeling initial misplacement, which favors migration compared with an optimally placed static baseline. Sweeps hold all other settings constant. Page-size sweep holds logical page trace and number of local pages fixed, isolating copy cost, not modeling changes in application footprint or TLB behavior. All 351 runs include 3 policies, 3 workloads, 3 seeds and 13 configurations.

## Results
Default mean modeled time (ms), averaged over seeds:

| workload | static | count | adaptive |
|---|---:|---:|---:|
| stable | 9.741 | 4.647 | 4.038 |
| phase | 9.741 | 5.004 | 4.412 |
| rapid | 9.741 | 12.084 | 11.186 |

![Modeled time](results/plots/time.png)

Adaptive migration helps in stable and longer phases but fails on rapid phase changes. It avoids many unnecessary cold-page swaps compared with count. Large pages can make migration prohibitively expensive. See the report for full sensitivity results and limitations.

## Files
- `src/`: workload generator and simulator with all policies.
- `configs/experiment.json`: complete experiment parameters.
- `tests/`: eight deterministic unit tests.
- `scripts/`: experimental runner and plotting code.
- `data/traces/`: generated raw page-reference traces, indexed by seed/workload.
- `results/raw_runs.csv`: one row per run, including parameters and metrics.
- `results/default_epochs.csv`: epoch-level default measurements.
- `results/latency_histograms.csv`: exact demand latency histograms for every run.
- `results/summary.csv`: grouped means and sample standard deviations across three seeds.
- `results/plots/`: generated figures (error bars: sample standard deviation, not confidence intervals).
- `docs/Final_Report.pdf`: final report, exported from the supplied Word document.
- `docs/Final_Report.docx`: editable final report (the supplied Word document, unchanged).
- `docs/`: also includes the project proposal, presentation, AI-use disclosure and validation walkthrough.

## Metric conventions and limitations
Throughput = accesses / modeled memory time, expressed in millions of accesses per second. A swap is one promotion plus one demotion (two page moves). Copy bytes count transferred page payloads, not every DRAM read/write transaction. p95/p99 are nearest-rank demand latency including blocking migration on the epoch boundary; rare batches can be invisible at p99, so maximum latency is also included. No queues, caches, memory-level parallelism, dirty-page differences, OS/TLB overhead, real CXL traffic or actual benchmark data are modeled. The 3-seed variation reflects synthetic randomness only. See `docs/AI_Usage.md` and review all content before submitting.

Optional document rebuild: `python -m scripts.build_report` regenerates the proposal PDF and writes the original programmatic report to `docs/Generated_Report_Draft.pdf`, without overwriting the final report. To update the final report, edit `docs/Final_Report.docx` and export it to `docs/Final_Report.pdf`. For slides, install Node.js and `npm install --no-save pptxgenjs`, then run `node scripts/build_slides.js`.
