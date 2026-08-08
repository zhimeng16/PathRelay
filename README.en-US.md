

# PathRelay · AI Collaboration Delivery System

> **You make the decisions at the crossroads; AI runs the relay to the finish — a self-organizing multi-agent team that drives software from requirements to deployment, keeping the entire process in your repository with zero memory loss.**
>
> *You decide at the turns; AI relays the rest — with a traceable team that never forgets.*

## What is PathRelay

PathRelay (Chinese name: "AI Collaboration Delivery System") is a **human + AI + multi-agent software delivery collaboration framework that can be installed into any code repository**.

It leaves your business code untouched, laying a collaboration skeleton over your repository to transform "how humans and AI build software together" into reproducible, traceable, and recoverable engineering assets: how requirements are rigorously questioned, how plans are selected, what has been verified, and what step we're at now — all committed to git alongside the code, no longer trapped in irretrievable chat windows.

Your role shifts too: from a micromanager staring at AI line-by-line, fearing it will go off-track, to a **helmsman who only makes decisions at critical junctions**. AI runs the entire relay with a self-organizing multi-agent team on your behalf, only returning to you at key crossroads to report: where we are, what the next step is, and why the path was chosen this way.

Our founding principle is simple: **Make "human + AI collaborative software development" as reliable, traceable, and sustainable as rigorous engineering — humans always steer, AI always runs on the tracks.**

## Feature Overview

| Capability | What It Does | How It Works |
|---|---|---|
| **Decide at Crossroads, AI Automates the Relay** | Automatically decomposes vague goals into phased routes and pushes intra-phase tasks forward; proactively reports "where we are, next steps, and rationale" at phase handovers, so you don't have to track progress manually. | A state-driven orchestrator automatically advances phases, with two gate systems determining which nodes require human decision points. |
| **End-to-End Lifecycle Coverage** | Full lifecycle management — requirement gathering (Socratic questioning to clarify problems, goals, scope, acceptance criteria, and tech stack) → planning → architecture & interfaces → prototyping → development → acceptance & deployment → retrospective → defect feedback loop for process improvement. | Requirements-to-specs implemented via OpenSpec for change proposals and evolvable specs; phase orchestration & cross-phase memory inspired by Trellis; stages chained into a delivery pipeline. |
| **Automatically Distributed Agent Team** | No single AI bears the load: tasks are routed to specialized sub-agents based on model strengths — Leader breaks down tasks, Workers research/write/edit/test/run, Verifiers find counterexamples and audit code, with isolated contexts and mutual product reviews. Reliability is traded via "division of labor + verification + consolidation + traceability". | Implemented via Superpowers, leveraging subagent-driven development and product reviews; team routing and evidence consolidation are orchestrated by the top-level planner. |
| **Built-in Multi-Agent Negotiation** | For critical plans or high-risk choices, the same query is sent to multiple isolated, cross-model agents for independent responses. A Judge only compares and synthesizes (no forced consensus), producing a more robust answer than any single model, culminating in your final decision. Specifically cures "single-model overconfidence errors". | Parallel distribution of the same query to isolated cross-model agents for independent responses; a single Judge only compares and synthesizes without merging, handing the final choice to human decision. |
| **Tiered Intervention, Premium AI Co-Teaching & Review** | Control depth based on your goals: from "view results only" to "full review", up to the highest tier — AI doesn't just execute, but teaches you phase-by-phase, asks probing questions, and requires hands-on reproduction to ensure you fully understand before making the final call. | Control gates L0–L3: from result-only view, to full review, to premium co-teaching (phased explanations + probing + hands-on reproduction requirements). |
| **Automatic Risk Triage, Machine-Driven Strictness** | AI calculates security levels based on change risk (minor fixes to irreversible high-risk) and takes the stricter of that and your control tier. The machine determines the level of manual review needed and whether multi-agent intervention is required. Loose when appropriate, strict when necessary — never missing a beat. | Risk gates G0–G3 automatically triage changes, taking the stricter value against your control tier (`max(L,G)`), with the machine determining intervention intensity. |
| **Zero Memory Loss, Full Audit Trail** | Every decision, piece of evidence, rejection, and current progress is committed to the repo via git. Switch sessions without re-explaining, hand over to colleagues seamlessly, or switch AI tools with full context readability. | Inspired by Trellis: specs, tasks, progress, and evidence are all persisted in the repo and versioned by git; new sessions recover context directly from the repository. |
| **Spec-Driven, Gates as the Rules** | Requirements are solidified into reviewable, evolvable specs before coding; critical constraints rely on machine-evaluable checks rather than verbal agreements — documentation is merely a prompt, gates are the rules. | Specs implemented via OpenSpec (write reviewable, evolvable specs before coding); critical constraints become machine-evaluable checks under `gates/`. |
| **One-Command Installation into Any Repo** | Installed into existing projects without overwriting business files; supports upgrade, sync, conflict resolution, rollback, and clean uninstall; unified support for Claude Code, Codex / OpenAI Agent, and other AI tool entry points. | A loader injects the collaboration skeleton into the target repo without overwriting business files, supports sync/upgrade/conflict resolution/rollback/uninstall, and generates unified entry points for each AI tool. |

