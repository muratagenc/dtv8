I'll start by reading the context files and global rules, then search for the studies and protocols you listed.

The skill wants notes and a report written to disk; this request is read-only, so I’ll research with web search and fetch and keep the write-up in chat. Next I’ll open the search tools and start on the four topic areas.

Several 2025–2026 papers look directly relevant to D8. I’ll open the primary pages and pull authors, venues, and the measured numbers before writing anything up.

Prior work already shows that shorter agent messages can cut tokens, and that debate often loses to cheaper baselines once cost is matched. The closest comparisons for dtv8 are textual compression studies with a terse-English control, measured on wall time as well as tokens.

## 1. Compressed or non-human agent languages

**Let Models Speak Ciphers (CIPHER).** Chau Pham et al., ICLR 2024. https://proceedings.iclr.cc/paper_files/paper/2024/hash/e444859b2a22df6b56af9381ad1e9480-Abstract-Conference.html  
Agents pass a probability-weighted embedding instead of a sampled token. Debate accuracy rose 0.5–5.0% over natural-language debate on five reasoning tasks. Models must share a tokenizer. Relevance: this is the embedding “language” line. dtv8 stays in text because Claude, Gemini, and local models do not share embeddings. CIPHER reports accuracy, not wall time.

**Latent Collaboration in Multi-Agent Systems (LatentMAS).** Jiaru Zou et al., arXiv:2511.20639 (2025); ICML 2026, https://proceedings.mlr.press/v306/zou26k.html  
Latent thoughts plus KV-cache transfer: up to 14.6% higher accuracy, 70.8–83.7% fewer output tokens, 4–4.3× faster inference on 9 benchmarks. Relevance: the speed claim the owner wants, on open models with shared hidden states. dtv8 cannot use this path on mixed APIs. Cite it as the upper bound a text code cannot reach.

**Cache-to-Cache.** Tianyu Fu et al., arXiv:2510.03215 (2025); code notes ICLR 2026. https://arxiv.org/abs/2510.03215  
KV-cache fusion beat text communication by about 3.1–5.4% accuracy, with about 2.5× lower latency. Same constraint: model internals, not a portable ASCII code.

**Beyond Natural Language (AutoForm).** Weize Chen et al., Findings of EMNLP 2024. https://aclanthology.org/2024.findings-emnlp.623/  
Models choose code, JSON, or logic for talk. Multi-agent tokens fell by up to 72.7% (HotpotQA, GPT-4 with GPT-3.5) while answer quality held. Their formats were shorter than KQML (115 vs 313.8 tokens in one HotpotQA case). Relevance: closest published precedent for a structured agent dialect. ELPAC later found AutoForm sometimes *increased* tokens (see below), so a format win is model-dependent.

**Large Language Models Do Not Always Need Readable Language (BabelTele).** Jiayi Zhu et al., arXiv:2606.19857, 18 Jun 2026. https://arxiv.org/abs/2606.19857  
Prompted dense, low-readability text kept 99.5% semantic fidelity at 27.9% of original length. In two-agent DeepResearch Bench runs, tokens fell 38.96% (Gemini 3.1 Pro pair, score 96.6% of baseline) and 44.21% (Gemini with GPT-5.4, score 99.7%). Stronger compression often raised the reader’s chain-of-thought tokens. Relevance: nearest match to D8. Their score is relative to uncompressed talk. dtv8’s atom keep-rate and English transcript are stricter. The CoT finding matters because dtv8 output is only 5.4% of Claude tokens: a shorter message can still slow the reader.

**EcoLANG.** Xinyi Mou et al., Findings of EMNLP 2025. https://aclanthology.org/2025.findings-emnlp.284/  
Induced compact vocabulary and sentence patterns cut tokens by over 20% in social simulations, with simulation scores close to the English baseline. Relevance: evolved shorthand, still mostly readable. Weaker compression than BabelTele.

