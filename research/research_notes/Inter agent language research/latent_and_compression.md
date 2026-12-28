# Latent communication and message/prompt compression between LLM agents (for dtv8 / D8)

Scope note: notes collected 2026-12-27 from web search result pages and abstract/listing pages. Most numbers are
the authors' own headline (abstract-level) claims; full result tables were NOT opened unless stated. Two direct
arXiv fetches timed out, so several figures rest on search-engine summaries of arXiv/ACL/NeurIPS pages. Items marked
[not verified] were not confirmed on a primary page.

## Q1. Latent communication (CIPHER, LatentMAS, thought communication, KV-cache sharing, C2C, DroidSpeak): gains and requirements

### Takeaway
Latent/embedding/KV-cache communication gives real gains (LatentMAS: 70.8-83.7% fewer output tokens, 4-4.3x end-to-end speedup, up to +14.6% accuracy; C2C: ~2x latency speedup, +3-5% over text), but every method found needs white-box access to hidden states, embeddings or KV caches, and nearly all need the same model, the same architecture, or a trained projector per model pair. None is usable with black-box CLI/API members (Claude, Grok, Gemini, ChatGPT).

### Cited Findings
- **CIPHER** - Chau Pham et al., "Let Models Speak Ciphers: Multiagent Debate through Embeddings", ICLR 2024. Replaces token sampling with the expectation of output embeddings over the vocabulary, so the debater passes its whole belief distribution, not one sampled token. — [ICLR 2024 proceedings](https://proceedings.iclr.cc/paper_files/paper/2024/hash/e444859b2a22df6b56af9381ad1e9480-Abstract-Conference.html); [arXiv 2310.06272](https://arxiv.org/abs/2310.06272v1)
  - Evaluated with open models (LLaMA-65B, LLaMA2-70B) on five reasoning datasets; on GSM8K the extra gain over natural-language debate is reported as 0.5% to 3.5% across models. Gains are accuracy gains, not speed gains. — [arXiv 2310.06272 (html)](https://arxiv.org/html/2310.06272v2)
  - Requires a shared tokenizer/vocabulary: with different embedding tables the receiver re-weights using its own embeddings over the shared vocabulary. Needs logits/embeddings access (white-box). — [arXiv 2310.06272](https://arxiv.org/pdf/2310.06272)
- **LatentMAS** - Jiaru Zou, Xiyuan Yang, Ruizhong Qiu, Gaotang Li, Katherine Tieu, Pan Lu, Ke Shen, Hanghang Tong, Yejin Choi, Jingrui He, James Zou, Mengdi Wang, Ling Yang, "Latent Collaboration in Multi-Agent Systems", arXiv 2511.20639 (Nov 2025); ICML 2026 (PMLR vol. 306, spotlight). — [HF papers page](https://huggingface.co/papers/2511.20639); [PMLR](https://proceedings.mlr.press/v306/zou26k.html); [ICML 2026](https://icml.cc/virtual/2026/spotlight/84613)
  - Training-free; agents "think" by auto-regressively producing last-layer hidden states and pass them via a shared latent working memory (layer-wise KV caches). — [arXiv 2511.20639](https://arxiv.org/abs/2511.20639)
  - Abstract figures: up to 14.6% higher accuracy, 70.8%-83.7% fewer output tokens, 4x-4.3x faster end-to-end inference, across 9 benchmarks (math, science, commonsense, code). Models: Qwen3-4B, 8B, 14B. — [HF papers page](https://huggingface.co/papers/2511.20639)
  - Requirement: KV-cache handoff between agents implies same model (homogeneous agents) with full inference-stack access. [heterogeneous-model support not verified; full paper not opened]
- **Thought Communication** - Yujia Zheng, Zhuokai Zhao, Zijian Li, Yaqi Xie, Mingze Gao, Lizhu Zhang, Kun Zhang, "Thought Communication in Multiagent Collaboration", NeurIPS 2025 (spotlight), arXiv 2510.20733. Agents exchange latent "thoughts" extracted from their hidden states; proves identifiability of shared vs private latent thoughts in a nonparametric setting. — [NeurIPS 2025 proceedings](https://papers.nips.cc/paper_files/paper/2025/hash/b2b502c3629beadda06311386d2c6f73-Abstract-Conference.html); [arXiv](https://arxiv.org/abs/2510.20733v1)
  - No specific speed/token numbers found in abstract-level sources (see Gaps). Needs model internals.
- **Cache-to-Cache (C2C)** - Tianyu Fu, Zihan Min et al., "Cache-to-Cache: Direct Semantic Communication Between Large Language Models", ICLR 2026, arXiv 2510.03215. A trained neural projector + learned gate fuses a Sharer model's KV cache into a Receiver model's cache; both LLMs frozen. — [ICLR 2026 proceedings](https://proceedings.iclr.cc/paper_files/paper/2026/hash/474ada926b331d78f06d95e8913111cc-Abstract-Conference.html); [arXiv](https://arxiv.org/html/2510.03215v1); [code](https://github.com/thu-nics/C2C)
  - Reported: +8.5-10.5% average accuracy over individual models, +3.0-5.0% over text communication, ~2.0x average latency speedup. — [arXiv 2510.03215](https://arxiv.org/pdf/2510.03215)
  - Works across DIFFERENT open models, but only with a projector trained per model pair and an inference stack exposing the KV cache; a follow-up reports 956 MB adapter overhead for a 1.1B pair. — [Latent Cache Flow, arXiv 2605.22863](https://arxiv.org/pdf/2605.22863) [follow-up not opened]
- **DroidSpeak** - Yuhan Liu et al., "DroidSpeak: KV Cache Sharing for Cross-LLM Communication and Multi-LLM Serving", arXiv 2411.02820; NSDI '26. Reuses one LLM's KV cache in another LLM of the SAME architecture (e.g. fine-tuned variants), recomputing only a few profiled "critical" layers. Built on vLLM + LMCache. — [arXiv](https://arxiv.org/abs/2411.02820); [USENIX NSDI '26](https://www.usenix.org/node/316101); [Microsoft Research](https://www.microsoft.com/en-us/research/publication/droidspeak-kv-cache-sharing-for-efficient-multi-llm-serving/)
  - Numbers differ by version: arXiv v3 abstract "up to 3x throughput, 2.6x faster prefill"; MSR page / NSDI prepub "up to 4x throughput, ~3.1x faster prefill (TTFT)", negligible accuracy loss. — [arXiv v3](https://arxiv.org/abs/2411.02820v3); contrasted with [NSDI prepub](https://www.usenix.org/system/files/conference/nsdi26/nsdi26spring_liu-yuhan_prepub.pdf)
  - Note: gains are prefill/serving speed, not fewer generated tokens.

### Inferences
- Applicability split for dtv8: black-box members (Claude, Grok, Gemini, ChatGPT via CLI/API) expose only text (some APIs expose top-k logprobs, none expose hidden states or KV cache), so CIPHER/LatentMAS/C2C/DroidSpeak/thought communication are impossible for them. They are only usable among local open-weights members (e.g. two Qwen/Llama seats served by the same vLLM instance).
- The big latent speedups (LatentMAS 4x) come mainly from not decoding text at all (fewer output tokens). A text language like D8 can only capture the part of that gain that comes from shorter outputs; it cannot capture the "no decoding" part.
- For a paper, latent methods are the "upper bound / related work" for heterogeneous text-only teams, not a competing arm, since mixed-vendor teams cannot run them.

### Gaps
- LatentMAS full paper (arXiv fetch timed out): whether it supports mixed model families; the "70-80% fewer tokens, 4x" community comment matches the abstract but the per-benchmark tables were not read.
- Thought Communication: no quantitative speed/token figures found.
- No paper found that does latent communication between closed API models.

## Q2. Prompt / message compression (LLMLingua family, Selective Context, gist tokens, AutoCompressor, 500xCompressor) and inter-agent message pruning (AgentPrune, Optima, sparse debate)

### Takeaway
Hard-prompt compressors (Selective Context, LLMLingua, LLMLingua-2) work on black-box targets because they only delete tokens before sending text; they reach 2x-20x input compression, but end-to-end latency gains are smaller than the ratio (LLMLingua-2: 2-5x compression -> 1.6-2.9x latency). Soft-prompt methods (gist tokens, AutoCompressor, 500xCompressor) reach 26x-480x but need white-box fine-tuning and lose quality (500xCompressor keeps 62-73% of capability). For multi-agent talk specifically, the largest measured savings come from sending fewer messages (topology pruning, skipping rounds) rather than shorter wording: AgentPrune 28.1-72.8% token reduction, sparse debate >40% input-token cut, S2-MAD up to 94.5%; Optima (trained) up to 90% fewer tokens.

### Cited Findings
**Hard (text-level) prompt compression: works with black-box targets**
- **Selective Context** - Yucheng Li, Bo Dong, Frank Guerin, Chenghua Lin, "Compressing Context to Enhance Inference Efficiency of Large Language Models", EMNLP 2023 (pp. 6342-6353). Drops low self-information tokens/phrases/sentences, scored by a small causal LM. Reports reduced memory and latency with comparable performance on arXiv papers, BBC News, ShareGPT. — [ACL Anthology 2023.emnlp-main.391](https://aclanthology.org/2023.emnlp-main.391)
  - The tool's default reduce_ratio is 0.5; a paper-level "50%" figure was NOT confirmed. — [PyPI](https://pypi.org/project/selective-context/0.1.3); [GitHub](https://github.com/liyucheng09/Selective_Context)
- **LLMLingua** - Huiqiang Jiang et al., "LLMLingua: Compressing Prompts for Accelerated Inference of Large Language Models", EMNLP 2023. Coarse-to-fine budget-controlled token dropping using a small LM; up to 20x compression with little loss (GSM8K, BBH, ShareGPT, Arxiv-March23). — [arXiv 2310.05736](https://arxiv.org/abs/2310.05736v2)
  - Example: 2,366-token prompt -> 117 tokens (~20x) with almost unchanged performance; ~1.5-point loss at 20x per a Microsoft summary. — [MSR blog](https://www.microsoft.com/en-us/research/blog/llmlingua-innovating-llm-efficiency-with-prompt-compression/); [MSR page](https://www.microsoft.com/en-us/research/?p=987321)
- **LongLLMLingua** - query-aware compression for long contexts; Microsoft reports +17.1% performance at 4x compression. Venue and exact tables [not verified]. — [MSR LLMLingua project page](https://www.microsoft.com/en-us/research/project/llmlingua/)
- **LLMLingua-2** - Zhuoshi Pan et al., "LLMLingua-2: Data Distillation for Efficient and Faithful Task-Agnostic Prompt Compression", Findings of ACL 2024 (pp. 963-981). Token keep/drop classification with a BERT-level encoder (XLM-RoBERTa-large, mBERT) trained on GPT-4-distilled data. 3x-6x faster than earlier compressors; 2x-5x compression; 1.6x-2.9x end-to-end latency speedup. — [ACL Anthology 2024.findings-acl.57](https://aclanthology.org/2024.findings-acl.57); [arXiv 2403.12968](https://arxiv.org/abs/2403.12968)

**Soft (learned-token) compression: needs model weights**
- **Gist tokens** - Jesse Mu, Xiang Lisa Li, Noah Goodman, "Learning to Compress Prompts with Gist Tokens", NeurIPS 2023. Up to 26x prompt compression, up to 40% FLOPs reduction, but only 4.2% wall-time speedup; tested on LLaMA-7B and FLAN-T5-XXL; trained by changing attention masks during instruction tuning. — [NeurIPS 2023 proceedings](https://proceedings.neurips.cc/paper_files/paper/2023/hash/3d77c6dcc7f143aa2154e7f4d5e22d68-Abstract.html); [arXiv 2304.08467](https://arxiv.org/abs/2304.08467v3)
- A comprehensive study of gist-token compression reports a "compression bottleneck": models do not treat gist tokens as equivalent to the uncompressed context. — [arXiv 2412.17483](https://arxiv.org/pdf/2412.17483) [abstract-level only]
- **500xCompressor** - Zongqian Li et al. [author list not verified], "500xCompressor: Generalized Prompt Compression for Large Language Models", ACL 2025 (long). ~0.3% extra parameters; compression 6x-480x (preprint) / 6x-500x (ACL); keeps 62.26-72.89% of the model's capability vs uncompressed prompts; 27-90% less computation and 55-83% memory saving when generating 100-400 tokens. — [ACL Anthology 2025.acl-long.1219](https://aclanthology.org/2025.acl-long.1219); [arXiv 2408.03094](https://arxiv.org/abs/2408.03094v1)
- **AutoCompressor** - Chevalier et al., "Adapting Language Models to Compress Contexts", EMNLP 2023 [not verified; no primary page opened]. Grouped with GIST and ICAE as soft-prompt methods by the 500xCompressor paper. — [arXiv 2408.03094](https://arxiv.org/html/2408.03094v1)

**Inter-agent message compression / pruning**
- **AgentPrune** - Guibin Zhang et al., "Cut the Crap: An Economical Communication Pipeline for LLM-based Multi-Agent Systems", ICLR 2025. One-shot pruning of the spatial-temporal message-passing graph. MMLU: comparable accuracy at $5.6 vs $43.7 for SOTA topologies; 28.1%-72.8% token reduction when plugged into AutoGen and GPTSwarm; +3.5-10.8% robustness under agent attacks. — [ICLR 2025 proceedings](https://proceedings.iclr.cc/paper_files/paper/2025/hash/bbc461518c59a2a8d64e70e2c38c4a0e-Abstract-Conference.html); [arXiv 2410.02506](https://arxiv.org/abs/2410.02506v1)
  - Caution: a 2026 re-evaluation reports learned pruning often gives only limited advantage over matched RANDOM pruning; AgentPrune results varied by topology/benchmark, some cells showing accuracy drops. — [Rethinking the Evaluation of Efficiency Methods for Multi-Agent Systems, arXiv 2609.05933](https://arxiv.org/pdf/2609.05933) [not opened; search summary only]
- **Optima** - Weize Chen et al. [author list not verified], "Optima: Optimizing Effectiveness and Efficiency for LLM-Based Multi-Agent System", Findings of ACL 2025. Iterative generate-rank-select-train (SFT, DPO, hybrid) with a reward balancing task performance, token efficiency and readability of messages. Llama 3 8B: up to 90% fewer tokens and up to 2.8x task performance vs single-agent and vanilla MAS; on information-heavy tasks 2.8x gain with <10% of tokens. — [ACL Anthology 2025.findings-acl.601](https://aclanthology.org/2025.findings-acl.601); [arXiv 2410.08115](https://arxiv.org/abs/2410.08115)
  - Relevant to D8: Optima explicitly keeps a readability term in the reward, i.e. it trains agents toward terse but still readable messages, not an opaque code. — [arXiv 2410.08115](https://arxiv.org/abs/2410.08115v2)
- **Sparse debate topology** - Yunxuan Li et al. [authors not fully verified], "Improving Multi-Agent Debate with Sparse Communication Topology", Findings of EMNLP 2024 (Google). Neighbor-connected debate cut average input token cost by >40% on reasoning tasks, with MATH accuracy ~+2% and GSM8K unchanged. — [ACL Anthology 2024.findings-emnlp.427](https://aclanthology.org/2024.findings-emnlp.427/); [Google Research](https://research.google/pubs/improving-multi-agent-debate-with-sparse-communication-topology/)
- **S2-MAD** - "S²-MAD: Breaking the Token Barrier to Enhance Multi-Agent Debate Efficiency", arXiv 2502.04790: agents skip rounds when they have little to add; up to 94.5% token reduction vs MAD, 90.2% vs MAD-Sparse. [venue not verified] — [arXiv 2502.04790](https://arxiv.org/pdf/2502.04790)
- Related, not opened: AgentDropout (arXiv 2503.18891), Agent-GSPO (arXiv 2510.22477), DySCo dynamic topology (arXiv 2606.01828). [not verified] — [AgentDropout](https://arxiv.org/pdf/2503.18891); [Agent-GSPO](https://arxiv.org/pdf/2510.22477); [DySCo](https://arxiv.org/html/2606.01828)

### Inferences
- Compression ratio != wall-time ratio. Gist tokens: 26x compression / 40% FLOPs but 4.2% wall time; LLMLingua-2: 2-5x compression -> 1.6-2.9x latency (and that is in long-prompt settings). Input (prefill) tokens are cheap relative to decoded output tokens, so a D8 that mainly shrinks the *reading* side will gain much less wall time than its token ratio suggests. The dtv8 paper should report tokens in/out separately and wall time, as planned.
- LLMLingua-style output is ungrammatical "telegraphese" that black-box GPT-class models still understand; this is the closest published evidence that a dense non-English text code can be read by black-box models. It is a natural baseline arm ("LLMLingua-2-compressed English") alongside terse-English.
- Biggest multi-agent savings come from WHO talks and WHEN (topology, skipping rounds), not from how densely they write. These are orthogonal to D8 and could be combined; they also confound comparisons if round counts differ between arms, so the protocol (rounds, fan-out) must be fixed across English / D8 / terse-English arms.
- The AgentPrune vs random-pruning re-evaluation suggests the paper should include a cheap/naive baseline (e.g. terse-English, or random truncation) to show D8 beats "just say less".

### Gaps
- No primary source found measuring an invented dense language for inter-agent talk. Tokenizer effect is unmeasured here: invented words/symbols may split into MORE BPE tokens per meaning than English, eating the savings (my inference; should be measured per model tokenizer in dtv8).
- AutoCompressor numbers not obtained; LongLLMLingua tables and venue not verified.
- No study found measuring wall time of compressed inter-agent messages across mixed-vendor CLI models.

## Q3. Reasoning-length compression relevant to speed (chain of draft, concise CoT, token-budget-aware reasoning)

### Takeaway
Shortening what each model WRITES gives the most direct wall-time savings for black-box members: Chain of Draft uses as little as 7.6% of CoT tokens with similar accuracy; Concise CoT cut response length 48.7% (GPT-3.5/GPT-4) with negligible loss except math on GPT-3.5 (-27.7%); TALE-EP cut ~67% of tokens with <3% accuracy drop. All are prompt-only and work through CLI/API. Models do not always obey tight budgets.

### Cited Findings
- **Chain of Draft (CoD)** - Silei Xu, Wenhao Xie, Lingxiao Zhao, Pengcheng He [authors not fully verified], "Chain of Draft: Thinking Faster by Writing Less", arXiv 2502.18600 (Zoom, 2025). Each reasoning step limited to ~5 words. Matches or beats CoT accuracy while using as little as 7.6% of CoT tokens. [venue not verified] — [arXiv 2502.18600](https://arxiv.org/abs/2502.18600v2)
  - GSM8K: 91.4% (CoD) vs 95.3% (CoT) with up to 92.1% fewer output tokens and roughly halved latency on several models (secondary summary; check paper tables). — [HF papers](https://huggingface.co/papers/2502.18600); [AWS blog](https://aws.amazon.com/blogs/machine-learning/move-beyond-chain-of-thought-with-chain-of-draft-on-amazon-bedrock)
  - Limitation: not a drop-in CoT replacement; weaker in some settings. — [HF papers discussion](https://huggingface.co/papers/2502.18600)
- **Concise CoT (CCoT)** - Matthew Renze, Erhan Guven, "The Benefits of a Concise Chain of Thought on Problem-Solving in Large Language Models", arXiv 2401.05618 (2024). Response length -48.70% for GPT-3.5 and GPT-4, negligible performance impact overall; but math on GPT-3.5 -27.69%; average per-token cost -22.67%. [venue not verified] — [arXiv 2401.05618](https://arxiv.org/abs/2401.05618v3)
- "How Well do LLMs Compress Their Own Chain-of-Thought?" (arXiv 2503.01141): telling a model "be concise" / "use at most 100 words" shortens output with varying accuracy degradation. — [arXiv 2503.01141](https://arxiv.org/html/2503.01141v2)
- **TALE** - Tingxu Han et al. [authors not fully verified], "Token-Budget-Aware LLM Reasoning", Findings of ACL 2025. TALE-EP (estimate budget, put it in prompt) ~67% output-token reduction with <3% accuracy drop; TALE-PT (post-training) ~50%. Example: budget of 50 tokens cut CoT from 258 to 86 output tokens. "Token elasticity": a too-tight budget (10 tokens) backfires, giving 157 tokens. — [ACL Anthology 2025.findings-acl.1274](https://aclanthology.org/2025.findings-acl.1274); [arXiv 2412.18547](https://arxiv.org/html/2412.18547v5)

### Inferences
- These methods shrink decoded output, which dominates latency, so they are the strongest "terse-English" baseline for the D8 paper. A D8 arm must beat CoD/CCoT/TALE-style terse instructions, not just verbose English, to claim a speed win from the language itself.
- Token elasticity (TALE) and CoD's budget non-adherence warn that over-tight D8 rules may make models write MORE (or fail format), so D8 compliance and actual output-token counts should be logged per turn.
- Accuracy cost is task-dependent (math hit hardest in CCoT); the dtv8 evaluation needs a quality endpoint next to wall time.

### Gaps
- Latency numbers for CoD on reasoning models with hidden thinking (Claude extended thinking, Grok reasoning) were not found; hidden reasoning tokens may not respond to visible-text brevity instructions.
- No data found on these methods inside multi-agent debate specifically.

## Q4. Which methods apply to black-box CLI members (Claude, Grok) vs open-weights local models?

### Takeaway
Black-box (text-only) members can use: terse/concise prompting (CoD, CCoT, TALE-EP), hard prompt compression run on the sender side (Selective Context, LLMLingua, LLMLingua-2, which use a separate small local model), and communication-topology pruning (sparse debate, AgentPrune, S2-MAD). Only open-weights local members can use latent methods (CIPHER, LatentMAS, thought communication, C2C, DroidSpeak), soft compression (gist, AutoCompressor, 500xCompressor) or training-based message optimization (Optima, TALE-PT).

### Cited Findings
- LLMLingua-2 compresses with a small encoder independent of the target LLM (task-agnostic, distilled from GPT-4), so the target can be any API model. — [ACL Anthology 2024.findings-acl.57](https://aclanthology.org/2024.findings-acl.57)
- AgentPrune is a pipeline-level graph change tested inside AutoGen and GPTSwarm, independent of model internals. — [arXiv 2410.02506](https://arxiv.org/abs/2410.02506v1)
- CoD, CCoT and TALE-EP are prompt-only and were evaluated on API models (CCoT on GPT-3.5/GPT-4). — [arXiv 2401.05618](https://arxiv.org/abs/2401.05618v3); [arXiv 2502.18600](https://arxiv.org/abs/2502.18600v2); [arXiv 2412.18547](https://arxiv.org/html/2412.18547v5)
- CIPHER needs output embeddings and a shared vocabulary; LatentMAS needs hidden states/KV caches; C2C needs KV caches and a per-pair trained projector; DroidSpeak needs same architecture. — [CIPHER](https://arxiv.org/pdf/2310.06272); [LatentMAS](https://arxiv.org/abs/2511.20639); [C2C](https://arxiv.org/html/2510.03215v1); [DroidSpeak](https://arxiv.org/abs/2411.02820)
- Gist tokens need fine-tuning with modified attention masks; 500xCompressor adds trained parameters (~0.3%). — [Gist](https://arxiv.org/abs/2304.08467v3); [500xCompressor](https://arxiv.org/abs/2408.03094v1)
- Optima trains the agents' model (Llama 3 8B). — [arXiv 2410.08115](https://arxiv.org/abs/2410.08115)

### Inferences
- For the mixed-vendor dtv8 team, D8 is in the same family as LLMLingua output and CoD: a text code readable by any model. That is its main advantage over latent methods (works with Claude/Grok/Gemini). It cannot match latent speedups because every model still decodes text.
- Suggested paper arms consistent with the literature: (1) English, (2) terse-English (CoD/CCoT-style instruction), (3) D8, optionally (4) LLMLingua-2-compressed English messages, with round count and topology held fixed; endpoints: wall time (primary), input/output tokens per member tokenizer, task quality, D8 format compliance.
- A local open-weights pair could host a small latent-communication side experiment (e.g. LatentMAS with Qwen3) as an upper-bound reference, but it would not be comparable to the mixed-vendor arms.

### Gaps
- Whether Claude/Grok CLIs honour very terse output styles inside their hidden reasoning was not researched.
- No published head-to-head of invented-language vs terse-English vs English for inter-agent wall time was found; this appears to be the open gap the dtv8 paper would fill (based on absence in these searches, not a systematic review).
