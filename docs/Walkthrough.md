# Understanding and validating the project
1. Open `configs/experiment.json`: identify the capacity, latency, bandwidth, page size and epochs.
2. Read `src/workloads.py`: explain the three patterns and why each hot set starts remote.
3. Read `src/simulator.py`: follow demand service, count collection, selection of pairs, and migration cost accounting. A local/remote swap is charged once as two transfers. No future trace information is used.
4. Hand-check the test `test_swap_and_cost`: eight references to initially remote page 1, local capacity 1, epoch 4, 300/100 ns latency. First four cost 1200 ns; swap costs 30 ns; final four cost 400 ns; total 1630 ns. Four hits, 200 migration bytes; peak latency 330 ns.
5. Run the tests and complete experiment locally. Open `results/raw_runs.csv`; filter default, stable and seed 11. Check total time = local hits * 100 + remote hits * 300 + migration stall. Check that traffic equals page moves * 4096 and throughput equals 1000 * accesses / total_ns.
6. Compare the time and traffic plots. Explain why the count policy moves cold pages even when its hot set is already resident; adaptive filters small count gaps. Explain why recent hotness can be misleading at a rapid phase boundary.
7. Inspect the sensitivity plots: identify a regime where static wins. Explain why fixed-page-count page-size sweeps are not a real huge-page experiment. Explain why p99 is 300 ns despite longer peak latency (fewer than 1% of accesses carry the migration batch).
8. Read the two related-work sources referenced in the report. Update `AI_Usage.md` with actual verification and any changes. Do not claim to have run experiments on physical hardware.
