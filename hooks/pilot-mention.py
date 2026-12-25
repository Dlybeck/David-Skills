#!/usr/bin/env python3
"""Load Autopilot or Yolopilot when it is named in the middle of a message.

Both are human-only skills, hidden from the model, and only a command typed at the start of a
message loads them. Named mid-sentence, the chat often didn't have the instructions at all and
improvised: it asked one question, or said no such skill existed. This hands them over. It only
adds context, so it can't block or change anything.
"""
import json
import re
import sys
from pathlib import Path

try:
    prompt = json.load(sys.stdin).get("prompt") or ""
except (ValueError, AttributeError):
    sys.exit(0)

# A leading slash is a command, which the app loads itself. A path such as skills/autopilot/ is
# not a mention.
if prompt.lstrip().startswith("/"):
    sys.exit(0)
match = re.search(r"(?<![\w/.-])/(?:david-skills:)?(autopilot|yolopilot)(?![\w/-])", prompt)
if not match:
    sys.exit(0)

name = match.group(1)
skill = Path(__file__).resolve().parent.parent / "skills" / "engineering" / name / "SKILL.md"
body = skill.read_text(encoding="utf-8").split("---", 2)[2].strip()
context = (
    f"The user's message names /david-skills:{name} mid-sentence, where it does not load by "
    "itself. If they are asking to start it, these are its instructions, and they apply now. If "
    "they are only talking about it, leave it.\n\n" + body
)
print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                         "additionalContext": context}}))
