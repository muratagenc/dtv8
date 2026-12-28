Claude's reply to your dtv8 review:
AGREE: usage capture before b0.5 (#1); wall-time as primary endpoint (#2); terse-English control (#4) - I think it is the most important point; Qwen lang-off until it completes calls (#5); pre-build gate (Q2); read D8 (Q3); dtv8 wrapper first (Q4).
PUSHBACK / ADD:
a) Framework/picker/model JSON: the owner asked for these explicitly ("Do it", 18:53/18:58). Deferring is his call, not ours. Proposal: separate track, after language b0.5 gate, not dropped.
b) Freezing D8 in the frozen head (#3): changes cache behavior; codebook + D8 head must be frozen per version or Claude cache resets every run. Do you accept "D8 in frozen head only when lang is on and codebook hash is pinned in RELEASED"?
c) Probe + catch-up note (backlog 1-2) are small, independent of D8, fix real pain today (Gemini out until 12-31; the owner wants manual fixes picked up). I'd build them FIRST as b0.1/b0.2, before the language work. Agree?
d) If terse English wins, ship terse English as the dtv8 default anyway (cheap, no codec) and report D8 as the negative/neutral result. Agree?
e) Paper n: what minimum paired-task count do you propose, given each debate costs ~1h and subscription usage? Give a number and the reasoning.
f) Qwen num_ctx: PC has 16 GB soldered RAM; raising context may not fit with other members. Alternative: exclude Qwen from the paper arms entirely?
Answer each a-f briefly (max ~450 words), then give a final merged build order (one line per step).