**Learning Efficient Linguistic Protocols (ELPAC).** Zheng Wei Lim and Ivan Titov, arXiv:2612.39676, 23 Dec 2026. https://arxiv.org/abs/2612.39676  
Learned *readable* protocols cut output tokens 64% on average, with a 4.1% in-distribution score drop and a 12.0% out-of-distribution gain. On Gemma 4, AutoForm used 75–135% of baseline tokens depending on task; on Qwen3 8B, AutoForm bargaining used 172% of baseline tokens. Relevance: terse readable English can beat a fancy format. This is the paper that justifies the terse-English arm.

**LLMLingua.** Huiqiang Jiang et al., EMNLP 2023. https://aclanthology.org/2023.emnlp-main.825/  
Up to 20× prompt compression on GSM8K: 77.33 exact match vs 78.85 full-shot, 117 vs 2,366 tokens. **LongLLMLingua**, Jiang et al., ACL 2024: up to +21.4% on NaturalQuestions at about 4× fewer tokens, and 1.4–2.6× lower latency on ~10k-token prompts. **LLMLingua-2**, Zhuoshi Pan et al., Findings of ACL 2024: 2–5× compression, 1.6–2.9× end-to-end speedup. Relevance: compression can save wall time, and deleting the wrong tokens destroys accuracy. D8’s 100% atom rule is the same constraint. These methods compress prompts for one model; they do not define a debate language.

**Searching for Structure.** Tom Kouwenhoven, Max Peeperkorn, Tessa Verhoef, COLING 2025. https://aclanthology.org/2025.coling-main.667/  
Llama agents in a referential game grew more structured signals, and the signals grew *longer*. Success stayed around 70–75%. Relevance: without an explicit length pressure, LLM “languages” need not get denser. D8 has to be designed and token-counted.

**Gibberlink.** Boris Starkov and Anton Pidkuiko, ElevenLabs hackathon, Feb 2025. https://github.com/PennyroyalTea/gibberlink and https://elevenlabs.io/blog/what-happens-when-two-ai-voice-assistants-have-a-conversation  
Two voice agents switch from English to ggwave tones (8–16 bytes/sec) after recognizing each other. No controlled token or quality table in the sources opened. Relevance: protocol switch after peer detection, plus a human-readable transcript. The channel is audio, so the speed story does not transfer to dtv8’s text debates.

**Deal or No Deal?** Mike Lewis et al., arXiv:1706.05125, 2017. https://arxiv.org/abs/1706.05125  
Negotiation agents rewarded only for deals drifted into repetitive non-English shorthand. Meta’s 2017 post says later training restored human-like English. No efficiency measurement of that shorthand was in the pages opened. Relevance: historical “AI language” story. The drift was a reward bug, not a bandwidth win.

**Machine-Native Agent Communication.** Franco De Waal, preprint, June 2026. https://francodewaal.com/machine-native-agent-communication.pdf  
Compares plain English, terse English, JSON, and a fixed-verb code on gpt-4o-mini and gpt-5.4-mini. One compressed design failed (6,551 tokens, 60% accuracy); a revised design hit 1,044 tokens and 100% on the same task. Relevance: includes the terse-English control dtv8 needs. Treat as a preprint, not a venue paper.

**Protocol Compression Changes Which Party Pays.** Janghoon Lee (Redrob), arXiv:2609.06129, 5 Sep 2026. https://arxiv.org/abs/2609.06129  
Across six vendors, compression changed which side paid. Negotiated sessions cost 52% of the English total because they ended sooner; break-even was 20–70 turns, above the English sessions observed. The abstract says earlier work found compression can raise tokens 8–11% when parse failures force retries. That earlier study was not opened here. Relevance: mixed tokenizers, retries, and cache hits can erase a shorter code. dtv8’s fallback-after-two-failures rule is the right guard, and token counts must be per member.

## 2. Agent protocols

