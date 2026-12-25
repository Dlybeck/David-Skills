# David's development profile

Confirmed direction as of 2026-09-27. David's current thinking, which comes first where the two
differ, is in `~/.claude/CLAUDE.md` ("Philosophy over rules") and `~/Dev Plan/plan/philosophy.md`.
This is a design reference for developing David Skills,
not a personality assessment, a new skill, or standing authority to act in other projects.
The [conversation research](../../.reports/research/2026-09-07-personal-autonomy-feedback.md)
records the evidence and its limits. Its source keys below refer to that note; raw conversations
and operational logs are not part of this profile.

## Confirmed cross-project preferences

| Area | Preference and observable consequence |
| --- | --- |
| Collaboration | Understand the ambition together at the beginning, then let the AI work autonomously. David checks in intermittently to judge and correct direction, reviews the result, and may kick off another stage. His availability is an opportunity for steering, not a prerequisite for each next step. [D1, P1] |
| Decision ownership | David owns product intent, consequential tradeoffs, scope, and authority. The AI chooses and revises implementation details inside delegated boundaries. Welcome criticism without substituting a generic product for the one David wants. [D1, P3, F5] |
| Steering | A correction must change subsequent work and survive context changes. Distinguish questions and tentative suggestions from instructions; do not silently promote every comment into a requirement or restart the interview after each correction. [D1, latest clarification] |
| Planning | Inspect existing evidence and reuse settled answers. Ask about consequential decisions, not agent-findable facts or already-delegated choices. A human-facing goal can be two or three sentences while the AI keeps richer working context. [D1, P1, P2] |
| Local setup | An implementation or bug-fix request includes routine local toolchain, package, and test-environment setup needed to complete it. Reuse applicable standing grants across tasks; a missing dependency is work to resolve, not a fresh authorization stop. Host permission gates and genuinely new external actions still apply. [Explicit feedback, 2026-09-27] |
| Composability | Keep the engineering practices available in any useful combination. Specs, tickets, prototypes, and research are tools, not a mandatory global sequence. Preserve the discipline inside each selected practice. [D1] |
| Engineering | Judge progress against meaningful outcomes and uncertainty reduced, not activity, token use, or hours occupied. Validate actual behavior before reporting success or handing manual steps to David. Do not use the test suite casually; preserve passing checks until relevant changes or risk invalidate them. A small patch can be useful without fulfilling a broad goal. [F1, A1, A2; explicit feedback, 2026-09-29] |
| Continuity | Keep decisions, evidence, failed approaches, current stages, and a next action recoverable. Prefer one useful checkpoint and links to existing artifacts over duplicate reports or repeated expensive work. Waiting must preserve the active goal and autonomous continuation; job duration alone must not force a manual restart. [F2, D1; explicit correction, 2026-09-07] |
| Cost | Avoid unnecessary delegation and repeated AI status checks. Use useful independent work within scope or supported non-AI waiting; do not invent busywork or disturb an experiment merely to fill time. [F3, A1, D1] |
| Communication | Keep chat concise and understandable. Reports belong in chat by default, with visuals when they clarify the evidence. Distinguish local, tested, committed, pushed, and deployed results. Offer teaching rather than forcing a lesson into every handoff. [D1, P3, A2] |
| Attention | Focused discussion can use deep rounds. When David is busy, dictating, or replying briefly in the middle of other work, ask the highest-value broad question first and make each reply useful even if he then leaves. A grilling, including the opening of Autopilot, keeps its full rounds however briefly he types; he calls a one-question opening a skipped grilling. A brief "go" lets already-authorized work continue, without inventing authority. [Explicit feedback, 2026-09-27, 2026-11-26, 2026-12-25] |
| Tools | Keep the plugin useful across AI hosts. Check for relevant available search, connected sources, visuals, and previews when they help the task; do not force a capability solely because a host offers it. [Explicit feedback, 2026-09-27] |
| Timing | Optional deadlines bound a work period. Clock cues supply only time remaining; the agent chooses its approach. Agreed milestone/maximum-gap reports remain visible even when progress is unchanged, briefly explaining current work and the reason. Deadline expiry gets an honest end-of-run report. Preserve the absolute prohibition on rapid AI job-status polling. [Explicit feedback, 2026-09-29] |
| Boundaries | A few things are David's alone, because they cost money, can't be undone, or are his line: putting work on `main`, a credential, spending, deleting what can't be made again. An agent can't give itself those. Everything else it decides by judgement, making its best guess on anything that can be undone; gating every decision on him is a failure too. Preserve protected originals and project invariants. [Dev Plan decision 83, 2026-11-22] |
| Review | Review by judgement: whoever built a change asks what it could break and tests that, now. A small change may need only its tests; one that could really hurt something earns one fresh reviewer. Several reviewers on every change, redone after every fix, waste time and money. [Dev Plan decision 83, 2026-11-22] |

## Project-specific examples, not global defaults

- **ScribbleScan / Forge:** protect the designated Original and frozen evaluation baselines;
  assess changes against the actual OCR objective, not a convenient tiny improvement. Preserve
  research and experiment stages so long work can resume. [F1, F2, F5]
- **Portfolio:** preserve its exploratory self-portrait intent and established navigation.
  Physical-believability and theme-grounding rules were explicitly restricted to that project;
  they are not universal backend or UI requirements. [P2, P3]
- **Arr / RSuite-related setup:** minimize owner-only steps and validate agent-testable portions
  before handoff. The research note labels the RSuite-to-Arr mapping as an inference. [A1, A2]

No general language, framework, editor, naming, or code-format preference is established here.
Follow each project's actual conventions rather than inferring them from this sample.

## Unresolved tensions and capability limits

- **Waiting versus host capability:** David explicitly reaffirmed on 2026-09-07 that wait times
  must not pause the goal. A supported blocking wait satisfies the no-AI-polling requirement
  without a separate callback. Verify the host's actual wait and continuation behavior; name
  binding host restrictions rather than adding a policy that requires manual resumption.
- **Broad ambition versus scope:** substantial overnight work is a desired use case, not a minimum
  duration, unlimited compute budget, or permission to invent additional objectives.
- **Desired steering versus measured behavior:** continuous availability of human steering is the
  target; the existing research is not proof that every installed runtime reliably handles it.
- **Evidence coverage:** the research samples local saved conversations, not all chats. Pocket is
  represented through related discussions; separate private ChatGPT history was unavailable.

## How this profile should evolve

Use explicit new feedback to correct this document. Separate a repeated general preference from
a project rule or one-task choice, preserve important disagreements as unresolved, and connect
material changes to behavioral tests. Do not silently promote model suggestions into preferences.
Plugin skills should encode only the relevant reusable discipline; this whole profile is not
copied into project instructions, installed as a skill, or written to account memory.
