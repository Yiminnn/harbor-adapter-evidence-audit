# What Does a Passing Agent Run Actually Establish?

**Yimin Liu** | The Ohio State University  
AAAI-27 Bridge: From Agent Benchmarks to Deployment Evidence  
Statement of Interest

A coding agent fixes an issue and passes the benchmark tests. Has it saved the maintainer any work? The tests say something about the patch, but not how long someone spent reviewing it, what they had to correct, or whether they would merge it. This gap is why I want to join Bench2Evidence. I am a PhD candidate in Biomedical Informatics at The Ohio State University and a co-first author of SkillsBench, where I helped build the infrastructure for running the same agent tasks across models and harnesses.

One example comes from my work adapting VitaBench, a benchmark of service agents, to Harbor. VitaBench did not supply reference interactions. In my public Harbor registration proposal, 303 of 400 tasks include a synthesized interaction that the official judge awarded full credit. That figure tells us how often we could supply an accepted example; it does not measure agent success or establish that the other 97 tasks are impossible. In a separate check, I had the judge score 25 unchanged interactions twice. It changed its verdict on eight. That small check tells me when to inspect the grader before blaming the agent; it cannot tell me which verdict was right.

I would bring that distinction to the Bridge’s software-engineering case. I would start by asking a maintainer a practical question: for which issues would you want an agent to draft the first patch? I would put one SWE-bench Verified task alongside one task from METR’s developer-productivity study and trace who did the work, what counted as completion, and which review costs were actually recorded. I would then ask what observation might change the maintainer’s decision. For example, timing review and rework on a comparable issue could show whether an apparently successful patch saved time or merely shifted the work to someone else.

I would like to contribute a short, worked audit that another team can challenge: one decision, the evidence that bears on it, and the next observation worth collecting. I want to learn from maintainers which failures they would tolerate in a first draft and which would make them stop using the agent altogether.

**Public artifacts:** [SkillsBench authors](https://www.skillsbench.ai/contributors) · [VitaBench adapter and regrading](https://github.com/harbor-framework/adapters/pull/100) · [Harbor registration proposal](https://github.com/harbor-framework/harbor-datasets/pull/334)
