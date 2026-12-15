---
title: "Your successful AI startup is a future feature in the next Claude Code/OpenAI Codex release"
date: 2026-12-15
summary: Most AI startups wrap a frontier model or build an agent on top of one. Every release from the lab they depend on can turn their product into a checkbox, and cybersecurity is next in line.
tags: [ai, startups, security]
image: /assets/img/feature-request-hero.png
image_alt: 'Colorful tiles labeled "LLM startups (total raised: $XXX bln)" drift into a dark panel titled "Frontier lab release notes", where they become checked items on a feature list.'
---

> **TLDR:** If your AI product is mostly a frontier model plus a prompt, the lab that makes the model can ship your product as a feature, and OpenAI and Anthropic have done exactly that again and again since 2023. Security startups built on AI bug-finding are next, now that Claude Mythos Preview finds zero-days on its own. The labs also learn what sells from your API usage, and they buy professionals' know-how through marketplaces like Mercor for a tiny fraction of what those professions earn. Build a system where the model is one replaceable component, own data and context the lab can't see, and keep your traffic away from the labs with open-weight models you run yourself or, failing that, AWS Bedrock with zero data retention.

Look at any recent startup batch and count the companies whose core technology is "we call a frontier model, plus a prompt, plus some glue". Most of the AI companies YC funds today either wrap an LLM or build an agent on top of one. It's the most popular niche in startups right now, and it's easy to see why: the demo works in a weekend, the model does the hard part, and investors want AI on the slide.

The trouble is that someone else owns the hard part. If your product is mostly the model, your roadmap is the model provider's roadmap too. The startup you keep building, raising money for and selling to customers can be made redundant by a single feature in the next harness release or the next model.

*Opinions here are my own, not my employer's.*

## This keeps happening

A short, incomplete list of times it already did:

