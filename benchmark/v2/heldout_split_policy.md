# Held-Out Split Policy — v2 Benchmark Pack

Version: `v2-heldout-policy-2026-05-14`

## Purpose

This document defines how a held-out evaluation split should be frozen for the public-source-derived benchmark.

The goal is to reduce circular-benchmark concerns by separating:

- cases used to shape benchmark construction and narrative examples
- cases reserved for post-freeze comparative evaluation

## Split Principles

1. Freeze the split before any new comparative reruns.
2. Do not tune prompts, rules, or label definitions on held-out cases.
3. Preserve representation across scenario families where possible.
4. Record split membership in a versioned manifest.
5. Keep source provenance attached to each case id.

## Current Frozen Slice

For the canonical 30-case v2 public-source-derived inventory, the currently frozen manifest is a 4-case sanity subset:

- `scored inventory`: 30 cases
- `frozen subset`: 4 cases

Frozen subset composition:

- 1 positive
- 1 correctable
- 1 evidence-gap
- 1 policy-conflict

This slice is useful for traceable sensitivity reporting, but because it is now part of the scored 30-case inventory it should not be described as a stronger out-of-sample estimate.

## Recommended Next Held-Out Design

For a stricter future held-out design on the 30-case inventory:

- `development`: 21 cases
- `heldout`: 9 cases

Recommended held-out composition:

- at least 2 positive
- at least 2 correctable
- at least 2 evidence-gap
- at least 2 policy-conflict
- 1 additional case from the class with the largest current count

## Rules

- No case may be moved between `development` and `heldout` after the freeze timestamp without creating a new manifest version.
- If new v2 cases are added later, they should be assigned under a new manifest version.
- All reported held-out results must cite the exact manifest version used.

## Scaling Guidance (For Larger Future Inventories)

When expanding the benchmark, keep held-out sizing and class coverage deterministic.

1. Held-out ratio target:
	- 12 to 24 cases: 0.25 to 0.30
	- 25 to 40 cases: 0.30
	- 41+ cases: 0.33
2. Per-class held-out minimum: at least 2 cases per represented scenario class.
3. Freeze sequence:
	- freeze case inventory
	- freeze prompts and policy bundle versions
	- freeze split manifest version
	- execute comparative reruns
4. Split update rule:
	- any movement between development and held-out requires a new manifest version
	- old manifest versions remain immutable for reproducibility

Suggested expansion checkpoints:

- v2p1: 30 total cases, 9 held-out
- v2p2: 36 total cases, 11 held-out
- v2p3: 48 total cases, 16 held-out

## Required Artifacts

- `benchmark/v2/heldout_split_manifest.json`
- rerun result bundle keyed to that manifest version
- paper text updated to distinguish development-slice results from held-out results
