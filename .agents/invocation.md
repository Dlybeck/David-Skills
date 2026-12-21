# Model-invoked vs user-invoked

Every `SKILL.md` in this repo is a skill. The one axis that splits them is **invocation** — who can reach it:

- **User-invoked** — reachable **only by the human typing its name**. Set `disable-model-invocation: true` in the frontmatter (Claude Code) and `policy.allow_implicit_invocation: false` in `agents/openai.yaml` (Codex). The `description` is **human-facing**: a one-line summary read by a person browsing slash-commands. Strip trigger lists ("Use when the user says…").
- **Model-invoked** — reachable by **model or user**. The default: omit `disable-model-invocation` and the `policy` block from `agents/openai.yaml`. The `description` is **model-facing** (see "What gets a skill noticed").

Skills are mainly for the agent to reach for, so model-invoked is the normal case and a user-invoked skill needs a reason of its own. Today there are three. `autopilot` and `yolopilot` hand over authority, which only the human can give; `setup` changes how a whole repo is configured. `wait-what` and `advise` answer something only the human knows: that a message didn't land, or that they'd like a map. `grill-me` and `grill-with-docs` are short names the human types for work an agent already reaches through `/grilling` and `/domain-modeling`.

## What gets a skill noticed

An agent rarely misses a skill because it can't tell what the skill is for. It misses it because its own way already sounds right, so it never looks. In trials on 2026-12-21, moments a skill was made for went by unnoticed even with every other skill removed. Two things changed that, and they do different jobs.

`hooks/skills-in-mind.py` gives every new chat the reason to look. The description then has to win the moment, and it does that by saying what goes wrong without the skill. "Use when the user asks to debug" waits for a request that never comes in those words; "a cause that sounds right from reading the code is often the wrong one" speaks to the agent that is about to trust one. A list of trigger phrases also covers only the phrasings somebody thought of.

Each is weak alone. On eight hard moments, most of them arising midway through a chat, the note alone and the descriptions alone each got three; together they got all eight. Midway is where skills are missed most, because a reply that settles something feels like a cue to carry on.

`scripts/skill_trials.py` plays such moments to fresh chats, and ordinary small jobs too, because a skill that turns up where it isn't needed costs as much trust as one that never does. Run it when a description or the hook's words change.

Each harness excludes a user-invoked skill from the model's reach in its own way, so nothing but the human can fire it — no other skill can. A user-invoked skill may invoke model-invoked skills, but it can never reach another user-invoked skill.

Every skill also carries an `agents/openai.yaml` beside its `SKILL.md`. It holds Codex UI metadata — `interface.display_name` and `interface.short_description` for the skill picker — and, for user-invoked skills, the `policy.allow_implicit_invocation: false` that pairs with `disable-model-invocation`. Keep the two in sync: a skill is user-invoked in both harnesses or neither.

Bucket `README.md`s and the top-level `README.md` group entries into **User-invoked** and **Model-invoked**.

## Dependencies between them

Invocation is discovery, not authority. Model-reachable `to-spec`, `to-tickets`, `implement`,
and `handoff` may reuse delegated decisions; publishing, Git delivery, tracker updates, and
dispatch still require the active request's authority. Advice-only requests remain advice-only.

Dependencies are expressed as **`/skill`-style prose invocation** ("Run the `/grilling` skill"), not deep `../other-skill/FILE.md` cross-references. Shared reference docs live inside the skill that owns them; other skills reach that material by invoking the skill, not by linking across folders.

## Passive vs active domain work

Merely _reading_ `CONTEXT.md` for vocabulary is a one-line prose pointer, not the `domain-modeling` skill. Only the active build/sharpen discipline (challenge terms, edge-case scenarios, write ADRs, update `CONTEXT.md` inline) is `domain-modeling`.

## Delegated continuation of a user-invoked skill's own process

A user-invoked skill sometimes needs a dispatched worker — a subagent, or a separate backgrounded session — to carry out a process a user-invoked skill describes, whether that's a *different* skill's process or its own: `autopilot` continuing unattended work the way its own pre-departure grilling locked it down; `autopilot` scanning for tech debt the way `/re-architect`'s exploration steps do. This is not that worker *invoking* the user-invoked skill — nothing about who can reach one changes. The worker follows the process directly, seeded with whatever it needs to know, because the human's one deliberate act of triggering the outer skill is the trigger the rule requires. It substitutes for retyping the inner skill's name per unit of work; it does not route around who's allowed to trigger it.

Name this pattern explicitly wherever it's used — point back to this section — rather than leaving it as an unexamined mechanism a future reader has to puzzle out for themselves.
