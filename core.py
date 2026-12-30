#!/usr/bin/python3
"""Données de Debussy : sessions Claude, coûts, worktrees. Aucune dépendance, aucun appel réseau."""
import glob
import json
import os
import re
import shlex
import subprocess
import sys
import time
import unicodedata
from datetime import date, timedelta

import system
from lang import tr

HOME = os.path.expanduser("~")
CLAUDE = os.environ.get("CLAUDE_CONFIG_DIR") or f"{HOME}/.claude"
STATE = os.environ.get("DEBUSSY_STATE") or f"{HOME}/.local/state/debussy"
CONFIG = os.environ.get("DEBUSSY_CONFIG") or f"{HOME}/.config/debussy/config.json"


def take_over(old, new):
    """Reprend un dossier de cc-home, l'ancien nom. Le lien laissé à sa place sert une ancienne version encore ouverte."""
    if os.path.isdir(old) and not os.path.islink(old) and not os.path.exists(new):
        try:
            os.rename(old, new)
            os.symlink(new, old)
        except OSError as e:  # une autre fenêtre vient de le faire
            print(f"debussy: {old}: {e}", file=sys.stderr)


if "DEBUSSY_STATE" not in os.environ:
    take_over(f"{HOME}/.local/state/cc-home", STATE)
if "DEBUSSY_CONFIG" not in os.environ:
    take_over(f"{HOME}/.config/cc-home", os.path.dirname(CONFIG))

DEFAULTS = {
    "roots": ["~/Documents/project", "~/src", "~/orca/projects"],
    "daily_budget_usd": 0,  # 0 = pas d'alerte
    "session_budget_usd": 0,
    "context_pct": 80,
    "context_tokens": 300_000,
    "font_scale": 1.0,
    "palette": "Catppuccin Mocha",  # thème, voir theme.PALETTES
    "language": "",  # voir lang.NAMES
    "github": True,
    "templates": [],
    "story_repo": "",
    "persistent": False,
}
TAIL = 256 * 1024


def read_json(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def fold(text):
    """Minuscules sans accents, pour comparer."""
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))


def config_error():
    """Pourquoi le fichier de réglages est illisible, ou vide."""
    try:
        with open(CONFIG) as f:
            return "" if isinstance(json.load(f), dict) else tr("un objet JSON est attendu")
    except FileNotFoundError:
        return ""
    except (OSError, ValueError) as e:
        return str(e)


def load_config():
    return {**DEFAULTS, **({} if config_error() else read_json(CONFIG) or {})}


def save_config(key, value):
    """Change une clé et garde le reste du fichier, écrit à la main ou non. Rend les réglages à jour."""
    error = config_error()
    if error:
        raise ValueError(tr("{path} est illisible, il n'est pas modifié : {err}", path=CONFIG, err=error))
    write_json(CONFIG, {**load_config(), key: value})
    return load_config()


# ── Sessions ─────────────────────────────────────────────────────────────────
def live_sessions():
    """Sessions en cours, tous terminaux confondus. Ignore les fichiers d'un pid mort ou réutilisé."""
    out = []
    for path in glob.glob(f"{CLAUDE}/sessions/*.json"):
        s = read_json(path)
        if not s or not s.get("sessionId"):
            continue
        if system.alive(s):
            out.append(s)
    return sorted(out, key=lambda s: s.get("startedAt", 0))


_cache = {}


def transcript_path(sid):
    found = glob.glob(f"{CLAUDE}/projects/*/{glob.escape(sid)}.jsonl")
    return max(found, key=os.path.getmtime) if found else None


def _lines(path, start, size):
    with open(path, "rb") as f:
        f.seek(start)
        for line in f.read(size).split(b"\n"):
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if isinstance(d, dict):
                yield d


