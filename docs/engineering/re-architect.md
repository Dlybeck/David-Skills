## What it does

`re-architect` surveys a codebase for **deepening opportunities** — places where a shallow module (an interface nearly as complex as the thing it hides) could become a deep one — shows a visual review in chat, and then [grills](https://www.aihero.dev/ai-coding-dictionary/grilling) you through whichever one you pick.

The survey does not refactor the code. Its candidate summary and useful before/after visuals appear in the conversation. When a substantial comparison, interaction, or requested export merits a page, it also writes a self-contained HTML report and previews it when the host permits. The refactor itself belongs to later authorized build work; decisions made while grilling may update `CONTEXT.md` or an ADR.

Two filters keep the review from becoming generic cleanup advice. The **deletion test** asks whether removing a shallow module would concentrate complexity behind a smaller interface or just spread it across callers; concentration is the signal for a useful candidate. Unless you point it at a specific area, the skill also reads recent commit history first and biases the scan toward paths that are actively changing, where the payoff is more likely to matter.

## When to reach for it

Type `/re-architect`, or the [agent](https://www.aihero.dev/ai-coding-dictionary/agent) reaches for it when changes keep breaking things across a codebase.

It sits outside the build loop — it is not a step in the main loop but something you run periodically to queue up more work to improve the codebase. The four situations it gets used in:

| Situation | How it is used |
| --- | --- |
| Routine upkeep | Run it every few days, or whenever a spare moment appears, to stop structure rotting between features. |
| Before a big build | Point it at the [spec](https://www.aihero.dev/ai-coding-dictionary/spec): "how can we make this change easy?" This is the most effective prompt for it. |
| Brownfield audit | Run it on a large, unstructured or [vibe-coded](https://www.aihero.dev/ai-coding-dictionary/vibe-coding) repo to find out what shape it is actually in. |
| Legacy test work | Use it to find the missing seams first, before writing tests against untestable code. |

Where it is confusable with siblings:

- For designing one module you have already chosen, use [codebase-design](./codebase-design.md) — that is the bench, this is the survey that finds what to put on it.
- For a whole effort too big to hold in one session, use [wayfinder](./wayfinder.md).
- For "this specific thing is broken," use [diagnosing-bugs](./diagnosing-bugs.md). It hands back here when the real finding is that there is no good seam to lock the bug down.

## Prerequisites

None to run it. It reads `CONTEXT.md` and any ADRs in `docs/adr/` if they exist, and speaks in your domain's own nouns when they do — a candidate reads as "deepen the Order intake module," not "refactor the FooBarHandler."

The visual review appears in chat. If an HTML page is useful, it goes to `<tmpdir>/architecture-review-<timestamp>.html`, outside the repo, with a preview when possible. During the grilling loop the skill may add or sharpen terms in `CONTEXT.md`, creating it if needed, and offer to record a rejected candidate as an ADR so a future run does not re-suggest it.

## Depth, and the review that hunts for it

The skill turns on one idea: **depth**. A deep module puts a lot of behaviour behind a small, stable interface. A shallow one leaks its implementation through an interface nearly as wide as the code beneath it. The review is a hunt for shallowness — pure functions extracted only for testability while the real bugs live in how they are called (no **locality**), modules leaking across their **seams**, a concept you cannot understand without opening five files — and a proposal for the deepening that fixes it.

Each candidate shows the files involved, the friction, a plain-English solution, the benefit stated in terms of **locality** and **leverage**, a before/after diagram when it clarifies the change, and a recommendation strength. [Tool fit](../productivity/tool-fit.md) chooses an in-chat diagram, image, or interactive view the host can show. A page is optional; a temporary local path by itself is not a review visible from another device.

| Badge | What it means for you |
| --- | --- |
| `Strong` | The deletion test passes clearly and the friction is real. Take these seriously. |
| `Worth exploring` | Plausible deepening, but the payoff depends on where the code is going next. |
| `Speculative` | Surfaced for completeness. Most of these are safe to ignore. |

The review ends with a **Top recommendation** — the one it would tackle first — and then the skill stops and asks which candidate you want to explore. Nothing has been decided at that point, and no code has moved.

## What happens after you pick one

Picking a candidate starts a [grill-me](../productivity/grill-me.md) interview over it: constraints, what sits behind the seam, which tests survive, what the deepened interface should look like. The output of that session is a decision, not a diff. From there the normal flow applies — take the decision into [to-spec](./to-spec.md), then [to-tickets](./to-tickets.md), then [implement](./implement.md).

## Common questions

**It grilled me for an hour about one idea instead of showing me options. Can I turn that off?**

Yes — say so when you invoke it ("show the options, then stop"). The visual review comes first and the grilling loop starts only after you pick a candidate. [Attention modes](../productivity/attention-modes.md) can also keep later questions short when you are On the side. If the agent starts interviewing you before showing options, ask for the candidate review first.

**The report opened as unstyled raw HTML with no diagrams. What happened?**

An optional HTML page uses inline CSS and diagrams, so it remains readable offline or in a locked-down browser. The agent previews and checks the rendering when the host allows it; the candidate summary remains in chat either way.

**It gave me twelve candidates. Do I work through them in the same session or start a new one?**

Choose one candidate to grill at a time. Working through several in one conversation can fill the [context window](https://www.aihero.dev/ai-coding-dictionary/context-window) with the review and domain decisions. Keep the chosen candidate and its evidence, whether from the chat review or an optional HTML page, as input to later planning or implementation. Other candidates can wait; there is no need to turn every suggestion into a ticket.

**How should I prompt it?**

With the next thing you are building in mind. Where a big build is coming up, point it at the spec and ask "how can we make this change easy?" An unprompted run scans for hot spots on its own, which is fine for routine upkeep, but naming a direction is what makes the report actionable.

**Does it work on a large legacy codebase?**

Partly. It is strong on big existing codebases lacking consistent structure, and it is the recommended upkeep mechanism after any one-time structural setup. The honest counterweight: users with genuinely out-of-control projects report it "helped a little but still doesn't seem to cut it," and one developer with an eight-year legacy codebase reported the model going in circles where the same skill produces a clean graph on a tidy repo. There is no dedicated `/refactor` skill for that case yet. If the codebase has no shared vocabulary at all, [grill-with-docs](./grill-with-docs.md) to establish one first tends to make this skill's output much better.

**How is this different from `/codebase-design`?**

`/codebase-design` is a reference, not a session driver. It supplies the vocabulary — module, interface, depth, seam, adapter, leverage, locality — and this skill borrows it. Pointing a fresh agent at `/codebase-design` as the thing to "do" is a known failure: with no process of its own to follow, the agent invents one, re-explores code and runs for a very long time before asking you anything. Drive with this skill; consume that one.

**Will it ever tell me the codebase is fine?**

Rarely, and you should know that going in. The skill is built to output findings, so the framing pushes it toward producing candidates rather than concluding that nothing is wrong. The strength badges are the defence — a report where everything is `Speculative` is the skill telling you it found nothing, in the only way it knows how.

**Does it work in Codex or another harness?**

Yes. The agent can explore the codebase directly, or delegate a bounded independent area when the host supports subagents and the extra cost is justified. [Tool fit](../productivity/tool-fit.md) adapts the presentation to what the current [harness](https://www.aihero.dev/ai-coding-dictionary/harness) can display. If it creates an HTML page, the in-chat candidate summary still carries the result.

**How do I actually implement deep modules in TypeScript?**

There is no good answer shipped with the skill. The recurring request is for a `TYPESCRIPT.md` giving concrete file and module layouts for the principles, and it does not exist. The skill will tell you where a deepening belongs and what should sit behind the seam; translating that into a package or directory structure is currently on you.

## It's working if

- The candidates name your domain's concepts, not invented class names — "the Order intake module," not "the FooBarHandler."
- The candidates cluster in files you have edited recently, not in dormant corners of the repo.
- The candidate review is visible in chat; an HTML page appears only when it makes the review more useful.
- It stops after the review and asks which candidate you want, rather than continuing on its own.
- Each candidate explains the payoff as locality or leverage, and says which tests get simpler — not just "this is cleaner."
- Rejecting a candidate for a durable reason gets you an offer to record an ADR, so the next run does not re-suggest it.

## Where it fits

`re-architect` is **periodic maintenance** — run it every few days, outside any chain, to queue up work rather than to do it. Its neighbours are [codebase-design](./codebase-design.md), which owns the depth-and-seam vocabulary every candidate is written in, [grill-me](../productivity/grill-me.md), which walks the decision tree once you have chosen a candidate, and [domain-modeling](./domain-modeling.md), which keeps `CONTEXT.md` and the ADRs current as the decision settles. What it produces is an idea, which re-enters the main build flow at [grill-with-docs](./grill-with-docs.md) or [to-spec](./to-spec.md). For which skill fits a situation, [advise](./advise.md) is the router over the whole set.
