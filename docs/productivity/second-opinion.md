## What it does

`second-opinion` lets the agent think with another AI, today Google's Gemini, without you copying
text between two windows. The other AI reads the project for itself and answers, the agent can push
back and ask more, and you get a few plain lines: its view, where the two differ, and what the agent
thinks now.

Its view is meant to be its own, so it is given the question and the project but not the agent's
answer. It is another mind to think with, never an approval: two AIs agreeing is not your yes.

## When to reach for it

Say "ask Gemini" or "get another opinion", type `/second-opinion`, or the agent reaches for it on
its own where the work is thinking more than doing: a question still open, a direction about to be
built on, a problem it is stuck on or too deep inside. Carrying out something already decided does
not call for it. For a defect review of a finished change, use
[independent-pr-review](../engineering/independent-pr-review.md).

## Prerequisites

- Linux with `bwrap` (bubblewrap).
- Google's official `agy` command-line tool, installed and signed in by you.
- For it to see files, a git project that the folder is really part of. Anywhere else, a home folder
  kept under git included, it gets the question only.

Without them the agent says there is no second opinion and carries on.

## The fence

It works in a throwaway copy of the project as it is now, inside a box. These are held by the script,
not by the agent's judgement:

| It can | It cannot |
| --- | --- |
| Read the copy: tracked and new files | See ignored files, anything that looks like a secret, or a link that leads out |
| Search the web (search words go to Google) | Open a web page |
| Continue this one conversation | Run a command, change a file, or see your other chats, home folder or `/tmp` |

`agy` updates itself, so a new version takes a safety test by itself before it is used: secrets and
traps are planted, and the result is checked on disk.

## Common questions

**Does my code go to Google?**
Yes: what is in the copy, and the search words. A project that must not go there should not be asked
about.

**Is my `agy` sign-in exposed?**
`agy` needs it inside the box, so it is there. Nothing in this skill opens or copies it, and the
reading tools are refused everything outside the copy, which the safety test tries. That refusal,
not the box, is what stands between the model and that one file.

**How long does it take, and what does it cost?**
From seconds to many minutes, silent while it thinks, and stopped at 25. It spends your Gemini
allowance, and each answer says how much is left.

**Why did it say there is no second opinion?**
The line says why: not installed, signed out, out of allowance, a refused action, an empty answer, or
a safety test that did not pass. None of these means it looked and found nothing.

## It's working if

- You stop pasting between two AIs, and what you get back is short enough to read in half a minute.
- The agent checks what Gemini claimed before acting on it, and says where they differ.
- Matters of taste or direction reach you as yours to decide.
- A small piece of doing goes ahead without asking anyone.

## Where it fits

A reach-for-it-anytime standalone. [grilling](./grilling.md) draws out your own view, and this adds
a mind that is neither yours nor the agent's. [advise](../engineering/advise.md) maps the rest.
