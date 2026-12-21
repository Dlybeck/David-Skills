## What it does

`grill-me` takes a **loose idea** or a decision you want to revisit and helps you understand it. You do not need a worked-out plan to start. The [session](https://www.aihero.dev/ai-coding-dictionary/session) chooses the highest-impact ready questions from the **frontier** while reusing settled context. [Attention modes](./attention-modes.md) makes that a manageable round when you are Focused or a short, broad-first exchange when you are On the side.

It is **[stateless](https://www.aihero.dev/ai-coding-dictionary/stateless)**. It writes no files and leaves no workspace behind. The only thing it leaves is a sharper version of the idea, in your own head.

## When to reach for it

Type `/grill-me`, or the [agent](https://www.aihero.dev/ai-coding-dictionary/agent) reaches for it when you want an idea pushed on. Other skills run it too whenever they need an interview. Start fresh for an independent challenge, or keep the current conversation when you want to revisit a particular decision without losing settled context.

Reach for it as soon as you have an idea worth taking seriously — a feature, a product direction, a business call, a piece of writing — and long before you have worked out what it involves. Vagueness is not a reason to wait; it is the thing the session eats. If you can already specify the thing precisely, you don't need to grill it.

Which of the three grilling skills you want depends on what is in front of you:

- **Anything, anywhere** — `grill-me`. It needs no repo and writes no files, and the subject doesn't have to be code.
- **A codebase to align against** — [grill-with-docs](../engineering/grill-with-docs.md). The same interview, but [stateful](https://www.aihero.dev/ai-coding-dictionary/stateful): it reads your code and keeps what it learns in `CONTEXT.md` and ADRs.
- **Too big for one session** — [wayfinder](../engineering/wayfinder.md). It charts the effort as a map and runs grilling sessions inside it.

Make the boundary explicit: discussion only until you authorize implementation. The skill does not require changing your harness mode.

## The round, the frontier, and who decides

Three ideas carry the whole skill.

The **design tree** is the model of the scoped decision and its dependencies. The **frontier** contains questions ready to ask. A **round** is a manageable selection from it, not a requirement to ask every available question at once.

For a specific choice, questions are numbered and titled behind a `❓`, with the agent's recommended answer on a separate `➡️` line. That lets you answer by number or accept a recommendation in a few words. An opening question about your intent or hard limits may have no recommendation: guessing your priorities would bias the answer. In an On the side exchange, the prompt stays short enough to answer aloud.

Facts are the agent's job: cheap [environment](https://www.aihero.dev/ai-coding-dictionary/environment) lookups happen directly. A [sub-agent](https://www.aihero.dev/ai-coding-dictionary/subagent) is reserved for substantial independent investigation within your budget. [Tool fit](./tool-fit.md) can bring an available source or visual into the conversation when it helps you decide. Material choices you have not delegated come back to you. The agent confirms a compact shared understanding before acting on a proposal from the interview; an explicit confirmation already given counts. If you leave first, work already within the task's authority can continue while open human choices remain visible.

The honest limit: the frontier is the agent's judgement, not a computed graph. It can put two questions in one round and only afterwards discover that one answer should have changed the other. There is no guard against that beyond telling it, which reopens the affected branch in the next round.

## It's a conversation, not an interview

The skill asks the questions, but **you** own the scope. That is the part people miss, and it separates a session that turns an idea into decisions from one that produces confident nonsense.

The failure mode is **passivity** — answering "agreed, agreed, agreed" for forty questions and coming out with a plan the agent wrote and you nodded at. It feels productive because it was long. Nothing was actually decided, and the result carries a certainty it hasn't earned.

Being active means steering. Push back on a question pitched beneath the fidelity you need. Say when the scope is drifting. Answer "I don't know" and mean it. This skill is built to aid an engineer, not to replace one: what comes out tracks the quality of your answers, not the number of questions asked.

The opposite error is real but rarer — staying in the interview so long you never reach code.

## Grillable and ungrillable

Some questions can be answered by talking. Others can't, and no amount of grilling will get you there.

"One long form or three pages?" and "how should this interaction feel?" are **ungrillable** — they need something to react to. When you hit one, stop grilling. Build the throwaway version with [prototype](../engineering/prototype.md), look at it, then come back and answer in one line.

Talking your way through an ungrillable question is where sessions balloon. The agent keeps rephrasing, you keep guessing, and the scope grows to fill the uncertainty.

## Common questions

**How many questions should I expect, and how do I know when it ends?**
There is no target count. It ends when the material decisions in your agreed scope are resolved and the shared understanding is confirmed. A small decision may need only a short exchange; assumptions and deferred choices should be named rather than hidden.

**It asked me two hundred questions. What went wrong?**
Usually the scope was too large. Ask the agent to break the work into smaller pieces first, then grill each one. Very long sessions also drift into the **[dumb zone](https://www.aihero.dev/ai-coding-dictionary/smart-zone)**, where the [context window](https://www.aihero.dev/ai-coding-dictionary/context-window) is full enough that the questions get worse.

**Can I go back to one question at a time?**
Yes. Say "on the side" when you have little attention, or ask for one question at a time while staying Focused. For a standing preference, add this to your global `CLAUDE.md` or `AGENTS.md`:

```
When grilling, ask one question at a time.
```

**What if I genuinely don't know the answer?**
Say so. "I don't know" is a real answer, and a question you can't answer is usually a sign to prototype rather than to guess.

**Do I start a fresh session before writing the spec?**
No. The value of the session is the [context](https://www.aihero.dev/ai-coding-dictionary/context) you just built. Hand the same conversation straight to [to-spec](../engineering/to-spec.md).

**Does the model matter?**
More than for most skills. Grilling leans on the [model](https://www.aihero.dev/ai-coding-dictionary/model)'s own sense of how systems break, so give it your best one. Implementation mostly follows context and tolerates a cheaper model.

**Asking a whole round at once must lose the questions my earlier answers would have raised. Doesn't it?**
This is the most common objection to the round design, and the frontier is the answer to it: a round only ever contains questions that do not depend on each other, so no answer in a round can invalidate another question in that round. Answers still reshape everything downstream — the next round is recomputed, not pre-written. What you lose is smaller than "all questions at once" implies, and larger than nothing: see the frontier's limit above.

**It ran out of questions and started building.**
A confirmation gate exists for a new proposal from the interview: an empty frontier alone does not authorize acting on it. Weaker and faster [models](https://www.aihero.dev/ai-coding-dictionary/model) still break this — they may collapse the interview into a couple of questions and start building. The agent can continue work the active request already authorized while you are away, but it must leave unsettled human decisions open.

**It answered its own questions instead of asking me.**
That is a bug in the run, not the intended behaviour, and it was the reason facts and decisions were separated in the skill's text. It shows up most when another skill runs `grill-me` inside a resolve-this-ticket frame, where the surrounding task reads as licence to keep moving. On the side is still a live exchange, even if you answer briefly or leave before every detail is settled. A grilling session that nobody answers has produced the agent's opinion rather than yours.

**Can I cap the number of questions?**
Yes: state your question budget or ask for only the highest-impact unresolved decisions. The default is scope-based, not a fixed count. If a cap leaves material uncertainty, the agent should name it rather than pretend the discussion is complete. You can narrow the scope, defer a choice, or authorize a reversible assumption.

**What happened to `/grilling`?**
It was the same interview under a second name, and `grill-me` only pointed at it. The two became one on 2026-12-21, under the name people type.

## It's working if

- You disagree with something. A session with no pushback from you is a session you didn't need.
- Questions arrive in manageable rounds when Focused, or one short broad-first exchange at a time when On the side; later questions build on what you said earlier.
- You end up somewhere you didn't expect, because a question surfaced a decision you had been making implicitly.
- At the end you could defend each choice to someone who wasn't there.

## Where it fits

`grill-me` is a **standalone you can run anywhere, on anything**. Being stateless is what makes it portable: no repo, no workspace, no setup, and no assumption that the idea is even about software. People point it at business decisions, at writing, at what to do next — anything that won't sit still in their head.

That portability is the whole difference from [grill-with-docs](../engineering/grill-with-docs.md), which runs the same interview but reads a codebase to align against and records what it learns as `CONTEXT.md` and ADRs. `grill-me` is the one source of the interview itself: [wayfinder](../engineering/wayfinder.md), [triage](../engineering/triage.md) and [re-architect](../engineering/re-architect.md) run it too, rather than each inventing their own.

If what you grilled does turn out to be software, you can hand the same conversation to [to-spec](../engineering/to-spec.md) and carry on into the build flow — an option, not the point of the skill. When you're unsure which flow fits, [advise](../engineering/advise.md) routes you.
