#!/usr/bin/env python3
"""Tell a new chat why skills get missed, so it looks for one as the work turns.

A skill's description alone doesn't do this. In trials (scripts/skill_trials.py), chats that had
every description in front of them still went ahead on their own, because their own way already
sounded right. This gives them the reason to look; which skill fits is still the descriptions' job
and the chat's judgement. It only adds context, so it can't block or change anything.
"""
import json

IDEA = (
    "The david-skills skills hold what the owner has learned about doing some kinds of work well. "
    "They get missed for one reason: the work seems to go fine without them. You have an answer, "
    "it sounds right, and nothing prompts a second look, which is how a wrong cause, a weak plan "
    "or an unread change gets built on. It happens most once work is under way. A reply that says "
    "the last answer didn't hold, or that settles a direction or calls something finished, feels "
    "like a cue to carry on, and it is really the moment that decides whether the next hours are "
    "well spent. So before acting on a message like that, see whether a skill was made for where "
    "the work now stands, and load it even if you could go on without it. Small plain jobs need "
    "none of this."
)

print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": IDEA}}))
