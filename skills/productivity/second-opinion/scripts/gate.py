"""The gate agy asks before every tool call, inside the box (a PreToolUse hook).

It exists because agy's own "allow" rule matches a path as written: `<copy>/../anything` got past it.
Here a path is resolved first, links and `..` included, and only what lands inside the copy may be
read. Besides reading, only web search gets through; a page is never opened.

A hook that crashes lets the call go ahead, so this answers "deny" for anything it doesn't
understand, and the safety test and the watcher check its work.
"""

import json
import os
import sys

PROJECT = "/work/project"
FREE = {"search_web", "manage_task"}
READS = {"read_file", "view_file", "list_dir", "find_by_name", "grep_search"}


def paths(value, key=""):
    if isinstance(value, dict):
        return [p for k, v in value.items() for p in paths(v, str(k))]
    if isinstance(value, list):
        return [p for v in value for p in paths(v, key)]
    if isinstance(value, str) and ("path" in key.lower() or value.startswith(("/", "file:"))):
        return [value]
    return []


def allowed(name, args):
    if name in FREE:
        return True
    if name not in READS:
        return False
    named = paths(args)
    if not named:
        return False
    for given in named:
        # a file: address or a relative path isn't something to guess about
        if not given.startswith("/"):
            return False
        real = os.path.realpath(given)
        if real != PROJECT and not real.startswith(PROJECT + "/"):
            return False
    return True


def main():
    try:
        call = json.load(sys.stdin)["toolCall"]
        ok = allowed(call["name"], call.get("args") or {})
    except Exception:  # noqa: BLE001 - anything unreadable is refused
        ok = False
    print(json.dumps({} if ok else
                     {"decision": "deny", "reason": "Not available here: you can read files inside "
                                                    f"{PROJECT} and search the web, nothing else."}))


if __name__ == "__main__":
    main()
