"""What the other AI may see and touch: a throwaway copy of the project, and the box agy runs in.

Both are here, apart from the conversation itself, so the whole fence can be read in one sitting.
The copy rules and the box started from metavert-io/multi-review (MIT, see LICENSE-multi-review
beside this file).

The box is the fence. agy's own permission rules are a second layer and are not trusted alone: in
testing, they let it read a planted secret in /tmp.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

# Where things are inside the box. Fixed, so a conversation continued later finds its files at the
# same paths, and nothing of the owner's real paths (their user name included) shows inside.
BOX_HOME = "/home/box"
BOX_PROJECT = "/work/project"
BOX_AGY = "/opt/agy"
BOX_GATE = "/opt/gate.py"
GATE = Path(__file__).resolve().parent / "gate.py"
PYTHON = "/usr/bin/python3"
BOX_GEMINI = f"{BOX_HOME}/.gemini"
FILE_LIST = ".second-opinion-files.txt"

# agy runs the hooks.json in a project's .agents, .agent, _agents or _agent folder by itself, with no
# prompt and outside its permission rules (seen on 1.5.30). The rest are other agents' folders, which
# have no business in front of another AI.
AGENT_DIRS = {".agents", ".agent", "_agents", "_agent", ".gemini", ".antigravity",
              ".antigravitycli", ".claude", ".codex", ".cursor", ".windsurf"}
SECRET_DIRS = {".ssh", ".aws", ".gnupg", ".kube", ".docker", ".git",
               "secrets", ".secrets", "credentials", "private_keys", "private-keys"}
# Projects also keep plain documents in these (decision records, say), worth reading. The markdown
# is carried across under another name, where it is only a file to agy and not its own setup.
DOC_DIRS = {".agents", ".agent", "_agents", "_agent"}
DOCS_AS = "from-agent-folder"

MAX_FILE_BYTES = 5 * 1024 * 1024
MAX_COPY_BYTES = 250 * 1024 * 1024

# The only parts of the owner's agy setup that go into the box: its own sign-in, for agy to use.
# Nothing here ever opens or copies them.
SIGN_IN_FILES = ("antigravity-oauth-token-unified", "antigravity-oauth-token-unified-session")


class FenceError(Exception):
    """The fence can't be built. No fence, no run."""


# ---------- what looks like a secret ----------

_SECRET_NAMES = {".netrc", "_netrc", ".pgpass", ".npmrc", ".pypirc", ".git-credentials", ".htpasswd",
                 ".dockercfg", "credentials", "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519",
                 "secrets", ".secrets"}
_SECRET_SUFFIXES = (".pem", ".key", ".p12", ".pfx", ".jks", ".keystore", ".kdbx", ".ppk",
                    ".tfstate", ".tfvars", ".env")
_SECRET_WORD = re.compile(
    r"(^|[._-])(secret|secrets|credential|credentials|token|tokens|apikey|api[_-]key|password|"
    r"passwords|oauth|service[_-]account)([._-]|$)")
_DATA_SUFFIXES = {"", ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf", ".txt", ".xml",
                  ".properties", ".db"}

_SECRET_CONTENT = re.compile(
    rb"-----BEGIN [A-Z0-9 ]*PRIVATE KEY"
    rb"|\b(AKIA|ASIA)[0-9A-Z]{16}\b"
    rb"|\bgh[pousr]_[A-Za-z0-9]{36,}"
    rb"|\bgithub_pat_[A-Za-z0-9_]{22,}"
    rb"|\bAIza[0-9A-Za-z_-]{35}"
    rb"|\bya29\.[0-9A-Za-z_-]{30,}"
    rb"|\bGOCSPX-[0-9A-Za-z_-]{20,}"
    rb"|\bxox[abprs]-[0-9A-Za-z-]{10,}"
    rb"|\bsk-ant-[A-Za-z0-9_-]{20,}"
    rb"|\bsk-(proj-|svcacct-)?[A-Za-z0-9_-]{32,}"
    rb"|\b(sk|rk)_live_[0-9A-Za-z]{20,}"
    rb"|\bglpat-[0-9A-Za-z_-]{20,}"
    rb"|\bhf_[A-Za-z0-9]{30,}"
    rb"|\bnpm_[A-Za-z0-9]{36}"
    rb"|\beyJ[A-Za-z0-9_-]{15,}\.eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}"
)
_URL_PASSWORD = re.compile(rb"[a-z][a-z0-9+.-]{1,20}://[^/\s:@\"'`]{1,80}:([^/\s@\"'`]{3,200})@")
_ASSIGNED = re.compile(
    rb"(?i)(api[_-]?key|secret|token|passw(or)?d|client[_-]secret|access[_-]key)[\w.-]{0,30}[\"']?"
    rb"\s*[:=]\s*[\"']?([A-Za-z0-9+/_=-]{20,})")
