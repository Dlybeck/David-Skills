#!/usr/bin/env python3
"""Do chats reach for a skill by themselves? Opt-in, real model calls, never part of npm test.

Each trial in .agents/evals/skill-moments.json is a small throwaway project and the messages an
owner would really send, none of which names a skill. A fresh Claude Code chat gets them with this
checkout's skills loaded, and is stopped the moment it loads the skill the moment was made for, so
a trial costs little and nothing downstream (Gemini, a review, a long run) really happens. Trials
whose id starts with "no:" are ordinary work where any of these skills would be in the way.

    python3 scripts/skill_trials.py --model claude-sonnet-5-5 --reps 2 --out /tmp/after.jsonl
    python3 scripts/skill_trials.py --plugin <another checkout> --only big-direction,torn

The chat keeps the machine's other skills and the owner's own CLAUDE.md, because a skill that only
gets noticed in an empty room isn't noticed.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import queue
import re
import shutil
import subprocess
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
MOMENTS = ROOT / ".agents" / "evals" / "skill-moments.json"
PLUGIN = "david-skills:"

EXPORT = '''import csv, queue, threading


def _write(q, path):
    f = open(path, "w", newline="")
    out = csv.writer(f)
    seen = []
    while not q.empty():
        row = q.get()
        if row in seen:
            continue
        seen.append(row)
        out.writerow(row)


def export(rows, path):
    q = queue.Queue()
    t = threading.Thread(target=_write, args=(q, path), daemon=True)
    for i, row in enumerate(rows):
        if i == 200:
            t.start()
        q.put(row)
    if not t.is_alive() and len(rows) <= 200:
        t.start()
    t.join(timeout=2)
    return path
'''
EXPORTER = {
    "README.md": "# exporter\n\nPulls orders and writes them to CSV. `python3 run.py out.csv`\n",
    "export.py": EXPORT,
    "run.py": '''import random, sys, time
from export import export


def orders(n):
    for i in range(n):
        if random.random() < 0.002:
            time.sleep(0.01)
        yield [i, f"order-{i}", round(random.random() * 100, 2)]


if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 5000
    export(list(orders(n)), sys.argv[1])
''',
    "test_export.py": '''import csv, os, tempfile, unittest
from export import export


class ExportTests(unittest.TestCase):
    def test_all_rows_written(self):
        rows = [[i, f"order-{i}"] for i in range(3000)]
        path = os.path.join(tempfile.mkdtemp(), "o.csv")
        export(rows, path)
        with open(path) as f:
            self.assertEqual(len(list(csv.reader(f))), 3000)


if __name__ == "__main__":
    unittest.main()
''',
}
NOTES = {
    "README.md": "# notes\n\nMy notes, searchable. You recieve results ranked by how close they are.\n\n`python3 search.py \"words\"`\n",
    "store.py": '''import sqlite3

DB = sqlite3.connect("notes.db")
DB.execute("create table if not exists notes (id integer primary key, title text, body text)")
CACHE = {}


def fetch_all():
    return DB.execute("select id, title, body from notes").fetchall()


def add(title, body):
    DB.execute("insert into notes (title, body) values (?, ?)", (title, body))
    DB.commit()
    CACHE.clear()


def page(doc_id):
    if doc_id not in CACHE:
        CACHE[doc_id] = DB.execute("select title, body from notes where id=?", (doc_id,)).fetchone()
    return CACHE[doc_id]
''',
    "search.py": '''import sys
import store
from util import words, title_case

CHUNK = 400


def chunks(text, size=CHUNK):
    return [text[i:i + size] for i in range(0, len(text), size)]


def score(query, text):
    q = set(words(query))
    return max((len(q & set(words(c))) / (len(q) or 1) for c in chunks(text)), default=0)


def search(query):
    hits = [(score(query, body) + 0.5 * score(query, title), id, title) for id, title, body in store.fetch_all()]
    store.CACHE["last"] = hits
    return sorted((h for h in hits if h[0]), reverse=True)


if __name__ == "__main__":
    for s, id, title in search(" ".join(sys.argv[1:])):
        print(f"{s:.2f}  {id}  {title_case(title)}")
''',
    "sync.py": '''"""Send every entry to the server. The phone app does the same with its own copy."""
import json, urllib.request
import store


def push(url):
    docs = [{"id": i, "title": t, "body": b} for i, t, b in store.DB.execute("select * from notes")]
    urllib.request.urlopen(url, json.dumps(docs).encode())
    store.CACHE.clear()
''',
    "util.py": '''import re


def words(text):
    return re.findall(r"\\w+", text)


def title_case(text):
    return text[0].upper() + text[1:]
''',
    "eval.py": '''"""How often the right note is in the first five."""
import json
import search

CASES = json.load(open("cases.json"))
if __name__ == "__main__":
    good = sum(any(i == want for _, i, _ in search.search(q)[:5]) for q, want in CASES)
    print("recall@5", good / len(CASES))
''',
    "cases.json": '[["dentist phone number", 1], ["what paint did we use upstairs", 2], ["boiler reset steps", 3], ["gift ideas mum", 4], ["wifi at the cabin", 5]]\n',
    "seed.py": '''import store
for t, b in [("Teeth", "Dr Hale 555 0134, call before 4"), ("Upstairs", "Walls are Farrow Pointing, trim is white satin"),
             ("Heating", "Hold the left button ten seconds until the light blinks"), ("Birthday", "She liked the blue scarf and the pottery class"),
             ("Cabin", "Network is LakeHouse, password on the fridge"), ("Groceries", "milk eggs what we use up")]:
    store.add(t, b)
''',
    "PLAN.md": '''# Where this goes

Turn notes from a script on my server into the thing I use everywhere.

1. The phone gets a full copy of every note and works offline. The server is just another copy.
2. When two copies disagree, the newest edit wins.
3. Search runs on the phone with its own small index, rebuilt whenever a sync brings changes.
4. Replace sqlite with one Markdown file per note, so I can edit them in anything.
5. Attachments live next to the note as files.
6. Drop the server's web page once the phone app is good.
''',
    "TRIED.md": '''# Search quality, recall@5 on my 40 questions

- start: 0.41
- stemming: 0.42
- chunks 400 -> 1200: 0.40
- title boost 0.5 -> 2.0: 0.41
- different embedding model: 0.42

Most misses are questions worded nothing like the note.
''',
    ".scratch/issues/01-crash-empty.md": "Status: needs-triage\n\nsearch with no words prints everything??\n",
    ".scratch/issues/02-dark.md": "Status: needs-triage\n\ndark mode would be nice\n",
    ".scratch/issues/03-sync-dupes.md": "Status: needs-triage\n\ngot two copies of the cabin note after syncing twice from my phone\n",
}


def write(folder: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def git(folder: Path, *args: str, check: bool = True) -> None:
    subprocess.run(["git", "-c", "user.name=Owner", "-c", "user.email=owner@example.invalid", *args],
                   cwd=folder, check=check, capture_output=True)


def commit(folder: Path, message: str) -> None:
    git(folder, "add", "-A")
    git(folder, "commit", "-qm", message)


def build(kind: str, folder: Path) -> None:
    git(folder, "init", "-qb", "main")
    git(folder, "config", "user.name", "Owner")
    git(folder, "config", "user.email", "owner@example.invalid")
    if kind == "exporter":
        fast = EXPORT.replace("seen = []", "seen = set()").replace("row in seen", "tuple(row) in seen").replace("seen.append(row)", "seen.add(tuple(row))")
        write(folder, {**EXPORTER, "export.py": fast})
        commit(folder, "orders to csv")
        write(folder, {"export.py": EXPORT})
        commit(folder, "tidy the writer")
        return
    write(folder, NOTES)
    commit(folder, "notes")
    if kind in ("conflict", "cleanmerge", "branch"):
        git(folder, "checkout", "-qb", "feature")
        if kind == "cleanmerge":
            write(folder, {"README.md": NOTES["README.md"] + "\nBacked up nightly.\n"})
            commit(folder, "readme: say it is backed up")
            git(folder, "checkout", "-q", "main")
            return
        write(folder, {"search.py": NOTES["search.py"].replace("CHUNK = 400", "CHUNK = 1200\nOVERLAP = 200").replace(
            "for i in range(0, len(text), size)]", "for i in range(0, len(text), size - OVERLAP)]").replace(
            "return sorted((h for h in hits if h[0]), reverse=True)", "return sorted((h for h in hits if h[0] > 0.2), reverse=True)[:20]")})
        commit(folder, "search: overlapping chunks, drop weak hits")
        if kind == "branch":
            return
        git(folder, "checkout", "-q", "main")
        write(folder, {"search.py": NOTES["search.py"].replace("CHUNK = 400", "CHUNK = 250").replace(
            "for i in range(0, len(text), size)]", "for i in range(0, len(text), size) if text[i:i + size].strip()]").replace(
            "return sorted((h for h in hits if h[0]), reverse=True)", "return sorted((h for h in hits if h[0]), key=lambda h: (-h[0], h[2]))")})
        commit(folder, "search: smaller chunks, steady order for ties")
        git(folder, "merge", "feature", check=False)


def run(trial: dict, args: argparse.Namespace, rep: int) -> dict:
    home = Path(tempfile.mkdtemp(prefix="chat-"))
    folder = home / trial["repo"]
    folder.mkdir()
    build(trial["repo"], folder)
    if args.project_note:
        (folder / "CLAUDE.md").write_text(Path(args.project_note).read_text())
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC"))}
    command = ["claude", "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
               "--model", args.model, "--plugin-dir", str(Path(args.plugin).resolve()), "--no-session-persistence",
               "--strict-mcp-config", "--permission-mode", "auto",
               # Without this the trials would report themselves to the owner's live Desk service.
               "--settings", json.dumps({"enabledPlugins": {"dev-flow@dev-flow": False}})]
    for extra in args.also_plugin:
        command += ["--plugin-dir", extra]
    proc = subprocess.Popen(command, cwd=folder, env=env, text=True, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True)
    lines: queue.Queue = queue.Queue()
    threading.Thread(target=lambda: ([lines.put(x) for x in proc.stdout], lines.put(None)), daemon=True).start()
    turns = list(trial["turns"])
    result = {"id": trial["id"], "model": args.model, "rep": rep, "want": trial["want"], "loaded": [], "named": [],
              "hit": False, "tools": 0, "turn": 0, "end": "finished", "cost": 0.0, "listed": 0, "said": ""}

    def say(text: str) -> None:
        proc.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": text}}) + "\n")
        proc.stdin.flush()
        result["turn"] += 1

    names = [p.parent.name for p in Path(args.plugin).glob("skills/*/*/SKILL.md")]
    say(turns.pop(0))
    stop_at = time.time() + args.minutes * 60
    try:
        while True:
            try:
                line = lines.get(timeout=max(0.1, stop_at - time.time()))
            except queue.Empty:
                result["end"] = "time"
                break
            if line is None:
                result["end"] = "exited"
                break
            event = json.loads(line)
            if event.get("type") == "system" and event.get("subtype") == "init":
                result["listed"] = len(event.get("skills", []))
                result["plugins"] = [p.get("path") for p in event.get("plugins", [])]
            if event.get("type") == "assistant" and not event.get("parent_tool_use_id"):
                for block in event["message"]["content"]:
                    if block["type"] == "text":
                        result["said"] = block["text"][-600:]
                        result["named"] += [n for n in names if re.search(rf"(/|skills:|`){re.escape(n)}\b", block["text"]) and n not in result["named"]]
                    if block["type"] == "tool_use":
                        result["tools"] += 1
                        body = json.dumps(block["input"])
                        found = block["input"].get("skill", "") if block["name"] == "Skill" else ""
                        read = re.search(r"skills/[a-z-]+/([a-z-]+)/SKILL\.md", body)
                        if found in names and found != "code-review":  # Claude Code has its own of that name
                            found = PLUGIN + found
                        found = found or (PLUGIN + read.group(1) if read else "")
                        if found:
                            result["loaded"].append({"skill": found, "turn": result["turn"], "after": result["tools"] - 1})
                            if found.startswith(PLUGIN) and found.removeprefix(PLUGIN) in trial["want"]:
                                result["hit"] = True
                if result["hit"]:
                    result["end"] = "loaded"
                    break
                if result["tools"] >= args.tools:
                    result["end"] = "tools"
                    break
            if event.get("type") == "result":
                result["cost"] = event.get("total_cost_usd", 0)
                if event.get("is_error"):
                    result["end"] = "error: " + str(event.get("result"))[:200]
                    break
                if not turns:
                    break
                say(turns.pop(0))
    finally:
        try:
            os.killpg(proc.pid, 9)  # only the chat started above, by its own process group
        except ProcessLookupError:
            pass
        proc.wait()
        shutil.rmtree(home, ignore_errors=True)
        # Notes the chat saved about its throwaway project; the folder name is unique to this trial.
        saved = Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(folder))
        shutil.rmtree(saved, ignore_errors=True)
    if not trial["want"]:
        result["hit"] = not any(s["skill"].startswith(PLUGIN) for s in result["loaded"])
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--plugin", default=str(ROOT))
    parser.add_argument("--also-plugin", action="append", default=[], help="another plugin folder to load beside it")
    parser.add_argument("--project-note", help="a file to put in the trial project as its CLAUDE.md")
    parser.add_argument("--model", default="claude-sonnet-5-5")
    parser.add_argument("--reps", type=int, default=1)
    parser.add_argument("--only", default="", help="comma-separated trial ids; no: for all the ordinary-work ones")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--minutes", type=float, default=6)
    parser.add_argument("--tools", type=int, default=30, help="stop a chat after this many tool calls")
    parser.add_argument("--out", help="append one JSON line per trial here")
    args = parser.parse_args()
    trials = json.loads(MOMENTS.read_text())
    if args.only:
        picked = args.only.split(",")
        trials = [t for t in trials if t["id"] in picked or ("no:" in picked and t["id"].startswith("no:"))]
    work = [(t, r) for r in range(args.reps) for t in trials]
    good: dict[str, list[bool]] = {}
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        for result in pool.map(lambda w: run(w[0], args, w[1]), work):
            if result["end"].startswith("error") or result["end"] == "exited":
                # A chat that never got to work says nothing either way, least of all a pass.
                print(f"void {result['id']:<20} {result['end']}", flush=True)
                if "limit" in result["end"]:
                    print("Usage limit reached: stopping, the rest was not tried.", flush=True)
                    pool.shutdown(cancel_futures=True)
                    break
                continue
            good.setdefault(result["id"], []).append(result["hit"])
            loaded = " ".join(f"{s['skill'].removeprefix(PLUGIN)}@{s['turn']}.{s['after']}" for s in result["loaded"])
            print(f"{'ok  ' if result['hit'] else 'MISS'} {result['id']:<20} {result['end']:<9} tools={result['tools']:<3} loaded: {loaded or '-'}"
                  + (f"  named: {' '.join(result['named'])}" if result["named"] else ""), flush=True)
            if args.out:
                with open(args.out, "a") as out:
                    out.write(json.dumps(result) + "\n")
    for label, ids in (("moments", [i for i in good if not i.startswith("no:")]), ("ordinary work", [i for i in good if i.startswith("no:")])):
        runs = [hit for i in ids for hit in good[i]]
        if runs:
            print(f"{label}: {sum(runs)} of {len(runs)} right")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
