# Project proposal
**ECSE 4320/6320 – Advanced Computer Systems | Track B, Topic 3 | Dhavala Bhat**

## Problem and motivation
A small, low-latency DRAM tier and a larger, slower CXL-attached tier can increase available memory capacity. Promoting hot pages reduces demand latency, but copying full pages can consume the savings. This project asks when a cost-aware policy improves over static placement and a simple access-count policy, and when it fails under rapidly changing locality.

## Baseline and contribution
Use identical initial placement and page-reference traces for static placement, epoch access-count migration and an adaptive policy. The proposed policy estimates future net benefit using recent access-count differences, migration cost, a safety margin, and a minimum residence time. It is a small experimental heuristic, not a claim of a novel production algorithm.

## Scope and methodology
Implement an exclusive two-tier, serial trace-driven simulator in Python. Model full-page swaps, blocking migration cost, fixed demand latency, and page hotness over 512-reference epochs. Generate reproducible stable, phase-changing and rapidly changing synthetic workloads. Compare multiple independent random seeds and one-factor-at-a-time sensitivity sweeps of local capacity, remote latency, migration bandwidth and page size. Use hand-calculated unit tests and accounting invariants.

## Metrics and risks
Measure modeled memory-service time and throughput, local/remote fractions, swaps, page-copy bytes, migration stalls, p95/p99 and maximum latency. Risks include a poor recent-hotness predictor during phase transitions, static placement bias, simplified timing and page-size comparisons that hold the page-reference trace constant. No hardware or kernel measurements are planned. Report failures as well as improvements.

This proposal documents the design of the submitted experiment; no earlier proposal submission or instructor approval is claimed.