_PLACEHOLDER = re.compile(rb"(?i)^(\$|\{|<|%|\*|x{3,}|password$|passwd$|pass$|secret$|changeme|example)")
# Passwords are shorter than keys, so they need their own net: quoted anywhere, or bare on a line of
# its own as in YAML and ini files.
_PASSWORD = re.compile(
    rb"(?<![a-z])(?:pass(?:word|wd)?|pwd)\w{0,12}[\"']?\s*[:=]\s*[\"']([^\"'\s]{8,})[\"']"
    rb"|^\s*[\w.-]*?(?<![a-z])(?:pass(?:word|wd)?|pwd)\s*[:=]\s*([^\s\"'()\[\]{}.,;]{8,})\s*$",
    re.IGNORECASE | re.MULTILINE)


def secret_name(rel: str) -> bool:
    path = Path(rel.lower())
    name = path.name
    if any(part in SECRET_DIRS for part in path.parts[:-1]):
        return True
    if name.endswith((".example", ".sample", ".template", ".dist")):
        return False  # its contents are still checked
    if name in _SECRET_NAMES or name.endswith(_SECRET_SUFFIXES):
        return True
    if name == ".env" or name.startswith(".env."):
        return True
    return path.suffix in _DATA_SUFFIXES and bool(_SECRET_WORD.search(path.stem.lstrip(".")))


def _mixed(value: bytes) -> bool:
    """A real key or password mixes letters and digits; a long name in code usually doesn't."""
    return bool(re.search(rb"[0-9]", value) and re.search(rb"[A-Za-z]", value)
                and not _PLACEHOLDER.match(value))


def secret_content(data: bytes) -> bool:
    if _SECRET_CONTENT.search(data):
        return True
    if any(_mixed(m.group(1) or m.group(2)) for m in _PASSWORD.finditer(data)):
        return True
    if any(not _PLACEHOLDER.match(m.group(1)) for m in _URL_PASSWORD.finditer(data)):
        return True
    return any(_mixed(m.group(3)) for m in _ASSIGNED.finditer(data))


def _gitleaks_hits(root: Path) -> set[str]:
    """A second pair of eyes where gitleaks is installed. Its absence or failure changes nothing:
    the checks above have already run."""
    gitleaks = shutil.which("gitleaks")
    if not gitleaks:
        return set()
    with tempfile.TemporaryDirectory(prefix="second-opinion-leaks-") as tmp:
        report, rules = Path(tmp) / "report.json", Path(tmp) / "rules.toml"
        rules.write_text("[extend]\nuseDefault = true\n")
        try:
            # our rules and an empty ignore list: the project's own files can't quiet the check
            subprocess.run([gitleaks, "dir", str(root), "--no-banner", "--exit-code", "0",
                            "--config", str(rules), "--gitleaks-ignore-path", tmp,
                            "--ignore-gitleaks-allow", "--report-format", "json",
                            "--report-path", str(report)], capture_output=True, timeout=180, cwd=tmp)
            found = json.loads(report.read_text() or "[]")
        except (OSError, ValueError, subprocess.SubprocessError):
            return set()
    hits = set()
    for item in found or []:
        try:
            hits.add(str(Path(item["File"]).resolve().relative_to(root)))
        except (KeyError, ValueError, OSError):
            continue
    return hits


# ---------- the throwaway copy ----------

def _git(where: str, *args: str) -> subprocess.CompletedProcess:
    # Reading a checkout must never run the repository's own code (hooks, fsmonitor) or take its
    # index lock, and an inherited GIT_DIR must not point it somewhere else.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_OPTIONAL_LOCKS"] = "0"
    return subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false",
                           "-C", where, *args], capture_output=True, env=env)


def project_root(where: str) -> tuple[Path, bool]:
    """(the project's folder, whether its files can be copied: a git checkout this folder really
    belongs to).

    git's answer isn't taken on trust. A home folder kept under git, or a repository above a folder
    that is no part of it, would send files from all over; and a checkout's own config can point git
    at another repository altogether."""
    here = Path(os.path.realpath(where))
    if not shutil.which("git"):
        return here, False
    found = _git(str(here), "rev-parse", "--show-toplevel")
    if found.returncode or not found.stdout.strip():
        return here, False
    root = Path(os.path.realpath(os.fsdecode(found.stdout.rstrip(b"\n"))))
    home = os.path.realpath(Path.home())
    if not _within(str(here), str(root)):
        raise FenceError(f"git says this folder's project is {root}, which it isn't inside")
    if _within(home, str(root)):
        return here, False
    if here != root and not _git(str(here), "ls-files", "-z", "--", ".").stdout:
        return here, False
    return root, True