> **Leverage existing tools, only bridge the gaps**: Memory and phase orchestration draw from Trellis' design philosophy, specs are implemented via OpenSpec, engineering discipline and sub-agent division use Superpowers; risk × control gates, multi-agent negotiation, AI co-teaching, and the overall orchestration tying it all together are the core contributions of PathRelay atop these foundations.

## Quick Start

Shortest path: clone it, verify the environment, and install it into your project with a single command.

```bash
git clone https://github.com/zhimeng16/PathRelay.git
cd PathRelay
./scripts/verify.sh

HARNESS_LOADER_BOUNDARY=/path/to/sandbox \
python3 loader-package/tools/harness_loader.py install \
  --target /path/to/your-project \
  --package loader-package/packages/current
```

<details>
<summary>More subcommands, and what gets added to your repo after installation</summary>

```bash
# Sync: sync the latest collaboration skeleton into the target repo
python3 loader-package/tools/harness_loader.py sync     --target /path/to/your-project --package loader-package/packages/current
# Update: upgrade the already installed PathRelay in the target repo (with compatibility checks)
python3 loader-package/tools/harness_loader.py update   --target /path/to/your-project --package loader-package/packages/current
# Uninstall: cleanly remove without touching business files
python3 loader-package/tools/harness_loader.py uninstall --target /path/to/your-project
```

Upgrades/syncs never overwrite your business files, and support conflict resolution and rollbacks. After installation, your target repo will gain:

- `CLAUDE.md` / `AGENTS.md` / `AI_AGENT_GUIDE.md` — unified entry points for different AI tools
- `PROJECT_STATE.md` — tracks current progress; aligns across session changes, team changes, and tool switches
- `openspec/` — reviewable, evolvable specifications
- `gates/` — gate definitions (risk × control)
- `records/` · `evidence/` — persistent records of decisions and evidence, versioned alongside git

</details>

## How It Differs from Using Cursor / Copilot Directly

They are smarter "individual editor" tools that help you write code faster; PathRelay is a "delivery collaboration framework" that manages the entire journey from requirements to deployment, determining how to proceed, who validates what, and how to preserve the process — all committed into your repository, without locking you into any single tool.

## Core Principles

- **Collaboration processes are assets, not chat logs.** The real value lies in "why we did this", which must be committed to the repo and tracked by git.
- **Documentation serves as prompts; machine gates are the rules.** Gentleman's agreements are unreliable; critical constraints are translated into machine-evaluable checks.
- **Humans steer at crossroads; AI runs on the straightaways.** You focus on decision-making, while the self-organizing team handles the execution.
- **Leverage existing tools, only bridge the gaps.** Don't reinvent what's available; fill in the missing cores that others overlook.

## Current Stage

PathRelay is currently at 0.x / early-preview. Core concepts and primary capabilities are established, while interfaces and details are still being polished; real-world projects are already using it in continuous delivery, feeding insights back into the design. I value "proven in real-world scenarios" over "lengthy feature lists" — hence, evolution will be steady and robust.

Feel free to try it out, open issues, and share feedback. If it brings you tangible value, then we're on the right track.

---

<sub>PathRelay · Turn AI collaboration into engineering assets, not evaporation in chat logs · Experimental early-preview (0.x) · See [LICENSE](LICENSE) / [SECURITY](SECURITY.md) / [CONTRIBUTING](CONTRIBUTING.md)</sub>