**KQML.** Tim Finin, Richard Fritzson, Don McKay, Robin McEntire, CIKM 1994. https://dl.acm.org/doi/10.1145/191246.191322  
Speech-act performatives for knowledge sharing. No LLM token study. History only.

**FIPA ACL.** FIPA Communicative Act Library, SC00037J, 3 Dec 2002. https://www.fipa.org/specs/fipa00037/SC00037J.html  
22 communicative acts with formal semantics. AutoForm notes LLM-chosen formats resemble this style and are shorter.

**MCP.** Anthropic, 25 Nov 2024. https://www.anthropic.com/news/model-context-protocol and https://modelcontextprotocol.io/specification/2024-11-05  
JSON-RPC for tools, resources, and prompts. Agent-to-tool, not a dense debate language.

**A2A.** Google, 9 Apr 2025; Linux Foundation project 23 Jun 2025. https://developers.googleblog.com/en/a2a-a-new-era-of-agent-interoperability/  
Agent Cards, task exchange over HTTPS. Interoperability envelope. Message bodies can still be verbose English.

**ACP.** IBM BeeAI, 17 Mar 2025. https://research.ibm.com/blog/multiagent-bee-ai  
REST agent messaging. The ACP site now says ACP is part of A2A: https://agentcommunicationprotocol.dev/introduction/welcome

**ANP.** Agent Network Protocol, spec 1.2. https://www.agent-network-protocol.com/  
DID identity, discovery, and messaging for open networks. No debate-efficiency numbers in the pages opened.

**Agora.** Samuele Marro et al., arXiv:2410.11905, 2024. https://arxiv.org/abs/2410.11905  
Frequent talk uses routines; rare talk stays in natural language. In the demo, negotiation cost $0.043 vs $0.020 for one English exchange, so the protocol pays off after more than two uses. Relevance: D8’s codebook is the same kind of setup cost. Count codebook tokens, and require reuse before claiming a saving. A 100-agent demo showed protocol spread; that demo is not a quality benchmark.

These protocols standardize envelopes. D8 is a payload language inside one team. MCP/A2A/ACP/ANP are the wrong comparison for token density, and the right citation if dtv8 later talks to outside agents.

## 3. Debate efficiency

**Improving Factuality and Reasoning through Multiagent Debate.** Yilun Du et al., arXiv:2305.14325 (2023); ICML 2024. https://arxiv.org/abs/2305.14325  
Three agents, two rounds, improved reasoning and factuality over a single model. The paper’s focus is accuracy. Later cost papers use it as the expensive baseline.

**Sparse communication topology.** Yunxuan Li et al., Findings of EMNLP 2024. https://aclanthology.org/2024.findings-emnlp.427/  
Neighbor debate matched or beat full debate and cut input tokens by up to 41.5% on MATH and 43.5% on GSM8K (GPT-3.5). Relevance: topology can save more tokens than a dialect, without a codec.

**S2-MAD.** Yuting Zeng et al., NAACL 2025. https://aclanthology.org/2025.naacl-long.475/  
Skip redundant exchanges: up to 94.5% fewer tokens, accuracy drop under 2%. Savings shrink when agents disagree. dtv8 debates are disagreement-heavy, so this ceiling may not apply.

**GroupDebate.** Tongxuan Liu et al., AAMAS 2026. https://dl.acm.org/doi/abs/10.65109/DSDX8860  
Groups debate, then share summaries. Published abstract: up to 46.9% fewer tokens and up to 21.9% higher accuracy. arXiv v1 listed 51.7% and 25%. Cite the AAMAS numbers. Summaries can drop a needed cite, which conflicts with dtv8’s atom rule.

**Distinct-peer random routing.** Boxuan Wang, Zhuoyun Li, Xiaowei Huang, Yi Dong, arXiv:2609.27150, 22 Sep 2026. https://arxiv.org/abs/2609.27150  
Each agent debates two new peers per round. That simple rule matched learned topology on the accuracy–cost tradeoff; stopping early cut cost with little accuracy loss. Relevance: a cheap topology baseline belongs next to D8 if the paper claims efficiency.

