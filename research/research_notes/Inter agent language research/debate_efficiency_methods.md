# Multi-agent debate (MAD): efficiency results and evaluation methodology (for the dtv8 paper)

Notes compiled 2026-12-27. arXiv HTML pages often timed out, so several facts come from abstracts or search-result summaries. Where a claim rests on an abstract or search snippet and not the full paper, that is said. [not verified] marks claims I could not open a source for.

## Core MAD papers: designs and cost reporting

### Takeaway
The founding MAD papers (Du et al., Liang et al., ChatEval, ReConcile) show accuracy gains. They admit debate is expensive, but they do not make token or latency cost a measured endpoint. Their evaluations are small: Du et al. use about 100 items per task, with 3 agents and 2 rounds chosen "due to computational expense".

### Cited Findings
- Du, Li, Torralba, Tenenbaum, Mordatch, "Improving Factuality and Reasoning in Language Models through Multiagent Debate", ICML 2024 (PMLR 235:11733-11763); arXiv May 2023 — [PMLR](https://proceedings.mlr.press/v235/du24e.html); [arXiv](https://arxiv.org/abs/2305.14325)
- Du et al. main setup: 3 agents and 2 rounds, chosen because of computational expense. Test sets: Arithmetic 100 generated tasks, GSM8K 100 problems, MMLU 100 questions, chess move prediction 300 games, chess validity 100. Limitations section: debate is "more computationally expensive" than other prompting. With 5 or more agents, other agents' responses were summarized by ChatGPT (to avoid context-length errors), and summarization *improved* performance (their Fig. 13). Tables report mean ± values (e.g. 81.8 ± 2.3 arithmetic MAD), but the ± is not defined in the text I saw — [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2305.14325)
- Liang et al., "Encouraging Divergent Thinking in LLMs through Multi-Agent Debate", EMNLP 2024, pp. 17889-17904: two debaters plus a judge; reports that LLMs may not be fair judges when different models are the agents — [ACL Anthology](https://aclanthology.org/2024.emnlp-main.992) (seen via search summary)
- Chan et al., "ChatEval: Towards Better LLM-based Evaluators through Multi-Agent Debate", ICLR 2024: a referee team; diverse role prompts matter, and the same persona for all agents degraded performance — [ICLR proceedings](https://proceedings.iclr.cc/paper_files/paper/2024/hash/25cc3adf8c85f7c70989cb8a97a691a7-Abstract-Conference.html) (via search summary)
- Chen, Saha, Bansal, "ReConcile: Round-Table Conference Improves Reasoning via Consensus among Diverse LLMs": a round table of *different-vendor* LLMs with confidence-weighted voting over several rounds. Venue ACL 2024 [not verified] — [arXiv](https://arxiv.org/html/2309.13007v3). It is the closest prior design to dtv8's multi-vendor team.
- Token costs: in what I could see, none of the four papers report tokens per debate as an outcome. Du et al. only say debate is expensive (see above). [Exact cost tables, if any, not verified for Liang/ChatEval/ReConcile.]

### Inferences
- 100 items per task with a handful of agents was publishable at ICML in 2023-24. Later critiques (Section 3 below) say such small, single-benchmark designs inflate MAD claims, so a 12-task study must be framed as an *efficiency/protocol* study, not an accuracy-SOTA claim.
- Du et al.'s finding that summaries help is directly relevant: compressing inter-agent messages (which is what D8 and terse English do) has precedent for *not* hurting, and even helping, quality.

### Gaps
- Exact token/latency numbers for Liang MAD, ChatEval and ReConcile were not opened.
- What Du et al.'s ± means (SD across seeds or SE) was not determined.

## Efficiency methods: measured savings and quality effects

### Takeaway
Efficient-communication MAD is an active line of work (2024-2026). Reported token reductions range from about 30% (GroupDebate) through 28-73% (AgentPrune) to 94.5% (S2-MAD) and "<10% of tokens" (Optima), usually with accuracy loss under about 2 points or small gains. Almost all of it reports **tokens or $, not wall-clock latency**, and a 2026 evaluation paper warns that the efficiency metric chosen can reverse conclusions.

### Cited Findings
- Li, Du, Zhang, Hou, Grabowski, Li, Ie (Google), "Improving Multi-Agent Debate with Sparse Communication Topology", arXiv 2406.11776 (June 2024; no venue on the arXiv page). Sparse topologies get "comparable or superior performance while significantly reducing computational costs", tested on GPT and Mistral models, reasoning and factuality tasks, plus multimodal reasoning and alignment labeling. The abstract gives no numbers — [arXiv](https://arxiv.org/abs/2406.11776) [full-text numbers not verified; HTML timed out]
- GroupDebate (Liu et al., arXiv 2409.14051; v2 lists AAMAS 2026): agents debate in groups, and groups exchange *summaries*. Token-cost reductions of up to 34.8% / 45.2% / 46.9% / 39.3% / 30.6% on Arithmetic / GSM8K / MMLU / MATH / GPQA, with accuracy "potentially" improved. Includes a theoretical token-cost analysis — [arXiv](https://arxiv.org/abs/2409.14051v2) (via search summary)
- S2-MAD (Zeng et al., NAACL 2025, pp. 9393-9408): finds redundant information in exchanges, and a decision mechanism lets agents skip participating. Up to 94.5% token reduction vs MAD (90.2% vs sparse MAD, 87.0% vs GroupDebate), with performance degradation under 2.0%, on 5 datasets with commercial and open models. These are the authors' own figures, and I found no independent replication — [ACL Anthology](https://aclanthology.org/2025.naacl-long.475); [arXiv](https://arxiv.org/abs/2502.04790v2)
- AgentPrune (Zhang et al., "Cut the Crap: An Economical Communication Pipeline for LLM-based Multi-Agent Systems", ICLR 2025): a one-shot learned pruning of the communication graph. On MMLU it matches state-of-the-art topologies at $5.6 vs $43.7. Adding it to AutoGen/GPTSwarm gives 28.1-72.8% token reduction and +3.5-10.8% accuracy under two adversarial-agent attacks — [ICLR proceedings](https://proceedings.iclr.cc/paper_files/paper/2025/hash/bbc461518c59a2a8d64e70e2c38c4a0e-Abstract-Conference.html)
- Optima (Chen, Yuan, Qian, Yang, Liu, Sun; arXiv 2410.08115, "under review" on v2, Feb 2025): trains agents (Llama 3 8B) with iterative generate/rank/select/train to communicate efficiently. Up to 2.8x performance gain with <10% of tokens on information-exchange-heavy tasks (information-asymmetric QA and complex reasoning). *Important for dtv8:* Optima gets its compression by **training**, whereas dtv8 compresses with prompts only — [arXiv](https://arxiv.org/abs/2410.08115)
- A methods critique, "Rethinking the Evaluation of Efficiency Methods for Multi-Agent Systems" (arXiv 2609.05933, 2026): for AgentPrune on GSM8K, pruning removed edges but an appended decision node added about 2.83K prompt tokens. The method looks cheaper by edge-count or edge-passing metrics yet is **more expensive by prompt-token cost** — [arXiv PDF](https://arxiv.org/pdf/2609.05933) (seen only via a search summary; full text timed out [not verified in full])
- Other 2025-26 efficiency variants surfaced but were not opened: AgentDropout ([arXiv 2503.18891](https://arxiv.org/pdf/2503.18891)), Agent-GSPO ([arXiv 2510.22477](https://arxiv.org/pdf/2510.22477)), SafeSieve ([arXiv 2508.11733](https://arxiv.org/pdf/2508.11733)), CortexDebate ([arXiv 2507.03928](https://arxiv.org/pdf/2507.03928)), Cross-Modal Memory Compression for MAD ([arXiv 2602.00454](https://arxiv.org/pdf/2602.00454)), Confidence-Guided Adaptive Debate ([arXiv 2610.16343](https://arxiv.org/pdf/2610.16343)) [all not verified]

### Inferences
- dtv8's novelty is the *message-language* lever, at the prompt level and across vendors. The prior levers are topology, participation, pruning, summarization and training. GroupDebate and Du et al. (summaries) are the closest analogues, and terse-English is effectively a "summary-style" control, which justifies including it.
- Because the literature almost never reports wall time, a latency primary endpoint is a contribution in itself. But the paper should **also** report prompt and completion tokens separately, including thinking tokens, plus $ cost. The 2609.05933 critique shows that a single metric can mislead (e.g. a dense language may cut completion tokens but add prompt tokens through a long D8 grammar/glossary in every system prompt).
- A null result fits this literature: S2-MAD and others show messages are highly redundant, so the question "does an invented language beat plain terse English?" is a meaningful ablation either way.

### Gaps
- Numeric savings for Li et al. 2024 (sparse topology) were not verified (HTML fetch timed out).
- No paper found that reports wall-clock latency as a primary MAD endpoint, and none found that studies an invented or compressed *language* between heterogeneous commercial LLMs (this may exist; the search was limited).

## Critical and negative results

### Takeaway
Several careful studies find that MAD often does **not** beat self-consistency or majority voting at equal or lower cost. One NeurIPS 2025 paper proves debate alone is a martingale (no expected gain). Failure-taxonomy work (MAST) shows multi-agent systems fail mainly from system design and inter-agent misalignment. Negative or null MAD results are clearly publishable at top venues.

### Cited Findings
- Smit, Duckworth, Grinsztajn, Barrett, Pretorius, "Should we be going MAD? A Look at Multi-Agent Debate Strategies for LLMs" (arXiv 2311.17371; v3 Jul 2024; the paper itself says ICML 2024 [venue not verified]): MAD does not reliably beat self-consistency or ensembling. MAD is more hyperparameter-sensitive, and tuning agreement levels improves it (Multi-Persona about +15% on a 376-question USMLE subset, Society of Mind about +5%). MedQA: Medprompt 0.65 best (median 0.63), SoM 0.64 (0.61), Self-consistency 0.60, Single agent 0.60, Multi-Persona 0.58 — [arXiv HTML](https://arxiv.org/html/2311.17371)
- Smit et al. methodology: GPT-3.5-turbo; MedQA 1,273, PubMedQA 500, MMLU-clinical 123, CosmosQA 500 (subsampled), CIAR 50, GPQA 448, Chess 1,000. **Fig. 1 plots accuracy vs average $ cost per question, with marker size showing API calls; Appendix A.1 gives accuracy vs time per question and tokens per question.** No CIs or significance tests (box plots only); best-of-configs is reported with medians; K-fold dataset-level hyperparameter selection. They recommend reporting cost and time alongside accuracy — [arXiv HTML](https://arxiv.org/html/2311.17371)
- Wang et al., "Rethinking the Bounds of LLM Reasoning: Are Multi-Agent Discussions the Key?", ACL 2024 (pp. 6106-6131): a single agent with strong prompts nearly matches the best discussion method. Discussion helps only when the prompt has no demonstrations. Common failures are judge mistakes and wrong-answer propagation — [ACL Anthology](https://aclanthology.org/2024.acl-long.331) (via abstract/search)
- Zhang et al., "Stop Overvaluing Multi-Agent Debate — We Must Rethink Evaluation and Embrace Model Heterogeneity" (arXiv 2502.08788v3): 5 MAD methods x 9 benchmarks x 4 models. MAD often fails to beat CoT and Self-Consistency "even when consuming significantly more inference-time computation". They criticize limited benchmark coverage, weak baselines and inconsistent setups. **Model heterogeneity is a "universal antidote"**, which supports dtv8's multi-vendor design — [arXiv HTML](https://arxiv.org/html/2502.08788v3)
- Choi, Zhu, Li, "Debate or Vote: Which Yields Better Decisions in Multi-Agent LLMs?", NeurIPS 2025: across 7 NLP benchmarks, majority voting accounts for most of MAD's gains. They prove debate induces a martingale over belief trajectories, so debate alone does not improve expected correctness, and biasing updates toward correct signals helps — [arXiv](https://arxiv.org/abs/2508.17536v1); [NeurIPS](https://neurips.cc/virtual/2025/poster/116557)
- Cemri et al., "Why Do Multi-Agent LLM Systems Fail?" (arXiv 2503.13657; NeurIPS 2025): MAST taxonomy with 14 failure modes in 3 categories (system design issues, inter-agent misalignment, task verification). Built from expert annotation (3 annotators reached Cohen's kappa 0.88 on 15 traces; the NeurIPS abstract says 150 traces). LLM-as-judge annotator: kappa 0.77 vs humans, 0.79 on 2 unseen systems. MAST-Data: 1,600+ traces over 7 frameworks — [arXiv HTML v3](https://arxiv.org/html/2503.13657v3); [NeurIPS](https://neurips.cc/virtual/2025/poster/121528) (via search summary; per-mode percentages not verified because the full text timed out)

### Inferences
- dtv8 should include, or at least discuss, a **no-debate baseline** (single strongest model, or majority vote of the members' independent first answers). Reviewers will ask about it given Choi et al. and Zhang et al. If cost forbids it, the "vote agreement" secondary can be computed against round-0 votes as a cheap proxy (did debate change anything?).
- MAST gives a ready coding scheme for dtv8's "fallback rate" and failure analysis. Coding D8 failures (e.g. misunderstanding, ignored input, premature termination) with MAST categories, with a kappa reported, would make a negative result more informative ("D8 increased inter-agent misalignment failures").
- Smit et al. is a template for reporting: accuracy-vs-cost and accuracy-vs-time scatter plots per arm.

### Gaps
- MAST per-mode prevalence percentages were not retrieved.
- Smit et al.'s actual time-per-question numbers were not extracted.

## Methodology: sample sizes, benchmarks, latency reporting, statistics, preregistration

### Takeaway
Typical MAD papers use 50 to about 1,300 items per benchmark (often about 100), 1-4 models, and rarely report CIs or significance tests. Current best practice (Miller 2024) is paired, question-level analysis with standard errors, clustered when items share a task. With 12 paired tasks, dtv8 can detect only large effects, so it should state that up front, preregister, and use repeats within each task to tighten estimates.

### Cited Findings
- Benchmarks commonly used: Arithmetic, GSM8K, MMLU, chess, biographies (Du et al.: [ar5iv](https://ar5iv.labs.arxiv.org/html/2305.14325)); Arithmetic, GSM8K, MMLU, MATH, GPQA (GroupDebate: [arXiv](https://arxiv.org/abs/2409.14051v2)); MedQA, PubMedQA, MMLU, CosmosQA, CIAR, GPQA, Chess (Smit et al.: [arXiv HTML](https://arxiv.org/html/2311.17371)); 9 benchmarks (Zhang et al.: [arXiv HTML](https://arxiv.org/html/2502.08788v3)); 7 NLP benchmarks (Choi et al.: [arXiv](https://arxiv.org/abs/2508.17536v1))
- Item counts: about 100 per task (Du et al.); 50-1,273 per task (Smit et al.) — sources as above
- Latency reporting: Smit et al. is the main MAD example, with accuracy vs time per question and tokens per question in the appendix and $ cost in the main figure — [arXiv HTML](https://arxiv.org/html/2311.17371). Efficiency papers report tokens or $ (GroupDebate, S2-MAD, AgentPrune, Optima: links above).
- Statistics in MAD papers: Smit et al. report no CIs or tests (box plots, best/median config) — [arXiv HTML](https://arxiv.org/html/2311.17371). Du et al. report ± values without a stated definition in the text I saw — [ar5iv](https://ar5iv.labs.arxiv.org/html/2305.14325)
- Miller (Anthropic), "Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations" (arXiv 2411.00640, Nov 2024): treat questions as a sample from a super-population and report a standard error with each mean. **When comparing two systems, analyze question-level paired differences**, use clustered SEs when questions are grouped, and plan sample size by power analysis. Implemented in the Python `errorbars` package (paired t-tests, clustered SEs) and the R package `evaluatellm` (cluster-robust SEs, power calculations) — [arXiv](https://arxiv.org/abs/2411.00640v1); [CRAN evaluatellm](https://cran.r-project.org/web/packages/evaluatellm/readme/README.html); [PyPI errorbars](https://pypi.org/project/errorbars/)
- Hyperparameter sensitivity: MAD results vary strongly with protocol settings, so fix them in advance or tune on held-out data — Smit et al. [arXiv HTML](https://arxiv.org/html/2311.17371)
- Preregistration: I found no MAD paper that was preregistered [gap; not searched exhaustively].

### Inferences (own calculations and recommendations; not from a source)
- **Power with n = 12 pairs.** An exact sign or Wilcoxon signed-rank test on 12 pairs has a minimum two-sided p of 2/4096 ≈ 0.0005. For the sign test, 10/12 pairs favoring one arm gives two-sided p ≈ 0.039, and 9/12 gives p ≈ 0.146 (not significant). So only a consistent, large effect (≥10 of 12 tasks) is detectable. With 3 arms there are 3 pairwise comparisons, and with Holm correction the first test needs p < 0.0167, i.e. 11/12 (two-sided p ≈ 0.0063).
- **Ways to raise power without more tasks:** (1) Run k ≥ 3 repeats per task x arm, take the per-task median wall time, and analyze log-ratio paired differences (D8/English) per task. Repeats cut within-task noise but do not add independent units, so use task-clustered SEs (Miller). (2) Use log wall time and report the geometric-mean ratio with a 95% CI (paired t on log ratios, or Hodges-Lehmann with a Wilcoxon CI). (3) Randomize and counterbalance arm order within each task and interleave runs in time, because API latency drifts with time of day and load. This is a major confound for a wall-time endpoint. (4) Log per-call server latency vs queue/retry time separately, so fallbacks and rate limits don't masquerade as language effects.
- **Preregister** (OSF or a timestamped Git commit) the primary endpoint, test, alpha, Holm correction, exclusion rules (what counts as a "completed debate"), and the smallest effect of interest. Then a null result becomes an **equivalence/bounds** statement, e.g. "90% CI on the D8/English wall-time ratio was [0.9, 1.15], excluding the ≥25% speedup hypothesized". TOST equivalence framing is standard for publishable nulls.
- **Report as in Smit et al.:** per-arm accuracy/quality vs cost and vs time scatter, prompt, completion and thinking tokens separately (per the 2609.05933 warning), $ cost, fallback rate, and MAST-coded failures with kappa.
- **Baselines reviewers will expect:** terse English (already planned; it isolates "shorter" from "invented"), and ideally a round-0 majority-vote or no-debate reference (Choi et al.; Zhang et al.).
- **Frame the contribution** as an efficiency/protocol study across heterogeneous vendors. Heterogeneity is endorsed by Zhang et al., and ReConcile provides precedent. Do not frame it as accuracy SOTA. A null fits the existing negative-results literature (Smit, Wang, Zhang, Choi).

### Gaps
- No source found giving a field-specific "recommended minimum sample size" for paired LLM-team comparisons. The power figures above are my own binomial calculations.
- How comparable papers measure wall-clock latency under API rate limits (e.g. excluding queue time) was not found in the literature searched.
- Whether any MAD or agent-communication paper used preregistration was not established.