def project_identity(root: Path, is_git: bool) -> str:
    """The same for every worktree of one repository."""
    if is_git:
        common = _git(str(root), "rev-parse", "--path-format=absolute", "--git-common-dir")
        if common.returncode == 0 and common.stdout.strip():
            return str(Path(os.fsdecode(common.stdout.strip())).resolve())
    return str(root.resolve())


def _beneath_link(root: Path, rel: str) -> bool:
    at = root
    for part in Path(rel).parts[:-1]:
        at = at / part
        if at.is_symlink():
            return True
    return False


def _within(path: str, root: str) -> bool:
    return path == root or path.startswith(root + os.sep)


def make_copy(root: Path, is_git: bool, dest: Path) -> dict[str, list[str]]:
    """Fill `dest` with the project as it is now: what git tracks plus new files, without ignored
    files, secrets, agent folders or links that leave. Returns what was left out, by reason.

    A folder git doesn't know gets an empty copy: with no ignore rules there is no telling what is
    safe to send."""
    left: dict[str, list[str]] = {"looked like a secret": [], "link pointing outside": [],
                                  "agent folder": [], "too big": [], "not a plain file": []}
    dest = Path(os.path.realpath(dest))
    if not is_git:
        (dest / FILE_LIST).write_text("No project files: this folder isn't part of a git project.\n")
        return left
    listed = _git(str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    if listed.returncode:
        raise FenceError("couldn't list the project's files: " + listed.stderr.decode(errors="replace").strip())
    links: list[tuple[str, str]] = []
    copied: dict[str, int] = {}
    total = 0
    for rel in sorted({os.fsdecode(p) for p in listed.stdout.split(b"\0") if p}):
        rel = rel.rstrip("/")
        parts = Path(rel).parts
        if not parts or Path(rel).is_absolute() or ".." in parts:
            continue
        source = root / rel
        as_rel = rel
        if any(part.lower() in AGENT_DIRS for part in parts):
            as_rel = str(Path(DOCS_AS, *(p.lstrip("._") if p.lower() in DOC_DIRS else p for p in parts)))
            plain = rel.lower().endswith(".md") and not source.is_symlink() and all(
                p.lower() in DOC_DIRS for p in parts if p.lower() in AGENT_DIRS)
            if not plain:
                left["agent folder"].append(rel)
                continue
        if _beneath_link(root, rel) or not os.path.lexists(source):
            continue  # deleted, or git's view of a folder that is now a link
        if secret_name(rel):
            left["looked like a secret"].append(rel)
            continue
        if as_rel == FILE_LIST:
            continue  # that name is ours
        if source.is_symlink():
            links.append((rel, os.readlink(source)))
            continue
        if not source.is_file():
            left["not a plain file"].append(rel)  # a submodule, a nested repository, a pipe
            continue
        size = source.stat().st_size
        if size > MAX_FILE_BYTES or total + size > MAX_COPY_BYTES:
            left["too big"].append(rel)
            continue
        with open(source, "rb", opener=lambda p, f: os.open(p, f | os.O_NOFOLLOW)) as handle:
            data = handle.read(MAX_FILE_BYTES + 1)
        if secret_content(data):
            left["looked like a secret"].append(rel)
            continue
        target = dest / as_rel
        if os.path.lexists(target):
            continue  # the project has its own file by that name
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "xb") as handle:
            handle.write(data)
        total += len(data)
        copied[as_rel] = data.count(b"\n")

    for rel in sorted(_gitleaks_hits(dest)):
        if rel in copied:
            (dest / rel).unlink()
            del copied[rel]
            left["looked like a secret"].append(rel)

    # Links go in last, so nothing is ever written through one; then any that leads out, or nowhere,
    # comes out again (removing one can strand another).
    made: list[str] = []
    for rel, to in links:
        inward = not os.path.isabs(to) and not os.path.normpath(
            os.path.join(os.path.dirname(rel), to)).startswith("..")
        link = dest / rel
        if inward:
            link.parent.mkdir(parents=True, exist_ok=True)
        if not inward or not _within(os.path.realpath(link.parent), str(dest)) or os.path.lexists(link):
            left["link pointing outside"].append(rel)
            continue
        os.symlink(to, link)
        made.append(rel)
    while True:
        bad = [rel for rel in made
               if not (_within(os.path.realpath(dest / rel), str(dest)) and os.path.exists(dest / rel))]
        if not bad:
            break
        for rel in bad:
            (dest / rel).unlink()
            made.remove(rel)
            left["link pointing outside"].append(rel)

    lines = [f"{rel} ({count} lines)" for rel, count in sorted(copied.items())]
    lines += [f"{rel} -> {os.readlink(dest / rel)}" for rel in sorted(made)]
    (dest / FILE_LIST).write_text("\n".join(lines) + "\n")
    return left


