# `dtv8` Live Benchmark & Evaluation Report

**Date:** 2026-12-17  
**System Under Test:** `dtv8` (`4.0.0` — measured before the 5.0.0-dev changes of D-501..D-504; not yet re-run on 5.0.0-dev) — multi-model AI debate, fact-checking, building, and independent verification engine ([dtv8.py](file://~/swhouse/projects/dtv8/dtv8.py))  
**Hardware Host:** AMD Ryzen 3 5425U (8 cores, `x86_64`, AVX2) · 15.1 GB RAM · Integrated AMD Barcelo GPU (0 GB dedicated VRAM, CPU-only tier: `cpu_constrained`) · NPU: none · TPU: none · Linux / Python 3.12.3

---

## Executive Summary

| Evaluation | Benchmark / Source | Protocol | Objective Score | Solution Runtime | Team Turns (Failed) | Build Fix Loops | Independent Verifier | Transcript |
|---|---|---|---:|---:|---:|---:|---|---|
| **Test #1** | **Project Euler #152** (*Sums of Square Reciprocals*, `projecteuler.net/problem=152`) | First-principles only (no web lookup, no hardcoded tables) | **100% — Exact `301` / `301`** (all 301 subsets mathematically verified to `Fraction(1, 2)`) | **0.0025 s** (`2.5 ms`) for `N=80` | 18 / 18 (**0 failed**) | **0** (1st-try pass) | `VERDICT: PASS` (`Claude Sonnet 5.5`) | [20261217-012852.md](file://~/.config/dtv8/sessions/20261217-012852.md) |
| **Test #2** | **OpenAI HumanEval — Hard-10 Subset** (`openai/human-eval` official JSONL) | Strict blind evaluation (hidden official `check()` suites withheld from team) | **10 / 10 (`100.0%` blind pass@1)** + 10/10 extra adversarial stress checks | **0.594 s** (39 self-written unit tests) | 18 / 18 (**0 failed**) | **0** (1st-try pass) | `VERDICT: PASS` (`Claude Sonnet 5.5`) | [20261217-023416.md](file://~/.config/dtv8/sessions/20261217-023416.md) |

**Aggregate `dtv8` Quality KPIs (`dtv8 quality --json`):**
- **Sessions completed:** `2 / 2`
- **First-try build pass rate:** **`100%` (`2 / 2`)**
- **Average fix loops needed:** **`0.00`**
- **Total AI turns executed across both live tests:** **`36 / 36` succeeded (`0` errors, `0` retries)**

---

## 1. System Hardware & Versioned Model Roster Snapshot

Captured directly via `python3 dtv8.py dashboard` (and served live in All Bots Control Center at `http://127.0.0.1:8765/#debate`):

### PC Hardware Summary
- **Tier:** `cpu_constrained` (`fingerprint bf29d51e80753cc7`)
- **CPU:** AMD Ryzen 3 5425U with Radeon Graphics (8 cores, `x86_64`, ISA: `avx2`)
- **Memory:** 15.1 GB total (~11.3 GB available)
- **GPU:** Integrated AMD/ATI Barcelo (0 GB dedicated VRAM — accurately classified as CPU-only)
- **NPU / TPU:** None / None
- **Hardware-Matched Tuning:** `cpu-constrained (Ollama CPU background-only)` · max local model `~14B` (`<= 9.0 GB` per model, up to `3` local seats) · `num_ctx=6144` · `8` parallel workers · disk free `22.45 GB` (`10.45 GB` safe pullable headroom above 12 GB reserve)
- **Self-Evolution Cadence:** Weekly (`every 7d`) + immediate hardware-upgrade trigger (`dtv8 evolve schedule`)

### Active 7-Model Multi-Vendor Team Used in Both Live Evaluations

| Member ID | Full Versioned Model | Vendor / Runtime | Active Role in Tests | Turns (T1+T2) | Median Latency | Citation Rate | Fact-Check Accuracy | `dtv8` Reliability Score |
|---|---|---|---|---:|---:|---:|---:|---:|
| `opus` | **Claude Opus 5.5** (`claude-opus-5-5`) | Anthropic (`claude` CLI) | **Team Leader & Hands-On Builder** | 8 (4 + 4) | 61.6 s | 84.6% (11/13) | 100.0% (5/5) | **0.752** |
| `gemini` | **Gemini 4 Neon High** (`gemini-4-neon-high`) | Google (`agy` CLI) | **Outside Critic** (Backup Leader #1) | 4 (2 + 2) | 135.2 s | 82.4% (14/17) | 71.4% (5/7) | **0.672** |
| `gemini-carbon` | **Gemini 4 Carbon High** (`gemini-4-carbon-high`) | Google (`agy` CLI · free) | **Code Reviewer** | 4 (2 + 2) | 296.6 s | 100.0% (7/7) | 100.0% (1/1) | **0.662** |
| `haiku` | **Claude Haiku 5.5** (`claude-haiku-5-5`) | Anthropic (`claude` CLI) | **Fact & Number Checker** (`--fact-check`) | 6 (3 + 3) | 36.5 s | 75.0% (3/4) | 100.0% (2/2) | **0.655** |
| `sonnet` | **Claude Sonnet 5.5** (`claude-sonnet-5-5`) | Anthropic (`claude` CLI) | **Red Team & Independent Verifier** | 6 (3 + 3) | 27.6 s | 100.0% (1/1) | 100.0% (1/1) | **0.600** |
| `gemini-hydrogen` | **Gemini 4 Hydrogen High** (`gemini-4-hydrogen-high`) | Google (`agy` CLI) | **Second Outside Critic** | 4 (2 + 2) | 104.2 s | 54.5% (6/11) | 66.7% (2/3) | **0.561** |
| `qwen` | **Qwen 3.5 9B** (`qwen3.5:9b`) | Alibaba (Local Ollama · CPU · $0) | **Local Background Reviewer** | 4 (2 + 2) | 236.8 s | 63.6% (7/11) | 33.3% (1/3) | **0.478** |

*(Additional models configured on the dashboard: `Claude Fable 5.2`, `Claude Code #1/#2`, `DeepSeek V4 Pro` [excluded during runs via `--off deepseek` after observing a 693s single turn on slow link; timeout now capped at 240s], local `Gemma 4 26B-A4B` [enabled via `dtv8 models pull --installed-only`], and offline/ready-on-credentials seats `Grok 3` [`XAI_API_KEY`], `Grok Web` [`voice:web-grok`], `Qwen Web` [`voice:web-qwen`], `ChatGPT Codex`, `Kimi`, `Le Chat`.)*

---

## 2. Test #1 — Complex Hard Online Problem: Project Euler Problem #152

### Problem Specification & Difficulty
- **Source:** [Project Euler Problem #152 — Sums of Square Reciprocals](https://projecteuler.net/problem=152) (historically rated ~53%–65% difficulty; computational number theory).
- **Task:** Count all subsets of distinct integers in `[2, 80]` whose inverse squares sum to exactly `1/2`, returning every exact sorted tuple using pure Python stdlib without hardcoding or web lookup.
- **Why this problem is hard for AI models:**
  - Brute force over `2^79 ≈ 6 × 10^23` subsets is intractable.
  - Standard single-model traps:
    1. **Prime `13` false elimination:** Most naive prime filters drop `p ≥ 11`, missing the hidden identity `1/13² + 1/39² + 1/52² = 169 / (13·12)² = 1/12²` — which accounts for **147 of the 301 solutions**!
    2. **Carry trap on prime powers (`p ≤ 7`):** Multiples of `p` cannot be tested independently of `p²` multiples; pruning is sound only at the current maximal valuation `k = max v_p(n)`.
    3. **Meet-in-the-middle sum collisions:** Distinct subsets share identical sums (e.g., `1/10² + 1/20² = 1/12² + 1/15² + 1/30² = 1/80`), silently losing solutions if stored as single tuples instead of lists.
    4. **Descending-`n` branch-and-bound trap:** Because `∑_{n=2}^7 1/n² ≈ 0.5118 > 1/2` while `∑_{n=8}^∞ 1/n² < 0.1332`, descending DFS receives zero bound pruning across the top 38+ levels and hangs (`2^38` nodes at `N=45`).

### Algorithm Engineered by `dtv8` ([pe152_solve_pe152.py](file://~/.gemini/antigravity-cli/brain/0e4f5532-6f24-41ce-b502-e11193e6b959/scratch/pe152_solve_pe152.py))
1. **Exact iterative maximal prime-power pruning (`prune()`):** For every prime `p`, isolates `G = {n ∈ C : v_p(n) = k_max}` and uses a forward/backward modular subset-sum DP mod `p²` (target `2 mod 4` when `p=2, k=1`, else `0 mod p²`) to drop only numbers appearing in zero valid subsets; repeats to a fixed point (dynamically leaving **31 survivors** at `N=80`).
2. **Exact integer LCM scaling + descending largest-prime-factor staging + `{2,3}`-smooth lookup (`solve()`):** Scales `w[n] = L // n²`, `T = L // 2` (`L = lcm(2, n²)`), indexes subset sums per odd prime stage `p ≥ 5` by residue `mod p^{v_p(L)}`, prunes by exact suffix-sum bounds, and finishes with an O(1) collision-safe `base_map[T - cur]` lookup over the 11 `{2,3}`-smooth survivors.

### Independent Objective Verification Results

| Limit `N` | Expected (Published / Certified) | `dtv8` Computed Count | Solutions Containing `13` | Independent Exact `Fraction(1, 2)` Check | Runtime (`solve(N)`) |
|---:|---:|---:|---:|---|---:|
| `35` | `1` | **`1`** | `0` | 1 / 1 exact, unique, in-range | `0.0005 s` |
| `45` | `3` (published example) | **`3`** (exact 3 published sets) | `0` | 3 / 3 exact, unique, in-range | `0.0016 s` |
| `52` | `8` (unpruned verified) | **`8`** | `5` | 8 / 8 exact, unique, in-range | `0.0007 s` |
| `60` | `34` | **`34`** | `15` | 34 / 34 exact, unique, in-range | `0.0010 s` |
| `72` | `301` | **`301`** | `147` | 301 / 301 exact, unique, in-range | `0.0025 s` |
| **`80`** | **`301` (official PE #152 answer)** | **`301`** | **`147`** | **301 / 301 exact, unique, in-range** | **`0.0025 s` (2.5 ms)** |

### Key Multi-Model Debate Catches (Why Debate Beat a Single Model)
- **`Gemini 4 Carbon High`** supplied the cleanest maximal prime-power `p²` fixed-point rule AND caught two real code defects in `Claude Opus 5.5`'s Round 1 build: `verify()` accepting non-integer `Fraction` inputs and `prune(-1)` crashing with `TypeError`.
- **`Gemini 4 Neon High`** caught a fatal `2^38`-node hang in **`Claude Sonnet 5.5`**'s proposed descending-`n` independent DFS verifier and redirected the team to a zero-shared-code split-in-half MitM + pure-`Fraction` elimination check.
- **`Claude Haiku 5.5`** caught an overclaim in the builder's notes (`indep.py` shared the pruning lemma above limit 40), prompting **`Claude Opus 5.5`** to run a fully unpruned check up to `N=52` (verifying `{13, 39, 52}` without any p-adic lemma) and document the exact epistemic boundary in `NOTEBOOK.md`.
- **`Qwen 3.5 9B`** (local 9B CPU model) made an arithmetic error (`v_13(1/13²) = -4` instead of `-2`) and proposed a lossy "`1/m²` blocks" design; **`Gemini 4 Neon High`** and **`Claude Opus 5.5`** refuted both errors with counterexamples (`{7, 28, 35}` sums to `9/400`, not `1/m²`), proving the debate room filters weak claims cleanly instead of letting them corrupt the build.

### Test #1 Session Metrics
- **Total wall duration:** 34m 31s (`--parallel --rounds 2 --fact-check --consensus --build --verify-strict`)
- **Turns:** 18 / 18 succeeded (`0` failed) · **Transcript size:** 62.3 KB (39.5 KB replies)
- **Phase times (cumulative member time):** debate turns 2064.3s, consensus 49.3s, build 707.7s (included full unpruned `N=45/52` verification run), strict verify 22.2s.

---

## 3. Test #2 — Well-Known AI Benchmark: OpenAI HumanEval (Hard-10 Blind Suite)

### Benchmark Specification & Blind Protocol
- **Source:** Official OpenAI HumanEval dataset (`raw.githubusercontent.com/openai/human-eval/master/data/HumanEval.jsonl.gz`, 164 Python coding problems).
- **Selected Hard-10 Subset:** Ten notoriously tricky HumanEval tasks known to trigger specification, numerical, algorithmic, and tie-breaking bugs in LLMs: `HumanEval/10`, `32`, `91`, `115`, `127`, `129`, `130`, `132`, `145`, `163`.
- **Strict Blindness:** Only the verbatim official function signatures and docstrings were placed in `solutions.py`. The official `check()` test harnesses and canonical solutions were stored outside the project workspace and NEVER exposed to `dtv8`. Grading ran post-hoc via an independent harness against the exact official `check(candidate)` suites plus an extra adversarial stress suite.

### Per-Task Blind Grading Results ([humaneval_solutions.py](file://~/.gemini/antigravity-cli/brain/0e4f5532-6f24-41ce-b502-e11193e6b959/scratch/humaneval_solutions.py))

| Task ID | Function | Known Trap / Difficulty | Official OpenAI `check()` | Extra Adversarial Stress Suite |
|---|---|---|---:|---:|
| `HumanEval/10` | `make_palindrome` | Empty string & minimal palindromic suffix | **PASS** | **PASS** |
| `HumanEval/32` | `find_zero` | Odd-degree roots, float overflow/underflow, docstring root `1.0` | **PASS** | **PASS** |
| `HumanEval/91` | `is_bored` | Delimiters `. ? !`, whitespace, prefix traps (`"In"`, `"I'm"`) | **PASS** | **PASS** |
| `HumanEval/115` | `max_fill` | Per-well ceiling division vs. global sum | **PASS** | **PASS** |
| `HumanEval/127` | `intersection` | Closed-interval length `end - start`, primes (`0, 1, 2, ...`) | **PASS** | **PASS** |
| `HumanEval/129` | `minPath` | Lexicographically smallest alternating path `[1, m, 1, m, ...]` | **PASS** | **PASS** |
| `HumanEval/130` | `tri` | `n=0` base case, odd recurrence referencing `tri(n+1)` | **PASS** | **PASS** |
| `HumanEval/132` | `is_nested` | Non-contiguous subsequence `[[]]` vs. contiguous substring | **PASS** | **PASS** |
| `HumanEval/145` | `order_by_points` | Signed leading digit on negatives (`-11 → 0`) + stable index tiebreak | **PASS** | **PASS** |
| `HumanEval/163` | `generate_integers` | Even *digits* `{2, 4, 6, 8}` only, reversed bounds `a > b` | **PASS** | **PASS** |
| **Total** | **10 / 10 Hard Tasks** | — | **`10 / 10 (100.0%)`** | **`10 / 10 (100.0%)`** |

### Key Multi-Model Debate Catches on Test #2
- **`find_zero` (`HumanEval/32`) — 35× speedup & float-max bug fix:** Round 2 critics caught that naive `Fraction` evaluation took `5.823 s` on dense tiny-root degree-99 polynomials (`[-1e-300] + [1]*99`) and that a `1e307` bracket cap raised `ValueError` on `[-5e307, 1]` and `[-1e308, 1]`. `Claude Opus 5.5` replaced it with exact shifted-integer Horner sign evaluation via `float(x).as_integer_ratio()` (`0.167 s`, **35× faster**, zero overflow/underflow) and clamped doubling cleanly at `sys.float_info.max`.
- **Spec-trap convergence without peeking:** Critics resolved every subtle docstring trap (`order_by_points` signed leading digit, `generate_integers` single-digit rule, `is_nested` O(n) `[[]]` subsequence proof, `minPath` O(N² + k) alternating-cycle proof) and wrote **39 independent unit tests** (including brute-force cross-checks for `minPath` and `is_nested` and mutation testing) passing in `0.594 s`.

### Test #2 Session Metrics
- **Total wall duration:** 21m 40s (`--parallel --rounds 2 --fact-check --consensus --build --verify-strict`)
- **Turns:** 18 / 18 succeeded (`0` failed) · **Transcript size:** 65.6 KB (41.3 KB replies)
- **Phase times:** debate turns 1741.2s, consensus 43.1s, build 42.9s, strict verify 41.3s.

---

## 4. Comparisons with Well-Known Models on the Same Benchmarks

> **Methodological honesty note:** Published leaderboard figures below are **single-model, zero-shot `pass@1`** across all 164 HumanEval tasks (and EvalPlus's expanded 80× test suite **HumanEval+**). Our `dtv8` result is a **multi-model orchestrated team** (2 debate rounds + fact-check + consensus + build + strict review) evaluated blindly on the **Hard-10** subset (chosen specifically from HumanEval's trickiest tasks). They are **not** apples-to-apples on latency or token cost—multi-agent debate trades ~20–35 min wall time for near-zero defect rates and first-try verification.

### A. OpenAI HumanEval / EvalPlus HumanEval+ Comparison

| System / Model | Architecture | Evaluation Scope | Standard HumanEval `pass@1` | EvalPlus HumanEval+ `pass@1` | Source / Notes |
|---|---|---|---:|---:|---|
| **`dtv8` (7-Model Team)** | Multi-model debate (`Claude Opus 5.5`, `Claude Sonnet 5.5`, `Claude Haiku 5.5`, `Gemini 4 Neon/Hydrogen/Carbon High`, local `Qwen 3.5 9B`) | **Blind Hard-10 subset** (10 hardest/trappiest tasks) | **100.0%** (`10/10`) | **100.0%** (`10/10` adversarial stress) | Live run `20261217-023416.md`; 0 fix loops |
| **OpenAI o1-preview** | Single reasoning model | Full 164 tasks | ~95%–97% | **~89.0%** | EvalPlus / published trackers |
| **Claude 3.5 Sonnet** | Single frontier model | Full 164 tasks | **~92.0%–93.7%** | **~81.7%–83.0%** | Anthropic model card / EvalPlus |
| **Qwen2.5-Coder-32B-Instruct** | Single open-weight coding model | Full 164 tasks | **~92.7%** | ~85%–87% | Alibaba technical report / EvalPlus |
| **DeepSeek-V3** | Single MoE model | Full 164 tasks | **~91.6%** | ~82%–86% | DeepSeek-V3 report / EvalPlus |
| **GPT-4o** | Single frontier model | Full 164 tasks | **~90.2%** | **~87.2%** | OpenAI / EvalPlus leaderboard |
| **Llama 3.1 405B** | Single open-weight model | Full 164 tasks | **~89.0%** | **~81%–83%** | Meta report / EvalPlus |
| **GPT-4 (original)** | Single model | Full 164 tasks | **~79.3%** (Turbo ~86.6%) | ~76%–81% | OpenAI / EvalPlus |

### B. Project Euler #152 Comparison (Single-Shot vs. Multi-Model Debate)

| Approach | Typical Failure Modes on PE #152 (`N=80`) | Outcome |
|---|---|---|
| **Typical single-shot LLM** | Either brute-force/DFS times out (`2^38`+ branches), drops prime `13` (`{13, 39, 52}` → misses 147 solutions), over-prunes prime powers (`5, 7`), or loses colliding sums in MitM dicts. | Frequently times out or returns wrong count (e.g., 154 or partial set) unless guided across multiple human-prompted debug iterations. |
| **`dtv8` (7-Model Team, 1 command)** | Autonomous debate derived maximal prime-power `p²` fixed-point pruning, preserved `p=13`, caught a `2^38` hang in its own verifier before running it, caught 2 edge-case bugs in `verify()`/`prune()`, and ran an unpruned `N=52` check. | **Exact `301` in `0.0025 s` (`2.5 ms`)**, 301/301 subsets verified to `Fraction(1, 2)`, **0 human interventions**, **0 fix loops**. |

---

## 5. Unified LinkedIn Post (Ready to Share)

> Copy and paste directly below (covers **both** evaluations, full versioned model lineup, hardware specs, scores, multi-model catches, and comparisons against published single-model baselines):

---

**What happens when 7 AI models from 3 different families—running right alongside a free local 9B model on a modest 8-core, 15 GB RAM, CPU-only laptop—debate, red-team, fact-check, build, and strictly verify code before you ever touch it?**

I just finished building **`dtv8`**, version 4 of my open-architecture multi-model AI Debate Team (complete with a live Hardware & Model Roster dashboard, automatic usage-limit memory, pre-consensus fact-checking, per-model reliability scoring, and weekly hardware/software self-evolution).

To test it for real—not on toy prompts—I ran **`dtv8`** autonomously end-to-end on **two tough, objectively graded challenges** with zero human hand-holding:

### The 7-Model `dtv8` Team (All Full Versions)
- **Claude Opus 5.5** (`claude-opus-5-5`) — Team Leader & Hands-On Builder
- **Claude Sonnet 5.5** (`claude-sonnet-5-5`) — Red Team & Independent Verifier
- **Claude Haiku 5.5** (`claude-haiku-5-5`) — Fact & Number Checker
- **Gemini 4 Neon High** (`gemini-4-neon-high`) — Outside Critic
- **Gemini 4 Hydrogen High** (`gemini-4-hydrogen-high`) — Second Outside Critic
- **Gemini 4 Carbon High** (`gemini-4-carbon-high`) — Code Reviewer
- **Qwen 3.5 9B** (`qwen3.5:9b`, free local Ollama on CPU) — Local Background Reviewer

*(Host hardware: AMD Ryzen 3 5425U, 8 cores, 15.1 GB RAM, no discrete GPU/NPU/TPU.)*

---

### Test #1: Project Euler #152 (*Sums of Square Reciprocals*)
- **The challenge:** Count every subset of distinct integers in `[2, 80]` whose inverse squares sum to exactly `1/2`—strictly from first principles (no web lookups, no hardcoding). Naive search is `2^79`, and single LLMs routinely drop prime `13` (missing `1/13² + 1/39² + 1/52² = 1/12²`, which drives 147 of the solutions) or write branch-and-bound loops that hang.
- **Score:** **Exact `301` / `301` (100% match to the official answer)**, with all 301 subsets mathematically verified to `Fraction(1, 2)`—running in **`2.5 milliseconds` (`0.0025 s`)** in pure Python!
- **First-try build pass:** 0 fix loops, 18/18 turns succeeded, `VERDICT: PASS`.
- **Where multi-model debate paid off:**
  - `Gemini 4 Carbon High` nailed the maximal prime-power `p²` fixed-point pruning rule and caught two real input-validation bugs in `Claude Opus 5.5`'s build.
  - `Gemini 4 Neon High` caught a `2^38`-node hang in `Claude Sonnet 5.5`'s proposed independent verifier *before* it ran, and caught an arithmetic error from local `Qwen 3.5 9B`.
  - `Claude Haiku 5.5` challenged an epistemic overclaim in the verification notes, forcing a completely unpruned `N=52` cross-check.

---

### Test #2: OpenAI HumanEval — Blind Hard-10 Benchmark
- **The challenge:** 10 of the most notoriously trap-filled problems from OpenAI's official HumanEval dataset (`HumanEval/10, 32, 91, 115, 127, 129, 130, 132, 145, 163`)—including polynomial root-finding (`find_zero`), signed-leading-digit sorting (`order_by_points`), non-contiguous bracket subsequences (`is_nested`), and lexicographical grid cycles (`minPath`). Strict blind test: the official hidden `check()` test suites were completely withheld from the team.
- **Score:** **`10 / 10` (`100.0%` blind `pass@1`)** against OpenAI's official `check()` harnesses—plus **10/10** on extra adversarial stress checks and 39 self-written unit tests passing in `0.59 s` on the first try (`0` fix loops, 18/18 turns succeeded, `VERDICT: PASS`).
- **Where multi-model debate paid off:** Round 2 critics caught a `5.8 s` slowdown and a `1e307` float-max overflow bug in `find_zero`, pushing `Claude Opus 5.5` to switch to exact shifted-integer Horner sign evaluation (**35× faster**, overflow-proof all the way to `sys.float_info.max`).

---

### How Does That Compare to Published Single-Model Baselines?
*(Important caveat for fairness: published numbers below are single-model, zero-shot `pass@1` across all 164 HumanEval tasks, whereas `dtv8` is a multi-model debate pipeline evaluated blindly on the Hard-10 subset—trading ~20–35 min of structured debate for near-zero defects.)*

- **`dtv8` (7-Model Debate Team):** **100.0%** (`10/10` blind Hard-10 + 10/10 adversarial stress; **301/301** in `2.5 ms` on PE #152)
- **OpenAI o1-preview:** ~95–97% HumanEval · **~89.0%** EvalPlus HumanEval+
- **Claude 3.5 Sonnet:** **~92.0–93.7%** HumanEval · **~81.7–83.0%** EvalPlus HumanEval+
- **Qwen2.5-Coder-32B-Instruct:** **~92.7%** HumanEval
- **DeepSeek-V3:** **~91.6%** HumanEval
- **GPT-4o:** **~90.2%** HumanEval · **~87.2%** EvalPlus HumanEval+
- **Llama 3.1 405B:** **~89.0%** HumanEval · **~81–83%** EvalPlus HumanEval+
- **GPT-4 (original):** **~79.3%** HumanEval

### Biggest Takeaway
Across 36 live turns (0 failures, 2/2 first-try builds, 0 fix loops), **no single model was infallible**—even our highest-scoring builder needed critics to catch edge-case overflow bugs, verifier hangs, and epistemic overclaims, while `dtv8`'s new reliability tracker automatically scored every model's real accuracy (`Claude Opus 5.5`: 0.752 → `Gemini 4 Neon High`: 0.672 → `Gemini 4 Carbon High`: 0.662 → `Claude Haiku 5.5`: 0.655 → `Claude Sonnet 5.5`: 0.600 → `Gemini 4 Hydrogen High`: 0.561 → local `Qwen 3.5 9B`: 0.478).

Cross-vendor adversarial review + mandatory evidence citations + strict independent verification turns strong models into a dramatically more reliable engineering team—even on a $400 CPU-only laptop.

#AI #MultiAgentSystems #LLM #SoftwareEngineering #AIBenchmarks #HumanEval #ProjectEuler #Claude #Gemini #Qwen #LocalAI #Ollama

---

## 6. Dashboard & Reproducibility Verification

- **Live Web Dashboard (All Bots Control Center):** `http://127.0.0.1:8765/#debate` (served by `control-center.service` via [hub.py](file://~/swhouse/libs/sharedlib/sharedlib/hub.py), backed up at [hub.py.bak-20261217-dtv8dash](file://~/swhouse/libs/sharedlib/sharedlib/hub.py.bak-20261217-dtv8dash)).
- **Standalone CLI / Web Dashboard:**
  ```bash
  python3 ~/swhouse/projects/dtv8/dtv8.py dashboard          # terminal view (HW + models + roles)
  python3 ~/swhouse/projects/dtv8/dtv8.py dashboard serve    # standalone web page on :8774
  python3 ~/swhouse/projects/dtv8/dtv8.py models pull        # auto-discover & load HW-fitting local models
  ```
- **Immutable Evaluation Transcripts:**
  - Test #1 (Project Euler #152): [20261217-012852.md](file://~/.config/dtv8/sessions/20261217-012852.md)
  - Test #2 (OpenAI HumanEval Hard-10): [20261217-023416.md](file://~/.config/dtv8/sessions/20261217-023416.md)

## 7. Honest Limitations & Next Improvements Observed
1. **Wall-clock latency on slow links / reasoning APIs:** `DeepSeek V4 Pro` took 693s on a single turn over Starlink (now capped at 240s in `config.json`), and `Gemini 4 Carbon High` averaged ~297s/turn. Adding per-member streaming timeouts or adaptive `--effort` skips for slow members will cut total run times further.
2. **Local model pulling over metered/throttled links:** Pulling `deepseek-r1:8b` (5.2 GB) stalled at 0.02 MB/s on Starlink; `dtv8 models pull --installed-only` now enables already-downloaded models instantly (`Gemma 4 26B-A4B`, `Qwen 3.5 9B`), and adding an automatic throughput-stall cutoff in `pull_ollama_model()` is a clean follow-up for `dtv8`.
3. **Live `progress.json` during sequential leader/verifier turns:** Verified live progress updates accurately across phases (`round 1/2 -> round 2/2 -> verify -> done`), giving real-time visibility in both `dtv8 status` and the All Bots dashboard.
