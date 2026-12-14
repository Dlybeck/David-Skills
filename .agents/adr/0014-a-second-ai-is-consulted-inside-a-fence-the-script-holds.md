# A second AI is consulted inside a fence the script holds

## Context

A second kind of mind helps where work is thinking rather than doing. David had been copying text
between Claude and Google's Antigravity app by hand. Google's terms allow running its unmodified
`agy` as a tool from another harness, and forbid using its sign-in anywhere else.

`agy` is a whole agent, not a model: it can run commands, write files and run a project's own hooks
without asking. Tested on 1.5.30, its permission rules are not enough on their own: a planted secret
in `/tmp` was once read, and a path written with `..` can get past an "allow" rule.

## Decision

One small skill, `second-opinion`, carries the idea, and one script holds the safety, so none of it
depends on an agent's judgement:

- a throwaway copy of the project (tracked and new files; no ignored files, secrets, agent folders or
  outward links), since `agy` runs hooks from `.agents` and its siblings unasked;
- a `bwrap` box with an emptied environment, and only the conversation's own `agy` folder plus the
  sign-in files, so other conversations are not there to be seen;
- an agent definition that offers only reading and web search, a `PreToolUse` gate that resolves
  every path before allowing it, permission rules behind that, and a watcher on the event stream;
- a safety test with planted traps, checked on disk, that every new `agy` version or script change
  takes before use.

Web search is allowed and page opening is not: a search goes to Google, which has the files anyway,
while a page's address could carry them to a stranger. In 1.5.30 headless runs search is a separate
tool that runs on Google's side, and no page-reading tool is offered.

## Consequences

It is Linux only. Gemini cannot search inside files or run anything, so it reads files one by one and
whatever depends on a command's output has to be put in the question. The sign-in file is inside the
box because `agy` needs it; the model is kept from it by the gate and the rules, not by the box. The
box shares the network, which `agy` needs.

The copy and box began from `metavert-io/multi-review` (MIT); its notice is kept beside the scripts.
