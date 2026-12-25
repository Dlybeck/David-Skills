---
name: grill-me
description: "Interview the user hard about a plan, decision or idea, a round of questions at a time, until nothing that matters is left unsettled. A plan nobody pushed on hides the choices nobody noticed making. For when they want their thinking stress-tested, or say anything about being grilled."
---

Interview the user rigorously until the requested decision is understood. Bound the **design
tree** to that decision: reuse settled answers and existing context; do not expand a small change
into an interview about the whole product. Each material decision branches into those that depend
on it.

Work the tree in **rounds**. The **frontier** is the material decisions whose prerequisites are
settled. Each round puts that frontier to the user together, highest-impact first, with a large
one spread over more rounds; skip what new context has answered. Wait for the user's answer before
the next dependent round.

A phone, a goodbye or a reply typed in fragments changes how a question is worded, never how many
get settled. Keep each one short enough to answer by number. Whoever asked to be grilled asked for
the long talk.

Format a specific choice like so, with a recommendation the user can accept in a short reply:

```
❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

For an opening question about intent or a hard limit, omit the recommendation when any answer
would be a guess about the user's priorities. Keep the prompt short and answerable aloud.

Each round the user answers reshapes the tree — settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job: inspect the environment directly for cheap lookups. Delegate only
substantial independent investigation within the user's budget; ask other settled-frontier
questions while it runs. Material choices not already delegated are the user's — ask and wait.
Use `/tool-fit` when an available source or visual would make a question easier to answer.

The session is done when no material decision in the agreed scope remains unresolved. State any
reversible assumptions and deferred choices instead of silently deciding them. Obtain confirmation
of the compact shared understanding before acting on a proposal from the interview; an explicit
confirmation already given counts. If the user stops answering, the questions stay open and what
depends on them waits.
