# Antigravity PE Frontier: Three-Role Planner, Worker, and PE Verifier Harness for Physical-Engineering's Last Exam

**Kaggle Competition:** [Google - Agent Harness on Physical-Engineering's Last Exam](https://www.kaggle.com/competitions/physical-engineerings-last-exam)  
**Project Repository:** [https://github.com/HariomAutomation/antigravity-ple-frontier](https://github.com/HariomAutomation/antigravity-ple-frontier)  
**Branch & Verification Commits:** `main` (base harness `2f64c43`, 29/29 dev artifacts `9f3b586`, figures `e5fe8bbc1e1b6226c4dab5ec8fb457e49f45e62a`)  
**Stage 2 Target Model (`submission.yaml`):** `google-cloud/gemini-4-carbon` (`Gemini 4 Carbon`, `REASONING_EFFORT: "high"`)  
**Local Dev & Judge Reproduction Model:** `gemini/gemini-3.1-flash-lite-preview`  
**License:** Apache-2.0

![Antigravity PE Frontier Cover](https://raw.githubusercontent.com/HariomAutomation/antigravity-ple-frontier/e5fe8bbc1e1b6226c4dab5ec8fb457e49f45e62a/figures/cover_image_ple_frontier.png)

---

## Executive Summary

**Antigravity PE Frontier** (`agy-ple-frontier`) is a container-isolated agent harness built around explicit role separation across a read-only **Planner**, an execution-first **Worker**, and an independent **PE Verifier** audit loop implemented in `serve.py`.

We completed a full **29 / 29 dev-set evaluation** (`trials=1`, `EVAL_ENV_FILE` free-tier Gemini API keys) against commit `9ca4de831267dd81750f958c6c6c58df6407104b` of `google/physical-engineerings-last-exam` on `gemini/gemini-3.1-flash-lite-preview` (with `JUDGE_*` unset so rubric and judge-backed tasks used the same model/endpoint):

- **Dev-set mean score:** **`0.050440` (`0.050`)** across all 29 tasks (`20 / 29` non-zero scores, `29 / 29` `status=ok`, `complete: true`).
- **Artifacts provenance:** **`28 of 29 dev tasks usable, 1 empty`** in `artifacts/manifest.json` (`120.45 MiB` across task artifact folders, `614` files tracked under `files/`), all generated under identical harness tree digest `9df63843e306679d3c9d0365ff8c976b221f7df69d99baf95eba64470b40f45b`.
- **Stage 2 target switch:** After locking all 29 dev task artifacts, `submission.yaml` was switched from local `gemini/gemini-3.1-flash-lite-preview` to **`google-cloud/gemini-4-carbon`** for competition evaluation (`kit validate` passes cleanly; `kit artifacts` emits the expected notice that `submission.yaml` changed after artifact generation).

---

## 1. Harness Architecture (`serve.py`)

![Figure 1: Antigravity PE Frontier Harness Architecture](https://raw.githubusercontent.com/HariomAutomation/antigravity-ple-frontier/e5fe8bbc1e1b6226c4dab5ec8fb457e49f45e62a/figures/fig1_harness_architecture.png)

`serve.py` implements an evaluation server (`taskbridge.run(solve)` listening on `$PORT`, defaulting to `8765`) that decomposes each task into three time-bounded phases:

1. **Read-Only Planner (`PLAN_SHARE = 0.12`):**  
   Receives read-only workspace inspection tools (`bash`, `read_file`, and read-only `mcp_find`) when remaining budget exceeds `30 s`, capped by `PLAN_SHARE = 0.12`. Its goal is to read transmittal notes, sheet indices, and deliverable path requirements (distinguishing governing revisions from superseded files) and emit a concise actionable plan without modifying task files. Unused planning time returns directly to the Worker.
2. **Engineering Worker:**  
   Executes calculations via Python scripts in `bash`, interacts with domain MCP services (`MCPRegistry` via `mcp_find` / `mcp_call` when MCP servers are present), writes deliverables to exact task-requested paths, and enforces `ifcopenshell.validate.validate(f, logger, express_rules=True)` plus non-empty `Name` checks when authoring `.ifc` files.
3. **PE Verifier Audit & Fix Loop (`CHECK_SHARE = 0.25`, `MAX_FIX_ROUNDS = 2`):**  
   After Worker completion, `inspect_deliverables()` inspects generated outputs under `/filesystem` and `/app`, and an independent PE Verifier checks **only** task-requested deliverables, exact output file paths/zip layouts, EXPRESS/schema validity for IFC outputs, and explicit negative constraints (`VERIFIER_PROMPT`). Up to `MAX_FIX_ROUNDS = 2` targeted repair cycles run if issues are found (`PASS_ONLY` exit when `PASS` is returned).
4. **Protocol & Context Hygiene:**  
   - `RESULT_CHARS = 25_000` tool-output clipping (`clip()`).
   - `CONTEXT_FULL` recovery via middle-turn history compaction (`shorten()`), preserving system/initial instructions and recent turns.
   - `RETRY_WAITS = (5, 15, 30, 60, 120)` backoff on transient API errors and `BadRequestError` fallback (`trimmed`).
   - Hardened `serve.py` updates across `4de6282`, `062e241`, `beca1af`, and `2f64c43` (`await session.usage`, timeout scaling, read-only `mcp_find` vs Worker `mcp_call` clarity, strict deliverable scoping, and EXPRESS rule validation).

---

## 2. Genuine 29-Task Dev-Set Evaluation Results

All 29 dev tasks ran end-to-end with Docker isolation (`trials=1`, `NO_NETWORK` agent sandbox + local egress proxy + task-specific MCP servers where defined) on **`gemini/gemini-3.1-flash-lite-preview`**.

![Figure 2: Dev-Set Efficiency and Score Distribution](https://raw.githubusercontent.com/HariomAutomation/antigravity-ple-frontier/e5fe8bbc1e1b6226c4dab5ec8fb457e49f45e62a/figures/fig2_score_cost_pareto.png)

### A. Summary Metrics

| Metric | Observed Value |
| :--- | :--- |
| Model & Judge (Local Dev Evaluation) | `gemini/gemini-3.1-flash-lite-preview` (`JUDGE_*` unset) |
| Stage 2 Submitted Model (`submission.yaml`) | `google-cloud/gemini-4-carbon` (`REASONING_EFFORT: "high"`) |
| Tasks Completed (`status=ok`) | **29 / 29** (`100%` completion, `0` crashes) |
| Non-Zero Scoring Tasks | **20 / 29** (`69.0%`) |
| **Mean Dev-Set Score (29 tasks)** | **`0.050440` (`0.050`)** |
| Usable Exported Artifacts | **28 / 29 usable, 1 empty** (`heat-rejection-life-cycle-cost`) |
| Artifacts Footprint (`artifacts/manifest.json`) | `120.45 MiB` (`126,296,523 bytes`), `614` files tracked under `files/` |
| Summed Evaluation Runtime (`seconds`) | `14,764 s` (`4.10 hours` across 29 tasks) |
| Total Tokens Across 29 Tasks | `51,391,268` input (`40,129,102` cached), `356,744` output |

### B. Breakdown by Discipline & Grading Mode

| Category / Mode | Tasks (`n`) | Mean Score | Non-Zero Tasks |
| :--- | :---: | :---: | :---: |
| **Civil engineering** | 9 | `0.066690` | 7 / 9 |
| **Electrical engineering** | 9 | `0.052269` | 7 / 9 |
| **Mechanical engineering** | 7 | `0.039933` | 4 / 7 |
| **Structural engineering** | 4 | `0.028151` | 2 / 4 |
| **Grading: `rubric`** | 14 | `0.072405` | 13 / 14 |
| **Grading: `checks`** | 12 | `0.033258` | 6 / 12 |
| **Grading: `checks-judge`** | 3 | `0.016667` | 1 / 3 |

### C. Full Per-Task Results (`29 / 29`)

| Task ID | Domain | Grading | Score | Time (s) |
| :--- | :--- | :--- | :---: | :---: |
| `footing-settlement-verification` | Civil engineering | `rubric` | `0.161290` | 278 |
| `solar-witness-test-package` | Electrical engineering | `rubric` | `0.149254` | 279 |
| `frame-extension-method` | Civil engineering | `checks` | `0.138500` | 846 |
| `pre-application-capacity-response` | Electrical engineering | `rubric` | `0.102564` | 1157 |
| `fill-compaction-acceptance` | Civil engineering | `rubric` | `0.101852` | 178 |
| `fire-test-validation-memo` | Mechanical engineering | `rubric` | `0.100962` | 461 |
| `les-mesh-resolution` | Mechanical engineering | `rubric` | `0.097561` | 65 |
| `data-hall-device-takeoff` | Electrical engineering | `checks` | `0.086957` | 858 |
| `seismic-diaphragm-shear` | Structural engineering | `checks` | `0.084034` | 534 |
| `engineers-estimate-check` | Civil engineering | `rubric` | `0.065217` | 1293 |
| `shoring-design-verification` | Civil engineering | `rubric` | `0.057377` | 211 |
| `cooling-water-flush-plan` | Mechanical engineering | `checks` | `0.050000` | 426 |
| `foundation-strategy` | Civil engineering | `checks-judge` | `0.050000` | 499 |
| `backfeed-energization-reply` | Electrical engineering | `rubric` | `0.049180` | 291 |
| `permission-to-operate-memo` | Electrical engineering | `rubric` | `0.045455` | 608 |
| `fire-solve-convergence` | Mechanical engineering | `rubric` | `0.031008` | 190 |
| `roof-deck-design` | Structural engineering | `checks` | `0.028571` | 361 |
| `landscape-sheet-revision` | Civil engineering | `rubric` | `0.025974` | 57 |
| `solar-supplemental-review` | Electrical engineering | `rubric` | `0.025974` | 517 |
| `mv-conveyance-study` | Electrical engineering | `checks` | `0.011034` | 254 |
| `data-center-site-model` | Civil engineering | `checks` | `0.000000` | 247 |
| `data-hall-mep-routing` | Mechanical engineering | `checks` | `0.000000` | 428 |
| `data-hall-mep-routing-offset` | Mechanical engineering | `checks` | `0.000000` | 445 |
| `division-26-specifications` | Electrical engineering | `checks` | `0.000000` | 935 |
| `emergency-spillway-check` | Civil engineering | `rubric` | `0.000000` | 470 |
| `eor-review-corrections` | Structural engineering | `checks-judge` | `0.000000` | 579 |
| `heat-rejection-life-cycle-cost` | Mechanical engineering | `checks` | `0.000000` | 838 |
| `lv-cable-sizing` | Electrical engineering | `checks-judge` | `0.000000` | 1163 |
| `wind-diaphragm-shear` | Structural engineering | `checks` | `0.000000` | 296 |

---

## 3. Observed Failure Analysis & Stage 2 Engineering Insights

![Figure 3: Verified Outcome Breakdown Across All 29 Dev Tasks](https://raw.githubusercontent.com/HariomAutomation/antigravity-ple-frontier/e5fe8bbc1e1b6226c4dab5ec8fb457e49f45e62a/figures/fig3_failure_breakdown.png)

Running the full 29-task benchmark on a lightweight local model exposed four concrete failure patterns and harness improvement opportunities:

1. **Artifact Path Placement (`heat-rejection-life-cycle-cost`):**  
   This task produced `empty` in `artifacts/` because the Worker wrote deliverables outside the exact grader path under `files/` (`submission.zip` inside the expected blind task folder), causing automated export checks to refuse the artifact. Strengthening pre-exit path verification against exact prompt paths prevents silent path misses.
2. **Strict Deterministic Gate Zeroes (`checks` & `checks-judge`):**  
   Several deterministic geometry and package-grading tasks (`data-hall-mep-routing`, `data-hall-mep-routing-offset`, `data-center-site-model`, `division-26-specifications`, `wind-diaphragm-shear`, `eor-review-corrections`, `lv-cable-sizing`) finished without container crashes yet scored `0.000` due to tight spatial/engineering tolerances or rubric/check failures when driven by `gemini-3.1-flash-lite-preview`.
3. **Environment vs. Harness Reliability Under Heavy Multi-MCP Containers:**  
   Eleven dev tasks use multi-stage `python:3.13-slim-trixie` environments hosting 8–11 concurrent MCP servers (including `mysql`, `nextcloud_mcp`, and `wiki_js_mcp` on 12 GiB / ~240 PID limits). Running sequential single-task trials (`--trials 1`) with per-task Docker image pruning kept BuildKit cache warm while eliminating build/runtime contention (`29/29` completed without a single harness crash).
4. **Targeted Architectural Next Steps (Post-Baseline):**  
   Line-by-line review of `serve.py` identified key areas for future upgrades once this 29/29 baseline is locked: exposing an image-viewing tool (`view_image`) so multimodal models inspect PDF drawings/DXF renders visually, making `bash` timeouts configurable beyond `120 s` for heavier simulations, running a final verification check after the last fix round (`MAX_FIX_ROUNDS = 2`), and failing loudly on ambiguous `edit_file` matches (`count > 1`).

---

## 4. Reproducibility & Verification Disclosure

- **Dev vs. Stage 2 Model Disclosure:** Local dev evaluations require a locally reachable API endpoint; hosted `google-cloud/*` endpoints (`google-cloud/gemini-4-carbon`) are only callable inside the competition's evaluation server. Accordingly, all 29 dev-set metrics and exported artifacts above were produced using `gemini/gemini-3.1-flash-lite-preview` (`JUDGE_*` unset), and `submission.yaml` was updated to **`google-cloud/gemini-4-carbon`** immediately after all 29 task artifacts were locked so `serve.py`, `taskbridge.py`, `requirements.txt`, and `harness.py` remained byte-for-byte identical.
- **Kit Validation Checklist (after switching `submission.yaml` to `google-cloud/gemini-4-carbon`):**
  - `python -m kit validate .`: passes (`ok: agy-ple-frontier, google-cloud/gemini-4-carbon (Gemini 4 Carbon); egress none`).
  - `python -m kit artifacts .`: reports `artifacts/: 28 of 29 dev tasks usable, 1 empty` and only expected post-run config/documentation/figure changes (`STAGE_1_WRITEUP.md`, `figures/*.png`, `scripts/generate_figures.py`, and `submission.yaml`), confirming zero changes to executable harness files (`serve.py`, `taskbridge.py`, `requirements.txt`, `harness.py`) since artifact export.