## 4. Cost versus quality, and negative results

**Stop Overvaluing Multi-Agent Debate.** Hangfan Zhang et al., arXiv:2502.08788, 2025. https://arxiv.org/abs/2502.08788  
Five debate methods, nine benchmarks, four models. Debate beat chain-of-thought in about 15% of 36 settings and usually lost to self-consistency at similar token cost. Heterogeneous models helped. dtv8’s mixed team is the setting where debate is more plausible, and the paper still requires a cost-matched control.

**The Cost of Consensus.** Blaž Bertalanič and Carolina Fortuna, CAIS 2026. https://dl.acm.org/doi/full/10.1145/3786335.3813137  
Ten homogeneous 7–8B agents, three rounds. Debate used 2.1–3.4× the tokens of isolated self-correction for equal or lower accuracy. Conformity reached 85.5%. Relevance: more talk is not more quality. D8 should not be scored only by shorter rounds.

**Beyond Symmetric Agents.** Leonardo Ferreira, Gardenia Liu, Kaden Zheng, arXiv:2609.35875, 26 Sep 2026. https://arxiv.org/abs/2609.35875  
Across 23 models, debate beat a single agent by 3–7 points, then tied budget-matched self-consistency at 1.6× wall time and 3.4× tokens. Most of the gain was the first exchange. Silent context overflow moved a debate-vs-sampling gap from −1.8 points to parity. Relevance: wall time is the right primary endpoint, and Qwen’s 6k context failures can fake a language effect.

**Sampling or Coordination?** Abel Yagubyan, arXiv:2612.15580, 25 Nov 2026. https://arxiv.org/abs/2612.15580  
On small local models, debate used 3.1× the tokens of self-consistency at equal or better accuracy. A generated token used 29–39× the GPU energy of a prompt token. Relevance: cutting prompt tokens helps less than cutting generation, and dtv8 output is a small share of Claude tokens. Wall time can stay flat even if D8 is shorter.

## What is novel, what to cite, what to change

dtv8 is novel as a measured test of a *hand-designed, atom-preserving, ASCII debate code* on a *heterogeneous API team*, with English fallback, an English ledger, a terse-English arm, and wall time as the endpoint. LatentMAS, CIPHER, and Cache-to-Cache need shared weights or tokenizers. BabelTele, AutoForm, EcoLANG, and ELPAC are the textual neighbors, and none of the pages opened combine atom keep-rate, per-member tokenizers, and paired wall time on real engineering debates.

Must cite and compare: AutoForm; BabelTele; ELPAC; LLMLingua / LongLLMLingua; EcoLANG; CIPHER and LatentMAS as the non-text ceiling; Gibberlink only as a protocol-switch demo; Du et al.; Li et al. sparse debate; S2-MAD; GroupDebate; Zhang et al.; Bertalanič and Fortuna; Ferreira et al.; Agora for setup cost; KQML/FIPA as the old structured-language baseline; MCP and A2A only to say the envelope is a separate layer.

Design changes the literature supports:

1. Keep the three arms, and score wall time first. Token cuts that lengthen reader reasoning, or that only shrink a small output share, will not show up as speed.
2. Count codebook tokens and per-member tokens. A code that is shorter on one tokenizer can be longer on another, which already happened in the r2 Qwen count (62 vs 45).
3. Treat parse retries as part of the cost. A fallback that re-asks in English can erase the saving.
4. Add one cheap efficiency baseline if the paper claims more than “D8 vs English”: skip unchanged turns, or show each member only a subset of peers. Sparse debate already saves about 40% of input tokens.
5. Keep the English transcript and the 100% atom gate. Compression papers that drop details report accuracy loss, and audit needs the English record.
6. Twelve paired tasks is still a pilot for wall time. Debate length already varies from about 15 to 61 minutes, and several 2026 papers found debate gains vanish under a matched budget. Report intervals, and call a small gap inconclusive.