| When | Launch | What it ate |
|---|---|---|
| Nov 2023 | OpenAI [DevDay](https://openai.com/index/new-models-and-developer-products-announced-at-devday/): GPTs, Assistants API with built-in retrieval | "Chat with your PDF" apps, RAG-as-a-service, custom chatbot builders |
| Feb 2025 | OpenAI Deep Research | Research and report-writing agents |
| Jun 2025 | Anthropic cuts direct Claude capacity to Windsurf amid OpenAI acquisition talks | A reminder that your supplier is also your competitor and can turn the tap off |
| Oct 2025 | OpenAI AgentKit, ChatGPT Atlas browser, Aardvark security agent | Agent builders, AI browsers, AI code security scanners |
| Jan–Feb 2026 | Anthropic Claude Cowork and its [plugins](https://www.fastcompany.com/91487960/why-one-anthropic-update-wiped-billions-off-software-stocks), including one for legal contract review | Legal tech and vertical SaaS; Thomson Reuters and LegalZoom fell double digits in days, and Jefferies coined "SaaSpocalypse" |
| Feb 2026 | [Claude Code Security](https://siliconangle.com/2026/02/20/cybersecurity-stocks-drop-anthropic-debuts-claude-code-security/) | AppSec scanners; CrowdStrike, Zscaler, Okta, SentinelOne and others dropped the same day |
| Apr 2026 | [Claude Managed Agents](https://www.pymnts.com/artificial-intelligence-2/2026/anthropics-new-agents-product-pressures-a-crowded-startup-category/) | Agent hosting, orchestration and memory layers |
| Apr 2026 | [Claude Design](https://www.fool.com/investing/2026/05/03/why-figma-fell-16-in-april/) | AI design and prototyping tools; Figma fell about 7% on launch day |
| Sep 2026 | OpenAI [DevDay 2026](https://www.axios.com/2026/09/29/openai-dev-day-2026-dots-space-sol): Agents API on the Codex harness, always-on agents, a Decisions API for classification and routing | Agent frameworks, routing and "LLM classifier" startups |

The stock moves are just the part you can see and measure. Public companies with real revenue, customers and decades of data lost billions of market value on a blog post. Private startups whose whole product is a prompt over the same model don't show up in that table. They just stop raising, and nobody writes about it.

What gets absorbed is whatever lots of people were already doing with the API: chatting with documents, research reports, coding agents, browsing, agent orchestration, design. The more popular a use case, the sooner it turns into a feature.

## Mythos and the cybersecurity wrappers

Security is where I spend my working life, so this one is personal.

In the last two years a wave of security startups has been built on the same recipe: point a frontier model at code, logs or a network, wrap it in an agent loop, and sell "AI pentester", "AI AppSec engineer" or "AI SOC analyst". The model finds the bug; the startup provides the loop, the UI and the sales team.

Then in April 2026 Anthropic announced [Claude Mythos Preview](https://simonwillison.net/2026/Apr/7/project-glasswing/) and [Project Glasswing](https://www.anthropic.com/glasswing). By Anthropic's account the model found thousands of high- and critical-severity zero-days across every major operating system and browser, including a 27-year-old bug in OpenBSD and a 16-year-old one in FFmpeg's H.264 decoder. Mozilla credited an early version with 271 fixes in Firefox 150. By May, roughly 50 partners had found more than ten thousand serious flaws, and Anthropic said the bottleneck had moved from finding bugs to [verifying and patching them](https://anthropic.com/research/glasswing-initial-update).

If your startup's pitch is "our agent finds vulnerabilities", you now have three problems:

1. The capability you sell is a model feature. Autonomous vulnerability discovery and exploit writing is what the model does out of the box. Your agent loop and prompts are a thin layer the lab can replicate in a sprint, and it already did with Claude Code Security.
2. You may not even get the model. Mythos was not released publicly. Access went to a short list of launch partners and about 40 more organizations. Palo Alto Networks and CrowdStrike were the only pure-play security vendors in the launch group, and [17 of the 18 security vendors outside it](https://www.bankinfosecurity.com/claude-mythos-preview-creates-early-edge-for-cyber-titans-a-31381) saw their shares fall. If the best model is gated, the quality of your product depends on whether the lab puts you on the guest list, and a moat that needs someone's permission is a permission slip.
3. Your customers can go direct. Once a CISO can buy vulnerability discovery from the model provider, or from one of the incumbents that got early access, there's no good answer to "why do I need you in the middle?"

The security startups that survive this will be the ones that own what happens around the bug: the asset inventory, the runtime context that says whether a bug is reachable, the identity graph that says who can exploit it, the patch pipeline, the audit trail. That's exactly the part Anthropic now calls the bottleneck.

## You are doing their market research for free

This is the part that bothers me most. Every startup that routes its core workflow through a frontier API is telling the lab, in aggregate, what customers want and are willing to pay for. The major labs say they don't train on commercial API traffic by default, and I believe them. They don't need to. Token volume by use case, which tools agents call, which verticals spend the most, which patterns repeat across thousands of customers: that's the most valuable product research dataset in the world, and the labs publish analyses of it themselves (Anthropic's [Economic Index](https://www.anthropic.com/economic-index) breaks down usage by task and occupation).

So the ecosystem works like this:

- Startups find a use case, build it on the API, and prove people pay for it.
- The startup's spend shows up as a growing line in the lab's usage data.
- The lab ships that use case as a first-party feature, priced below what the startup pays for tokens alone.

You took the risk and proved there was a market. The lab collects the token revenue on the way up and the product revenue at the end.

And the labs have every reason to keep doing this. They're valued in the hundreds of billions and need growth to justify it. Selling models is how they get there; the goal is to hook every company on continuous token consumption, the way people need air and food, until it's a dependency nobody can turn off. A healthy ecosystem of independent apps on top is nice to have, until one of those apps becomes a revenue line big enough to be worth taking.

## The same thing, one expert at a time

Startups aren't the only ones handing over their know-how. A whole industry now exists to buy it directly from professionals.

[Mercor](https://techcrunch.com/2025/10/29/how-ai-labs-use-mercor-to-get-the-data-companies-wont-share/) is the best-known example. It runs a marketplace where doctors, lawyers, bankers, engineers and other specialists get paid by the hour, often $100 to $200, to write tasks, solve them step by step, and grade model answers. Those traces are exactly what a lab needs to teach a model how an expert works through a problem. By its own account Mercor now pays experts more than [$4 million a day](https://www.thestar.com.my/tech/tech-news/2026/08/08/the-work-of-helping-ai-destroy-work), and it [raised $750 million at a $20 billion valuation](https://aiweekly.co/issues/ai-labs-pay-bankers-150-an-hour-mercor-just-hit-20-billion) in November 2026. Scale AI, Surge and others sell the same thing to the labs.

TechCrunch's headline sums up the deal: labs use Mercor to get the data companies won't share. Knowledge that people built up over whole careers, and that used to stay inside their firms and their heads, gets turned into training data at an hourly rate.

To see the size of that trade, I took the US median pay for each profession from the Bureau of Labor Statistics, multiplied it by a flat 30-year career (no raises, no discounting, and doctors start later, so treat it as rough), and set it next to four full-time weeks on Mercor at the top of the "up to $200 an hour" range its CEO [gave TechCrunch](https://techcrunch.com/2025/10/29/how-ai-labs-use-mercor-to-get-the-data-companies-wont-share/):

| Profession | US jobs, 2025 | Median pay, 2025 | 30-year career at median | 4 weeks on Mercor at $200/hr | Share of a career | Profit opportunity for a frontier lab |
|---|---|---|---|---|---|---|
| [Physicians and surgeons](https://www.bls.gov/ooh/healthcare/physicians-and-surgeons.htm) | 862,800 | $275,930 | ~$8.3 million | $32,000 | 0.4% | ~$7.1 trillion |
| [Lawyers](https://www.bls.gov/ooh/legal/lawyers.htm) | 863,700 | $159,670 | ~$4.8 million | $32,000 | 0.7% | ~$4.1 trillion |
| [Software developers, QA and testers](https://www.bls.gov/ooh/computer-and-information-technology/software-developers.htm) | 1,905,400 | $134,040 | ~$4.0 million | $32,000 | 0.8% | ~$7.7 trillion |
| [Information security analysts](https://www.bls.gov/ooh/computer-and-information-technology/information-security-analysts.htm) | 192,900 | $129,180 | ~$3.9 million | $32,000 | 0.8% | ~$750 billion |

The last column is the lifetime pay of everyone in the profession, minus about $9.6 million for 300 experts at $32,000 each. The experts' fee is a rounding error. For every dollar a lab pays them, the wages their knowledge competes with are 78,000 times larger in security and 400,000 to 800,000 times larger in medicine, law and software. That's the prize every frontier lab is racing for. And it's only four professions in one country. Run the same math across every white-collar job in the world, and you can see why the labs are happy to buy expertise by the hour.

The headcounts are even more lopsided than the pay. TechCrunch put Mercor's whole workforce at "tens of thousands of contractors", spread across every field it sells to labs. These four professions alone employ about 3.8 million people in the US. Only a small fraction of any profession will ever get a Mercor contract, and the model they help train is sold to the employers of all the rest.

Now apply that to my field. To build a model that can triage alerts, hunt for threats, review an architecture for weaknesses or run an incident, a lab needs only a few hundred good security engineers, each spending a few weeks writing down how they actually do the job: which logs they pull first, which signals they ignore, how they decide a finding is real. Even if only a handful of people ever do this, that's enough. They get paid once. The model learns the pattern for good, gets copied to every customer, and is sold back to the employers of the other 190,000 or so information security analysts in the US alone as a cheaper replacement for them.

The few people who sell their expertise get a few weeks of contract income. Everyone else in the profession loses part of the value of their skills: fewer junior roles, slower raises, a shorter career, less lifetime earnings. Nobody asked them, and nobody pays them. Startups go through the same thing, and here it happens one career at a time: whoever feeds the model the pattern first does the lab's R&D for it, and the lab keeps the upside.

I don't blame anyone for taking $150 an hour. But if you're a security engineer thinking about it, know that what you're selling is part of the moat around your whole profession.

## What to build instead

I'm not against LLMs; I use them every day. What I'd avoid is making token usage your core technology. Build a system that solves a customer problem, and treat the model as one component of it, the way you treat a database or a queue.

Some practical tests:

- Run the next-model test. If the next model is 10× better, does your product get better, or does it disappear? If it disappears, you were building a feature for someone else's product.
- Own something the lab can't see: proprietary data, a system of record, integrations deep in a customer's environment, ground truth from production. The model is a commodity; the context it runs on doesn't have to be.
- Don't send everything to the prompt. Lots of problems that get shoved into an LLM are better solved by a deterministic system: a policy engine, a graph query, a constraint solver, standard machine learning algorithms like XGBoost. Use the model where it actually adds something, and keep the rest of the logic in code you control. As a bonus, the lab learns less about your business.
- Let the model propose and your system verify. This matters most in security: an LLM can suggest that a bug exists or that a permission is excessive, but the decision should come from something deterministic and auditable that you own.
- Stay portable. Keep the provider behind an interface, and run open-weight models for the hot path where you can. If one vendor can switch you off, as Windsurf learned, that vendor is a single point of failure.
- Sell outcomes. Customers pay for fewer breaches, faster audits, closed tickets. If your pricing and your margins are a function of tokens, you're a reseller, and resellers lose when the manufacturer opens its own store.

The strongest version of this is sovereign AI: run open-weight models (Qwen, DeepSeek, Mistral, Llama, gpt-oss and their successors) on GPUs you own or rent, with your own inference stack (vLLM, SGLang), fine-tuning, evals and logging, all inside your own network. You control everything from the hardware to the prompts. Your traces, the record of how your company or your profession actually works, never leave the building, so no frontier lab can mine them for its next feature or its next training run.

If running your own GPUs isn't realistic yet, the next best option is to use the same frontier models through a cloud provider such as AWS Bedrock with zero data retention, instead of calling Anthropic's or OpenAI's API directly. The models run inside AWS, and AWS says Bedrock doesn't store your prompts and completions, doesn't use them for training, and doesn't share them with the model provider. You still depend on someone else's model and roadmap, but the lab no longer sees your traffic.

Full sovereignty costs more in engineering and operations, and open models usually trail the frontier by some months. For the workflows that are your core business, I think that's a fair price for not handing your playbook to the company most likely to compete with you.

The frontier labs will keep getting better and keep expanding. Build something that gets better when they do, instead of something they can ship next Tuesday.