def transcript_info(path):
    """Titre, modèle, effort, contexte et dossier de lancement, lus au début et à la fin du transcript."""
    st = os.stat(path)
    key = (st.st_mtime_ns, st.st_size)
    if path in _cache and _cache[path][0] == key:
        return _cache[path][1]
    info = {"sid": os.path.basename(path)[:-6], "mtime": st.st_mtime, "title": "", "model": "",
            "effort": "", "context": 0, "cwd": "", "said": "", "asks": None}
    first = ""
    for d in _lines(path, 0, TAIL):
        if not info["cwd"] and d.get("cwd"):
            info["cwd"] = d["cwd"]
        content = (d.get("message") or {}).get("content") if d.get("type") == "user" else None
        if not first and isinstance(content, str) and not content.startswith("<"):
            first = content.strip().split("\n")[0][:80]
        if first and info["cwd"]:
            break
    custom = auto = ""
    pending = {}  # appels d'outils sans résultat
    for d in _lines(path, max(0, st.st_size - TAIL), TAIL):
        t = d.get("type")
        if t == "custom-title":
            custom = d.get("customTitle") or custom
        elif t == "ai-title":
            auto = d.get("aiTitle") or auto
        elif t == "assistant" and not d.get("isSidechain"):
            m = d.get("message") or {}
            if m.get("model") and m["model"] != "<synthetic>":
                info["model"] = m["model"]
                info["effort"] = d.get("effort") or ""
                u = m.get("usage") or {}
                info["context"] = sum(u.get(k) or 0 for k in (
                    "input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        content = (d.get("message") or {}).get("content")
        if t not in ("assistant", "user") or d.get("isSidechain") or not isinstance(content, list):
            continue
        for b in content:
            kind = b.get("type") if isinstance(b, dict) else None
            if kind == "text" and t == "assistant" and b.get("text", "").strip():
                info["said"] = b["text"].strip()
            elif kind == "tool_use":
                pending[b.get("id")] = b
            elif kind == "tool_result":
                pending.pop(b.get("tool_use_id"), None)
    info["asks"] = next(iter(pending.values())) if len(pending) == 1 else None  # à plusieurs, rien ne dit laquelle attend
    info["title"] = custom or auto or first or info["sid"][:8]
    _cache[path] = (key, info)
    return info


def session_info(sid):
    p = transcript_path(sid)
    try:
        return transcript_info(p) if p else {}
    except OSError:
        return {}


def reason(state, waiting_for, info):
    """Ce que la session attend, d'après son fichier et son transcript. Vide si rien ne le prouve."""
    ask = info.get("asks") or {}
    given = ask.get("input") if isinstance(ask.get("input"), dict) else {}
    if state != "waiting":
        return info.get("said") or ""
    if ask.get("name") == "AskUserQuestion":
        out = []
        for q in given.get("questions") or []:
            options = " / ".join(o.get("label", "") for o in q.get("options") or [])
            out.append(" ".join(filter(None, [q.get("question", ""), options and f"({options})"])))
        return "\n".join(out)
    if waiting_for == "permission prompt":
        what = given.get("command") or given.get("file_path") or given.get("url") or ""
        what = " ".join(map(str, what)) if isinstance(what, list) else str(what)
        return tr(" : ").join(filter(None, [tr("Autorisation demandée"), " ".join(filter(None, [ask.get("name"), what]))]))
    return ""


def recent_sessions(limit=60):
    files = []
    for p in glob.glob(f"{CLAUDE}/projects/*/*.jsonl"):
        try:
            files.append((os.path.getmtime(p), p))
        except OSError:
            pass
    out = []
    for _, p in sorted(files, reverse=True)[:limit]:
        try:
            out.append(transcript_info(p))
        except OSError:
            pass
    return out


def short_model(m):
    parts = (m or "").replace("claude-", "").split("[")[0].split("-")
    nums = [p for p in parts[1:] if p.isdigit() and len(p) < 4]
    return " ".join(filter(None, [parts[0].capitalize(), ".".join(nums)]))


# ── Lancement ────────────────────────────────────────────────────────────────
def prompt_fields(prompt):
    """Champs {nom} d'un premier message, sans doublon, dans l'ordre."""
    return list(dict.fromkeys(re.findall(r"\{(\w+)\}", prompt)))


def fill_prompt(prompt, values):
    """Remplace les champs en une passe : une valeur qui contient {x} reste du texte."""
    return re.sub(r"\{(\w+)\}", lambda m: values.get(m[1], m[0]), prompt)


def launch_args(v):
    """Options de claude. La forme --option=valeur et -- gardent comme texte une saisie qui commence par un tiret."""
    args = [f"--{k}={v[k]}" for k in ("model", "effort", "name", "worktree") if v.get(k)]
    return args + (["--", v["prompt"]] if v.get("prompt") else [])


def save_template(templates, name, v):
    """Ajoute ou remplace le modèle name."""
    kept = {k: v[k] for k in ("cwd", "model", "effort", "name", "worktree", "prompt") if v.get(k)}
    return sorted([t for t in templates if t["title"] != name] + [{"title": name, **kept}], key=lambda t: fold(t["title"]))


def story_number(text):
    """Numéro d'une story Shortcut écrite 123, sc-123 ou en URL. Sinon vide."""
    m = re.fullmatch(r"(?:sc-)?(\d+)|https://app\.shortcut\.com/[\w-]+/story/(\d+)(?:[/?#]\S*)?", text.strip(), re.I)
    return (m[1] or m[2]) if m else ""


def story_prompt(text):
    """Premier message. Garde l'URL si elle est donnée."""
    ref = text.strip() if "://" in text else f"sc-{story_number(text)}"
    return tr("Lis la story Shortcut {ref} et ses commentaires, puis propose un plan avant de coder.", ref=ref)


def names_story(number, *texts):
    """sc-<number> ou sc<number>, sans confondre 123 et 1234."""
    return any(re.search(rf"(?<![a-z0-9])sc-?{number}(?!\d)", t or "", re.I) for t in texts)


# ── Coûts ────────────────────────────────────────────────────────────────────
def usage_path(sid):
    return f"{STATE}/usage/{os.path.basename(sid)}.json"


def record_usage(data, resumed=False, today=None):
    """Ajoute au jour courant le coût dépensé depuis le dernier relevé de cette session."""
    sid = data.get("session_id")
    if not sid:
        return
    today = today or date.today().isoformat()
    st = read_json(usage_path(sid)) or {"days": {}}
    cost = float((data.get("cost") or {}).get("total_cost_usd") or 0)
    last = st.get("last")
    if last is None:
        # Session reprise : son coût passé n'appartient pas à aujourd'hui.
        last = cost if resumed else 0
    delta = cost - last if cost >= last else cost
    if delta:
        st["days"][today] = st["days"].get(today, 0) + delta
    st.update(last=cost, updated=time.time(), model=(data.get("model") or {}).get("id", ""),
              context_pct=(data.get("context_window") or {}).get("used_percentage"))
    if data.get("rate_limits"):
        st["rate_limits"] = data["rate_limits"]
    write_json(usage_path(sid), st)


def over_limits(info, usage, cfg):
    """Seuils dépassés par une session : {"budget", "context"}. Un seuil à 0 est coupé."""
    out = set()
    if cfg["session_budget_usd"] and (usage.get("last") or 0) >= cfg["session_budget_usd"]:
        out.add("budget")
    if "context_pct" in usage:  # la status line connaît la taille de la fenêtre
        used, limit = usage["context_pct"] or 0, cfg["context_pct"]
    else:
        used, limit = info.get("context") or 0, cfg["context_tokens"]
    if limit and used >= limit:
        out.add("context")
    return out


def usage_summary(today=None):
    today = today or date.today()
    days = {(today - timedelta(d)).isoformat(): 0.0 for d in range(6, -1, -1)}
    sessions, limits, limits_at = {}, {}, 0
    for p in glob.glob(f"{STATE}/usage/*.json"):
        st = read_json(p)
        if not st:
            continue
        sessions[os.path.basename(p)[:-5]] = st
        for d, v in st.get("days", {}).items():
            if d in days:
                days[d] += v
        if st.get("rate_limits") and st.get("updated", 0) > limits_at:
            limits, limits_at = st["rate_limits"], st["updated"]
    # Une fenêtre déjà réinitialisée n'a plus de valeur connue.
    limits = {k: v for k, v in limits.items() if isinstance(v, dict) and (v.get("resets_at") or 0) > time.time()}
    return {"days": days, "today": days[today.isoformat()], "week": sum(days.values()),
            "sessions": sessions, "limits": limits, "limits_at": limits_at}


def statusline_settings(**more):
    python = shlex.quote(sys.executable) if system.MAC else "/usr/bin/python3"
    cmd = f"{python} statusline" if system.FROZEN else f'{python} "{os.path.abspath(__file__)}" statusline'
    return json.dumps({"statusLine": {"type": "command", "command": cmd}, **more})


def claude_argv(*args):
    """claude dans un shell de login interactif : même PATH et mêmes variables que dans un terminal habituel."""
    return [os.environ.get("SHELL") or "/bin/bash", "-lic", 'exec claude "$@"', "claude", *args]


def run_claude(cwd, *args):
    r = subprocess.run(claude_argv(*args), cwd=cwd, capture_output=True, text=True, timeout=60,
                       stdin=subprocess.DEVNULL, start_new_session=True)
    if r.returncode:
        raise RuntimeError((r.stderr.strip() or r.stdout.strip() or f"code {r.returncode}").split("\n")[-1])
    return r.stdout


def start_background(cwd, args):
    """Lance une session dans le service d'arrière-plan de Claude Code. Rend son identifiant."""
    # bgIsolation none : sans ce réglage, la session part dans un nouveau worktree dès qu'elle modifie un fichier.
    settings = statusline_settings(worktree={"bgIsolation": "none"})
    try:
        out = run_claude(cwd, "--bg", "--settings", settings, *args)
    except subprocess.TimeoutExpired:  # peut-être lancée : une seconde session enverrait deux fois le message
        raise LookupError(tr("Claude Code ne répond pas. Regarde dans la liste si la session est lancée."))
    m = re.search(r"backgrounded · (\w+)", out)
    if not m:
        raise LookupError(tr("La session est lancée, mais son identifiant est illisible. Ouvre-la depuis la liste."))
    return m[1]


def statusline_main():
    """Enregistre l'usage, puis affiche la status line habituelle de l'utilisateur."""
    raw = sys.stdin.read()
    try:
        record_usage(json.loads(raw), bool(os.environ.get("DEBUSSY_RESUMED") or os.environ.get("CC_HOME_RESUMED")))
    except Exception as e:  # la status line doit s'afficher même si le relevé échoue
        print(f"debussy: {e}", file=sys.stderr)
    cmd = ((read_json(f"{CLAUDE}/settings.json") or {}).get("statusLine") or {}).get("command")
    if cmd and "core.py" not in cmd:
        subprocess.run(["bash", "-c", cmd], input=raw, text=True)


# ── Worktrees ────────────────────────────────────────────────────────────────
def git(path, *args):
    r = subprocess.run(["git", "-C", path, *args], capture_output=True, text=True, errors="replace",
                       timeout=60, env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "LC_ALL": "C"})
    if r.returncode:
        raise RuntimeError(r.stderr.strip() or tr("git {command} : code {code}", command=args[0], code=r.returncode))
    return r.stdout


def find_repos(roots):
    """Dépôts principaux sous les racines, sur deux niveaux. Un worktree a un fichier .git, pas un dossier."""
    out = set()
    for root in roots:
        root = os.path.expanduser(root)
        for pat in ("*/.git", "*/*/.git"):
            out.update(os.path.dirname(g) for g in glob.glob(f"{root}/{pat}") if os.path.isdir(g))
    return sorted(out, key=lambda p: os.path.basename(p).lower())


def in_repo(path):
    while not os.path.exists(os.path.join(path, ".git")):
        if path == os.path.dirname(path):
            return False
        path = os.path.dirname(path)
    return True


def main_repo(path):
    """Dépôt principal du worktree path, ou path."""
    return next((w["path"] for w in list_worktrees(path) if w["main"]), path)


def list_worktrees(repo):
    out = []
    for block in git(repo, "worktree", "list", "--porcelain").strip().split("\n\n"):
        w = {"repo": repo, "branch": "", "head": "", "locked": False, "detached": False, "main": not out}
        for line in block.split("\n"):
            k, _, v = line.partition(" ")
            if k == "worktree":
                w["path"] = v
            elif k == "HEAD":
                w["head"] = v
            elif k == "branch":
                w["branch"] = v.replace("refs/heads/", "", 1)
            elif k in ("locked", "detached"):
                w[k] = True
        if "path" in w:
            w["missing"] = not os.path.isdir(w["path"])
            out.append(w)
    return out


def inside(path, parent):
    return path == parent or path.startswith(parent.rstrip("/") + "/")


def worktree_state(w, busy=None, merged=()):
    """Raisons qui bloquent la suppression. Liste vide = supprimable. merged : têtes de PR mergées."""
    if w["main"]:
        return {"age": 0, "blocks": [tr("dépôt principal")]}
    if w["missing"]:
        return {"age": 0, "blocks": [tr("dossier absent")]}
    p, blocks = w["path"], []
    if w["locked"]:
        blocks.append(tr("verrouillé"))
    n = len(git(p, "status", "--porcelain", "--untracked-files=normal").splitlines())
    if n:
        blocks.append(tr("{n} fichier(s) non commité(s)", n=n))
    n = sum(inside(x["path"], p) and x["path"] != p and not x["missing"] for x in list_worktrees(p))
    if n:
        blocks.append(tr("contient {n} autre(s) worktree(s)", n=n))
    n = int(git(p, "rev-list", "--count", "HEAD", "--not", "--remotes"))
    is_merged = git(p, "rev-parse", "HEAD").strip() in merged
    if n and not is_merged:
        blocks.append(tr("{n} commit(s) non poussé(s)", n=n))
    real = os.path.realpath(p)
    if any(inside(b, real) for b in (system.cwds() if busy is None else busy)):
        blocks.append(tr("utilisé par un processus"))
    return {"age": int(git(p, "log", "-1", "--format=%ct").strip() or 0), "blocks": blocks, "merged": is_merged}


def ignored_files(path):
    return [x[3:] for x in git(path, "status", "--porcelain", "--ignored").splitlines() if x.startswith("!! ")]


def folder_size(path, stop=lambda: False):
    """Octets occupés sur le disque, ou None si stop() l'interrompt."""
    total = 0
    for root, _, files in os.walk(path):
        if stop():
            return None
        for f in files:
            try:
                total += os.lstat(os.path.join(root, f)).st_blocks * 512
            except OSError:
                pass
    return total


def remove_worktree(w, merged=()):
    """Revérifie l'état juste avant de supprimer. Sans --force : git garde son propre refus. La branche reste."""
    blocks = worktree_state(w, merged=merged)["blocks"]
    if blocks:
        raise RuntimeError(tr("Suppression bloquée : ") + ", ".join(blocks))
    git(w["repo"], "worktree", "remove", w["path"])


if __name__ == "__main__" and sys.argv[1:] == ["statusline"]:
    statusline_main()
