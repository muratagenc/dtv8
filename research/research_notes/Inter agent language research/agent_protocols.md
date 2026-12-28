# Agent communication protocols and agent communication languages, old and new (for D8 positioning)

Researched 2026-12-27. Every bullet in "Cited Findings" comes from a page or search result I opened in this session. Items marked [not verified] come from memory or secondary mentions only. Note that several primary pages (fipa.org, a2a-protocol.org spec, arXiv abs for ProtocolBench and Let Me Speak Freely) timed out or returned 403, so some details rest on search-result summaries of those pages. That is flagged where it applies.

## Q1. Classic ACLs (KQML, FIPA-ACL, FIPA-SL, speech acts): what they standardize, lessons and failures

### Takeaway
KQML and FIPA-ACL standardized the message envelope plus a fixed set of performatives grounded in speech-act theory. Content was kept separate, in a pluggable "content language" such as FIPA-SL or KIF. The documented failure is the mentalistic semantics: the preconditions about beliefs and intentions cannot be verified from outside the agent. The proposed fix was public commitment or protocol-based semantics. D8's ledger-based CLAIM/CITE/VOTE design is essentially that fix.

### Cited Findings
- FIPA ACL message structure: the only element mandatory in every ACL message is the performative. `content` and `language` (the content language used) are typically included. Envelope, act and content are separate layers. — [FIPA00061 ACL Message Structure (mirror)](https://www.dca.fee.unicamp.br/projects/sapiens/Resources/Agents/Platforms/FIPA/specs/fipa00061/XC00061D.pdf) (search summary, PDF not opened)
- The FIPA Communicative Act Library (FIPA00037) defines the acts and their labels, alphabetically from Accept Proposal to Query Ref and beyond, with "a well-defined process for maintaining a set of communicative acts". — [FIPA00037 mirror](https://www.dca.fee.unicamp.br/projects/sapiens/Resources/Agents/Platforms/FIPA/specs/fipa00037/PC00037F.html) (search summary; fetch timed out)
- FIPA SL is FIPA's Semantic Language content language (FIPA00008). Its listed status was still "Experimental" (version G, 2001-08-15). — [FIPA00008 listing (mirror)](https://www.dca.fee.unicamp.br/projects/sapiens/Resources/Agents/Platforms/FIPA/specs/fipa00008); [FIPA content languages repository](https://www.dca.fee.unicamp.br/projects/sapiens/Resources/Agents/Platforms/FIPA/repository/cls.html)
- FIPA started in 1995, partly as a response to KQML's shortcomings and as a competitor to it. — [Labrou & Finin, "History, State of the Art and Challenges for ACLs"](https://userpages.cs.umbc.edu/finin/papers/drafts/Labrou-Finin99swiss.doc) (search summary)
- Labrou and Finin observe that in agent development, "semantics is the least important concern when one actually builds an agent system". They credit KQML with defining the ACL concept. — [Labrou & Finin](https://userpages.cs.umbc.edu/finin/papers/drafts/Labrou-Finin99swiss.doc); [Finin et al., IEEE 1999](https://userpages.cs.umbc.edu/finin/papers/ieee99.pdf) (search summary)
- Critique: KQML and FIPA ACL semantics are written in terms of mental states (beliefs, desires, intentions). For example, FIPA `inform` requires that the sender believes the content, and the receiver cannot check this. Singh argues that such semantics cannot be verified without inspecting agent internals, and proposes a social semantics based on public commitments and roles. — [Singh, "Agent Communication Languages: Rethinking the Principles", IEEE Computer 1998](https://www.csc2.ncsu.edu/faculty/mpsingh/papers/mas/computer-acl-98.pdf) (search summary)
- Pitt and Mamdani argue that there are "fundamental limitations" on using mental attitudes to formalise ACL semantics, and give a protocol-based semantics instead. — [IJCAI 1999, "A Protocol-Based Semantics for an ACL"](https://ijcai.org/proceedings/1999/70)
- Hindriks is cited as describing both KQML and FIPA ACL as "extensively criticised" for their complexity and lack of verifiability. — [arXiv 1711.02634](https://arxiv.org/pdf/1711.02634) (search summary)
- [not verified] FIPA CAL SC00037J (2002) lists 22 communicative acts: accept-proposal, agree, cancel, cfp, confirm, disconfirm, failure, inform, inform-if, inform-ref, not-understood, propagate, propose, proxy, query-if, query-ref, refuse, reject-proposal, request, request-when, request-whenever, subscribe. Each act has a Feasibility Precondition and a Rational Effect written in SL. FIPA became the IEEE FIPA Standards Committee in 2005. JADE was the main implementation. KQML used KIF as its usual content language and had about 35 or more reserved performatives.

### Inferences
- The 3-layer split (transport/envelope, then performative/act, then content language) is the classic design. D8 covers layers 2 and 3. Its acts (CLAIM/CITE/VOTE) correspond to FIPA's performatives, and its #id ledger refs correspond to the `reply-with`/`in-reply-to`/`conversation-id` envelope fields. D8 should define its acts by observable effects on the ledger (a commitment-style semantics, as in Singh) rather than by what the sender "believes".
- A historical lesson: large fixed act sets with formal semantics saw little use, because builders ignored the semantics. Keep the act set small and the effects operational.

### Gaps
- The exact act count and the SL grammar could not be confirmed from fipa.org (403) or the mirrors (timeout).
- No quantitative study of ACL adoption failure was found. The adoption lessons are passing remarks in surveys.

## Q2. Modern LLM agent protocols: what each standardizes, and status in 2026

### Takeaway
None of the modern protocols defines a content language for reasoning. MCP is agent-to-tool over JSON-RPC. A2A standardizes discovery (Agent Card), task lifecycle and message/part containers over JSON-RPC, gRPC or HTTP, and leaves content as opaque text, files or JSON. ACP (IBM) merged into A2A in 2025. ANP adds DID identity plus a natural-language "meta-protocol" negotiation layer. Agora is the only one about negotiating content-level protocols. For D8, the lane of "dense semantic content language between LLM reasoners" is empty, apart from Agora's per-task negotiated protocols.

### Cited Findings
**MCP (Anthropic, now AAIF/Linux Foundation)**
- MCP is a JSON-RPC 2.0 protocol between hosts, clients and servers, inspired by LSP. Servers offer Resources, Prompts and Tools. Clients offer Elicitation. Utilities cover progress, cancellation, subscriptions and so on. Optional extensions include Tasks (async), Skills over MCP, and MCP Apps. The current spec is versioned 2026-07-28 (schema/2026-07-28/schema.ts). It describes the base protocol as "stateless, self-contained requests" with "per-request capability negotiation" and a `server/discover` result. — [MCP specification (latest)](https://modelcontextprotocol.io/specification/latest)
- Anthropic donated MCP to the Agentic AI Foundation (AAIF), a directed fund under the Linux Foundation, announced 2025-12-09. The co-founding projects are Block's goose and OpenAI's AGENTS.md. Existing maintainer governance through the SEP process continues. — [MCP blog, 2025-12-09](https://blog.modelcontextprotocol.io/posts/2025-12-09-mcp-joins-agentic-ai-foundation/); [Linux Foundation press release](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation) (over 10,000 published servers; adopted by Claude, Cursor, Copilot, Gemini, VS Code and ChatGPT)

**A2A (Google, now Linux Foundation / AAIF)**
- A2A connects "opaque agentic applications": agents work together without exposing internal state, memory or tools. It uses Agent Cards for discovery, JSON-RPC 2.0 over HTTP(S), SSE streaming and async push notifications. It carries text, files and structured JSON. It is licensed Apache 2.0 under the Linux Foundation and was contributed by Google. — [A2A GitHub README](https://raw.githubusercontent.com/a2aproject/A2A/main/README.md)
- A2A was launched April 2025 and donated to the Linux Foundation. v1.0, the first stable spec, shipped March 2026 with multi-protocol bindings, version negotiation, multi-tenancy and signed agent cards. A2A joined AAIF as a hosted project on 2026-08-17. Its named founding organizations are AWS, Cisco, Google, Microsoft, Salesforce, SAP and ServiceNow. — [AAIF blog: A2A joins AAIF](https://aaif.io/blog/a2a-joins-aaif)
- [not verified; spec page timed out] Core objects: AgentCard, Task (states such as submitted, working, input-required, completed, failed, canceled), Message with role and parts (TextPart, FilePart, DataPart), and Artifact. Bindings in v1.0: JSON-RPC, gRPC, HTTP+JSON/REST.

**ACP (IBM / BeeAI): merged into A2A**
- IBM Research launched ACP in March 2025 for BeeAI. It was donated to the Linux Foundation and merged into A2A, announced 2025-08-29. The ACP repo is archived (last push 2025-08-25). BeeAI agents become A2A-compliant through an A2AServer adapter. — [LF AI & Data announcement](https://lfaidata.foundation/?p=7689); [IBM Research ACP project](https://research.ibm.com/projects/agent-communication-protocol) (search summary)
- A survey describes ACP as REST-native messaging (multipart MIME messages). — [Ehtesham et al., arXiv 2505.02279](https://arxiv.org/abs/2505.02279v1) (search summary)

**ANP (Agent Network Protocol, open-source community, China)**
- White paper v1.0 (May 2025) describes 3 layers: identity and encrypted communication (W3C DID, the did:wba method), meta-protocol negotiation, and application protocol. It is compatible with OpenAPI, JSON-RPC and WebRTC. — [arXiv 2508.00007](https://arxiv.org/html/2508.00007v1) (search summary)
- The meta-protocol layer is a "protocol of protocols" in which agents negotiate communication protocols in natural language, similar to Agora. Agent descriptions are JSON-LD. — [Survey of AI Agent Protocols, arXiv 2504.16736](https://arxiv.org/pdf/2504.16736); [arXiv 2505.02279](https://arxiv.org/pdf/2505.02279) (search summaries)
- I found no evidence of a W3C standards track for ANP in 2026. It remains a community spec.

**Surveys and benchmarks**
- Ehtesham, Singh, Gupta and Kumar (May 2025) compare MCP, ACP, A2A and ANP. They propose phased adoption: MCP for tools, then ACP, then A2A, then ANP for decentralized marketplaces. — [arXiv 2505.02279](https://arxiv.org/abs/2505.02279v1)
- Other surveys: "A Survey of AI Agent Protocols" [arXiv 2504.16736](https://arxiv.org/pdf/2504.16736); "Beyond Self-Talk: A Communication-Centric Survey of LLM-Based MAS" [arXiv 2502.14321](https://arxiv.org/pdf/2502.14321); "AI Agent Communication from Internet Architecture Perspective" [arXiv 2509.02317](https://arxiv.org/pdf/2509.02317). These were seen in search results only and not opened.
- ProtocolBench (Du et al., arXiv 2510.17149, ICML 2026) benchmarks A2A, ACP, ANP and Agora. In its Streaming Queue scenario, completion time varies by up to 36.5% across protocols (40.28 vs 54.97 min). ACP has the lowest mean latency (9.66 s) and Agora 13.14 s. ProtocolRouter cuts Fail-Storm recovery 18.1% relative to the best single protocol (A2A 8.00 s, router 6.55 s). — [ProtocolBench PDF](https://arxiv.org/pdf/2510.17149); [ICML 2026 poster](https://icml.cc/virtual/2026/poster/65129) (search summary)

**AutoGen / CAMEL**
- [not verified] AutoGen messages are OpenAI-chat-style dicts (role, content, name, tool_calls). CAMEL uses role-playing with free natural-language messages between "AI user" and "AI assistant" roles, with inception prompts. Neither defines a structured reasoning content language.

### Inferences
- The modern stack standardizes plumbing (identity, discovery, task state, streaming, auth), not meaning. Message content is free NL or app-defined JSON. D8 can run as the content language inside an A2A DataPart or TextPart, or inside MCP tool payloads. It does not need to compete with them.
- ProtocolBench measures transport and system behavior (latency, resilience), not token density of reasoning content. It is no evidence for or against D8.

### Gaps
- The A2A v1.0 spec text itself (exact objects and states) could not be fetched. The bullet above is marked not verified.
- AutoGen and CAMEL message formats were not checked against current docs.

## Q3. Measured cost or token savings from structured or negotiated communication versus natural language

### Takeaway
Yes, there are numbers. Agora measured about 5x lower cost (100 agents, 1,000 queries). AutoForm (non-NL formats) measured up to a 72.7% token reduction with comparable quality. Optima (trained efficient communication) reports a 2.8x performance gain at under 10% of the tokens. All are the authors' own experiments, on small or narrow setups.

### Cited Findings
- Agora (Marro, La Malfa, Wright, Li, Shadbolt, Wooldridge, Torr; arXiv 2410.11905, Oct 2024) is a meta-protocol. Standardised routines handle frequent communications, NL handles rare ones, and LLM-written routines cover the cases in between. — [arXiv abs](https://arxiv.org/abs/2410.11905)
- In Agora, a Protocol Document (PD) is a plain-text, self-contained, implementation-agnostic protocol description. It is negotiated in NL and then implemented as a routine, so later exchanges skip the LLM. PDs are identified by SHA1 hash, not by a central registry. Messages carry `protocolHash` (null means NL), `protocolSources` (URIs) and `body`. PDs can reference other PDs. — [Agora full text (HTML)](https://arxiv.org/html/2410.11905)
- Agora 2-agent weather demo: negotiation plus routine writing cost $0.043, against $0.020 per NL exchange. It breaks even after more than 2 uses. — [Agora HTML](https://arxiv.org/html/2410.11905)
- Agora 100-agent demo (85 users, 15 servers; GPT-4o, Llama 3 405B, Gemini 1.5 Pro; 1,000 queries): $36.23 with NL only against $7.67 with Agora, "approximately five times cheaper". Cost breakdown: NL 54%, protocol-suitability checks 22%, implementation 17%, negotiation 6%. 0.8% of queries failed (Gemini API errors). All tasks were single-round. Bootstrapping was manual. — [Agora HTML](https://arxiv.org/html/2410.11905)
- AutoForm (Chen et al., THUNLP, "Beyond Natural Language", Findings of EMNLP 2024): LLMs choose non-NL formats (code, logical expressions, structured). Results: 3.3 to 5.7% reasoning-efficiency gain, and up to a 72.7% token reduction in multi-agent communication (HotpotQA, GPT-4 with GPT-3.5). Quality (RougeL) was "largely comparable to, and occasionally exceeding" NL, but slightly below NL when GPT-3.5 was the initiator. LLM-devised formats transfer across LLMs. — [arXiv 2402.18439](https://arxiv.org/abs/2402.18439); [ACL Anthology](https://aclanthology.org/2024.findings-emnlp.623.pdf) (search summary)
- Optima (Chen et al., Tsinghua, Findings of ACL 2025) uses a generate, rank, select and train loop (SFT plus DPO, MCTS-style data) with a reward that balances task score, token efficiency and readability. It reports up to a 2.8x performance gain with under 10% of the tokens on information-exchange-heavy tasks (Llama 3 8B, 3.2 3B). v1 stated it as "up to 90% token reduction". — [arXiv 2410.08115](https://arxiv.org/abs/2410.08115); [ACL Anthology](https://aclanthology.org/2025.findings-acl.601) (search summary)
- A 2026 token-economics survey notes that much inter-agent redundancy can be removed without any training. — [arXiv 2605.09104](https://arxiv.org/pdf/2605.09104) (search summary)

### Inferences
- The evidence supports savings from (a) reusing negotiated, hash-referenced protocols (Agora) and (b) compact non-NL formats (AutoForm). D8's #id ledger refs play the same role as Agora's hash references, letting a message point to content instead of restating it.
- Savings depend on reuse: Agora loses money on one-off exchanges. D8 should be fixed up front (no per-pair negotiation cost), or amortize negotiation across a whole debate.

### Gaps
- No study found measures token savings for multi-round debate or argumentation (claims, citations, votes) specifically. Agora's tasks were single-round. AutoForm's were QA.
- No independent replication of the Agora, AutoForm or Optima numbers was found.

## Q4. Structured output versus free text: effects on quality

### Takeaway
Forcing structured formats, especially constrained JSON decoding, measurably hurts reasoning, while it can help classification. A two-step approach (reason freely in NL, then convert to the format) recovers most of the loss. For D8: let agents reason freely and use the dense format only for the final emitted message, or keep a free-text rationale field.

### Cited Findings
- Tam et al., "Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of LLMs" (EMNLP 2024 Industry Track, arXiv 2408.02442): stricter format constraints lead to greater degradation on reasoning tasks (GSM8K, Last Letter Concatenation, Shuffled Objects). JSON-mode constrained decoding hurt reasoning most but improved classification accuracy. Three methods were compared: JSON mode, format-restricting instructions, and NL-to-Format (two-step), and looser constraints did better. Parsing errors were not the main cause, and corrective prompting can mitigate them. Models included LLaMA-3-8B-Instruct and Gemma-2-9B-Instruct. Code is at appier-research/structure-gen. — [ACL Anthology 2024.emnlp-industry.91](https://aclanthology.org/2024.emnlp-industry.91); [arXiv HTML v3](https://arxiv.org/html/2408.02442v3) (search summary; abs fetch timed out)
- [not verified] A rebuttal blog post by .txt (dottxt), "Say What You Mean" (2024), argued that the degradation came largely from prompt and parsing setup, and that well-designed structured generation matches or beats free text.

### Inferences
- Design implication for D8: separate "think" (free, unconstrained) from "emit" (dense D8). Do not use grammar-constrained decoding during reasoning. Validate and repair D8 messages after generation, since corrective prompting fixes parse errors.
- The AutoForm results (Q3) suggest that model-chosen compact formats do not show the same degradation as externally imposed rigid schemas. This is one more reason to let the debate team co-design D8's grammar.

### Gaps
- No study found on format restrictions for multi-agent debate quality specifically, or for frontier 2026 models (the results above are mostly 8 to 9B models and GPT-3.5/4-era models).