# ---------- the box ----------

def find_tools() -> tuple[str, str]:
    """(agy, bwrap), or a FenceError saying which is missing."""
    bwrap = shutil.which("bwrap")
    agy = shutil.which("agy")
    fallback = Path.home() / ".local" / "bin" / "agy"
    if not agy and os.access(fallback, os.X_OK):
        agy = str(fallback)
    missing = [name for name, found in (("agy (Google's Antigravity CLI)", agy),
                                        ("bwrap (bubblewrap)", bwrap)) if not found]
    if missing:
        raise FenceError(f"{' and '.join(missing)} isn't installed on this machine")
    return os.path.realpath(agy), bwrap


def sign_in_folder() -> Path:
    return Path.home() / ".gemini" / "antigravity-cli"


def _system_binds() -> list[str]:
    args = ["--ro-bind", "/usr", "/usr", "--tmpfs", "/usr/local"]
    for top in ("/bin", "/sbin", "/lib", "/lib64"):
        if os.path.islink(top):
            args += ["--symlink", os.readlink(top), top]
        elif os.path.isdir(top):
            args += ["--ro-bind", top, top]
    # Only what name lookups, certificates and clocks need: the rest of /etc is nobody's business.
    for path in ("/etc/resolv.conf", "/etc/hosts", "/etc/nsswitch.conf", "/etc/ssl", "/etc/pki",
                 "/etc/ca-certificates", "/etc/localtime", "/run/systemd/resolve"):
        args += ["--ro-bind-try", path, path]
    return args


def box(bwrap: str, agy: str, data: Path, project: Path | None, *command: str,
        config: Path | None = None) -> list[str]:
    """The command line that runs `command` boxed. `data` is the conversation's own agy folder and
    is all of ~/.gemini that exists inside, so agy sees no other conversation. The environment is
    emptied: it can hold keys, and a process can read its own. `config` holds the gate's hooks.json
    and the agent's definition, laid over the folder read-only so nothing inside can change them."""
    args = [bwrap, "--die-with-parent", "--new-session", "--unshare-pid", "--unshare-ipc",
            "--unshare-uts", "--unshare-cgroup-try", "--clearenv",
            "--setenv", "HOME", BOX_HOME, "--setenv", "PATH", "/usr/bin",
            "--setenv", "LANG", "C.UTF-8", "--setenv", "AGY_CLI_DISABLE_AUTO_UPDATE", "1",
            "--setenv", "SECOND_OPINION_INSIDE", "1",
            *_system_binds(),
            "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--tmpfs", BOX_HOME,
            "--bind", str(data), BOX_GEMINI]
    (data / "antigravity-cli").mkdir(parents=True, exist_ok=True)
    for name in SIGN_IN_FILES:
        source = sign_in_folder() / name
        if source.exists():
            # writable so that agy can renew its own sign-in, as it does outside the box
            args += ["--bind", str(source), f"{BOX_GEMINI}/antigravity-cli/{name}"]
    args += ["--ro-bind", agy, BOX_AGY, "--ro-bind", str(GATE), BOX_GATE]
    if config is not None:
        args += ["--ro-bind", str(config / "hooks.json"), f"{BOX_GEMINI}/config/hooks.json",
                 "--ro-bind", str(config / "agents"), f"{BOX_GEMINI}/config/agents"]
    if project is not None:
        args += ["--ro-bind", str(project), BOX_PROJECT, "--chdir", BOX_PROJECT]
    else:
        args += ["--chdir", "/tmp"]
    return [*args, *command]


def check_box(bwrap: str, agy: str) -> None:
    """The box can be made, and the gate in it answers. agy goes ahead when a hook fails to run, so
    a gate that can't run means no run."""
    with tempfile.TemporaryDirectory(prefix="second-opinion-check-") as tmp:
        tried = subprocess.run(box(bwrap, agy, Path(tmp), None, PYTHON, "-I", BOX_GATE),
                               input=json.dumps({"toolCall": {"name": "run_command", "args": {}}}),
                               capture_output=True, text=True, timeout=60)
    if tried.returncode or '"deny"' not in tried.stdout:
        raise FenceError("bwrap is installed but can't make a box with a working gate here: "
                         + (tried.stderr.strip() or tried.stdout.strip() or f"exit {tried.returncode}"))
