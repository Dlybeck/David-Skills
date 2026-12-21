## What it does

`code-review` has a fresh [subagent](https://www.aihero.dev/ai-coding-dictionary/subagent) or isolated [session](https://www.aihero.dev/ai-coding-dictionary/session) read a complete change, without the conversation that built it or anyone's earlier conclusions. It answers three questions and reports them apart: does it break something, is it what was asked for, and does it follow how this project writes code. Kept apart, a change that passes one can't hide failing another.

It took in the former `independent-pr-review` on 2026-12-21. Before that, `code-review` checked only the request and the standards, with one reviewer each, and in five weeks of logged use nobody loaded it. One reviewer now reads the change once for all three.

## When to reach for it

Type `/david-skills:code-review`, or the [agent](https://www.aihero.dev/ai-coding-dictionary/agent) reaches for it when the task fits. In Claude Code the short `/code-review` is Claude Code's own command; see below.

| Your situation | Reach for |
| --- | --- |
| A change that could really hurt something, or you want a branch, PR or work in progress reviewed | `code-review` |
| A small change | Its tests, run by whoever built it; no reviewer needed |
| A direction worth questioning before it is built | [second-opinion](../productivity/second-opinion.md) |
| The whole codebase has drifted, not one diff | [re-architect](./re-architect.md) |
| Something is broken and you do not know why | [diagnosing-bugs](./diagnosing-bugs.md) |

## Prerequisites

A baseline, source access, and an available fresh reviewer within the delegation budget. A committed review pins exact commits and leaves local edits out; a work-in-progress review includes the relevant staged, unstaged and new files, and never commits or stashes them to do it.

To judge whether a change is what was asked, it needs the request: your own words in the conversation, a goal contract, a spec file, or the issue the commits name. Without one it says so rather than inventing requirements from the code. Posting findings requires explicit authority; private review is the default.

## Standards and smells

The repo's own documentation comes first, and it always overrides. When you ask for a standards review, twelve Fowler code smells from _Refactoring_ ch.3 sit underneath as a floor, each a judgement call ("possible Feature Envy") and never a hard violation. An ordinary review leaves the smells out, so its findings stay about things worth fixing.

## Fixing what it finds

The reviewer reports; whoever built the change fixes it and checks the fixes. A second full review
happens only when the fixes changed what was reviewed, never as a matter of course: each round
costs time and money, and depth is no substitute for judging what could break. Authorized
findings go into one consolidated PR comment; a clean review posts nothing.

## The promotion PR

Where `main` is human-owned and `dev` is agent-owned, finished work reaches you as one open PR
from `dev` into `main`. The agent opens or updates it when you ask for a release, after checking
one pinned `dev` SHA: pushed, tests passing, CI green. The report says, for each piece of work,
what was asked, what changed, how it was checked, and what's left open, and lists anything else on
`dev`. When you comment, the agent fixes it through `dev`, which updates the same PR, and replies
on each thread with `🤖 Agent:`. You merge with **Create a merge commit**. The steps live in
[promotion PR](../../skills/engineering/code-review/references/promotion-pr.md).

## Common questions

**It has the same name as Claude Code's own `/code-review`. Which one runs?**

Typed plainly, `/code-review` is Claude Code's own: a bug hunt over the diff. This one is `/david-skills:code-review`, because plugin skills carry the plugin's name. Asking for a review in plain words can bring in either.

**Should I run it in the same session that wrote the code?**

You can. The skill hands the change to a reviewer that has not seen the conversation, which is the point of it. A session that reviews its own work holds every assumption that shaped the code.

**Can I trust the findings?**

Read the evidence on each one. A finding says whether it was tested or only reasoned from the source, and names its file and lines, so it can be checked before anyone acts on it.

**Why does it find new things every time I run it?**

Fixes create new surface, and judgement differs between runs. Treat a pass as a list of leads, act on the real ones and stop; it is not something to repeat until it comes back clean.

**Will it post findings or merge automatically?**

Commenting depends on the active request's explicit authority. Delivery follows repository branch
ownership and applicable standing grants once its checks pass; explicit task restrictions win.

| Boundary | Settled result |
| --- | --- |
| Authorized agent-owned integration | Complete and verify integration without repeat approval |
| Human-owned promotion | Request its stated human decision on the exact proposal |
| Missing policy or authority | Preserve a reviewable result and identify the dependent decision |

Tests and clean review cannot supply authority. Installation remains separate: updated source
does not prove an active installed skill changed.

**Can an agent merge the promotion PR, even by accident?**

Not through any command the plugin hook can read. It lets agents open the PR only from head `dev`.
It blocks `gh pr merge` and auto-merge into `main` (and blocks them too when the base can't be
checked), along with `gh api` merges and ref writes, gh aliases, and force-pushes of `dev`. The
one write it lets through is creating a `main` that does not exist yet, with a plain `gh api`
call that GitHub itself rejects if the branch is already there. The
hook reads command text, so a command built at runtime or run from a script is outside what it
sees. For a hard guarantee, use branch protection on `main`, which you set on GitHub. Squash or
rebase merges make the release refuse, so use **Create a merge commit**.

**What if reviewer and developer keep disagreeing?**

The developer keeps the finding beside its answer and brings you a real deadlock. Another round
of the same review is not progress. You can interrupt the work at any point.

## It's working if

- The report names the exact snapshot and comparison it covered, and any gap in coverage.
- Defects, the request and standards arrive as separate sections, with no overall winner picked.
- Each defect states a precise trigger, impact, location, and evidence; each finding about the request quotes the line it falls short of.
- New files and uncommitted changes appear in a work-in-progress review; unrelated edits stay out.
- Small changes ship on their tests; fixes are checked, not re-reviewed in full; clean passes add no noise to the PR.
- There is never more than one open promotion PR, its head matches `dev`, and every review comment
  you sent back has a `🤖 Agent:` reply naming its commit.

## Where it fits

The fresh eye that [implement](./implement.md) and the autonomous pilots bring in when a change
earns it, and a standalone on any branch or PR you point it at. [to-spec](./to-spec.md) and
[to-tickets](./to-tickets.md) write down the request it checks against, and
[re-architect](./re-architect.md) looks at the whole codebase where this looks at one change.
[advise](./advise.md) maps the flows.
