---
name: code-review
description: "Have a fresh reviewer read a change for real defects, for whether it is what was asked, and against the repo's written standards. Whoever built a change reads what they meant, not what is there, so their own second look misses the same things, and tests only cover what they thought of. For a change that could really hurt something if it's wrong, before it lands or goes live, and for any review of a branch, PR or work in progress."
---

# Code Review

Review the full proposed change in a **fresh context**: a fresh eye catches what the builder
can't see. Use it when the change could really hurt something or the owner asks (`/implement`'s
"Check by judgement"); a small change needs only its tests.

It answers three questions, and keeps the answers apart so that passing one can't hide failing
another:

- **Defects** — does it break something? This always runs.
- **The request** — is it what was asked for? Working code can still be the wrong thing.
- **Standards** — does it follow how this project writes code?

## Inputs and independence

Pin what is under review before anyone reads it:

- **A PR or committed branch:** the repository, the PR identity when there is one, and the exact
  base-tip and head commit SHAs. Local uncommitted work stays out of it unless the owner includes it.
- **Work in progress**, alone or on top of a branch's commits: the base SHA plus the in-scope staged, unstaged and untracked changes. Take
  `git diff <base>` for the net change, `git diff --cached` and `git diff` for differences that
  cancel out, and `git ls-files --others --exclude-standard` for new files, which a diff omits. A
  reviewer that can't see this working tree needs a captured patch and the new files. Don't commit
  or stash just to review, and leave out unrelated edits.

Use the owner's baseline, or the one the calling work established; ask only if it stays unclear.
Reject a bad ref before dispatch, and report "no changes in scope" only after checking every layer.

Also supply the request: what the owner asked for in this conversation (quoted accurately, with
later corrections), a goal contract, a spec file, or the issue the commits name. If none can be
found, the reviewer says "no request available" for that question; it never infers the
requirements from the code. Posting authority is a separate input; default to private reporting.

If this context contains implementation discussion or earlier reviewer conclusions, dispatch one
new reviewer with only those inputs, this skill, and access to source/guidance. Before dispatch,
read the current host adapter: [Codex](references/codex.md) or
[Claude Code](references/claude-code.md). On other hosts, inspect the documented fresh-context
control. Verify isolation rather than assuming a tool name guarantees it. If unavailable or
outside the delegation budget, report the independence gate unmet; local self-review may help
but cannot settle it.

The dispatched reviewer is already the reviewer: perform the review directly, invoke no review
skill again, spawn no additional agents, never fix code, and return findings to the developer. Read
requirements as primary scope evidence; exclude implementation transcripts, developer explanations
of the fix, prior reviews, and PR discussion containing earlier conclusions. Inspect source and
repository guidance directly.

## Inspect the pinned proposal

1. Resolve the commits and record the base tip, head, and their merge base. For a PR, verify its
   repository, target branch, and remote head match the inputs. A mismatch requires reconciliation,
   not a review of whichever checkout happens to be current.
2. Read root and scoped repository instructions applicable to every changed path, with normal
   precedence (`AGENTS.override.md`, `AGENTS.md`, configured fallbacks). Inspect relevant callers,
   tests, and invariants beyond the hunks. Explicit user scope overrides general guidance.
3. Enumerate the complete changed-path list and inspect the full merge-base-to-head diff, not only
   the latest fix commit. With Git, use `git diff --name-status <merge-base> <head>` and
   `git diff <merge-base> <head>`. Read files from the pinned tree or a verified clean snapshot;
   do not let local dirty files contaminate a committed review. For work in progress, inspect every
   layer pinned above, and say so if files change while you read. Reconcile connector
   pagination/truncation. Report unreadable, binary, unavailable, or omitted coverage; incomplete
   review is not a settled result.
4. **Defects:** read [references/rubric.md](references/rubric.md) and apply it to all candidate
   findings. Safe isolated checks may support evidence within the supplied authority; otherwise
   label the finding static. Never execute protected writes or bypass a hook to reproduce a finding.
5. **The request:** look for what was asked and is missing or partial, what was built and not asked
   for, and what looks done but is done wrongly. Quote the line of the request for each finding.
6. **Standards:** check the repository's documented standards. Read
   [references/standards.md](references/standards.md) for the code smells when the owner asked for
   a standards review; otherwise the documented rules are enough.

## Return and comment

Return the reviewed head (or the work-in-progress snapshot), base tip/merge base, coverage and
validation limits, and every actionable finding under **Defects**, **The request** and
**Standards**. Report a finding once, where it fits best, and don't pick one overall winner across
the three.

For each defect give an imperative `[P0]`–`[P3]` title, exact head file/short line range
overlapping the diff, and one concise paragraph covering trigger, expected/actual behavior,
impact, and correction direction. Distinguish tested evidence (command/result) from static
reasoning. For repository-rule-supported findings, cite the smallest applicable guidance range;
ordinary bugs do not need an invented rule citation. Give findings about the request a priority
too, so whoever fixes them can weigh them together; a smell is a suggestion and gets none.

When PR commenting is explicitly authorized, publish **one consolidated comment per reviewed
snapshot** containing the head SHA and the distinct actionable findings with pinned source links.
Check whether the same head/findings were already posted to avoid duplicates; this bookkeeping
happens after independent analysis. If the remote head moved, return the stale-head result privately
and arrange a fresh review before posting or settling. With no actionable findings, return a private
receipt and **post no PR comment**. A clean review means none found in the inspected scope, not
universal correctness. No review result authorizes merge or installation.

## Fixing and delivering

The reviewer only reports; whoever built the change fixes and delivers it. See
[references/developer-loop.md](references/developer-loop.md) for fixing findings without
re-reviewing in circles, and for delivering by repository policy.
