"""Plugins et serveurs MCP, lus et changés par les commandes `claude`. Rien n'est écrit directement dans ~/.claude."""
import json
import os
import re
import shlex
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

import core
from lang import tr

WRITING = threading.Lock()  # deux commandes ne changent pas les réglages de Claude en même temps
SERVER = re.compile(r"^(.+?): (.*) - (\S) (.+)$")
STATES = (("Connected", "ok", "Connecté"), ("Needs authentication", "login", "À connecter"), ("Failed", "failed", "En échec"),
          ("Pending approval", "other", "En attente d'approbation"), ("Not checked", "other", "Non vérifié"))
ORDER = ("failed", "login", "other", "ok")


def servers(text):
    """Lit la sortie de `claude mcp list`. Les arguments et paramètres d'URL, parfois secrets, ne sont pas gardés."""
    out = []
    for line in text.splitlines():
        m = SERVER.match(line.strip())
        if not m:
            continue
        name, target, _, said = m.groups()
        state, word = next(((s, w) for start, s, w in STATES if said.startswith(start)), ("other", said))
        reason = re.sub(r"\?\S+", "", said.partition(" — ")[2]) if state == "failed" else ""
        web = target.startswith(("http://", "https://"))
        kind, _, rest = name.partition(":")
        if kind == "plugin" and ":" in rest:
            origin, short = rest.split(":", 1)
            source = f"plugin {origin}"
        elif name.startswith("claude.ai "):
            short, source = name[len("claude.ai "):], tr("connecteur claude.ai")
        else:
            short, source = name, tr("ajouté à la main")
        first = target.split(" ")[0]
        out.append({"id": name, "name": short, "source": source, "state": state, "word": word, "reason": reason,
                    "where": urlsplit(first).hostname or "" if web else f"local, {os.path.basename(first)}",
                    "manual": short == name})
    return sorted(out, key=lambda s: (ORDER.index(s["state"]), s["name"].lower()))


def installed(rows):
    """Une entrée par plugin. L'installation de l'utilisateur prime sur celles des projets."""
    by_id = {}
    for p in rows:
        by_id.setdefault(p["id"], []).append(p)
    out = []
    for pid, all_ in by_id.items():
        p = next((p for scope in ("managed", "user", "synced") for p in all_ if p.get("scope") == scope), all_[0])
        name, _, market = pid.partition("@")
        projects = sum(p.get("scope") in ("project", "local") for p in all_) if p.get("scope") not in ("project", "local") else 0
        scope, builtin = p.get("scope"), market == "builtin"
        fixed = (tr("imposé par ton organisation") if scope == "managed" or p.get("lock") else
                 tr("synchronisé par Claude") if scope == "synced" else tr("installé par un projet") if scope != "user" else "")
        version = p.get("version") if p.get("version") != "unknown" else ""
        n = len(p.get("mcpServers") or {})
        note = [p.get("summary"), tr("intégré") if builtin else market, version, tr("{n} serveur(s) MCP", n=n) if n else "",
                tr("aussi dans {n} projet(s)", n=projects) if projects else "", fixed]
        out.append({"id": pid, "name": p.get("displayName") or name, "enabled": bool(p.get("enabled")), "fixed": bool(fixed),
                    "builtin": builtin, "servers": n, "note": " · ".join(filter(None, note))})
    return sorted(out, key=lambda p: (p["builtin"], p["name"].lower()))


def claude(*args):
    try:
        return core.run_claude(core.HOME, *args)
    except subprocess.TimeoutExpired:  # son message répéterait les arguments, parfois secrets
        raise RuntimeError(tr("pas de réponse de claude après 60 secondes")) from None


def list_servers():
    return servers(claude("mcp", "list"))


def list_plugins():
    out = claude("plugin", "list", "--json")
    m = re.search(r"^\[", out, re.M)  # le shell de login peut écrire avant
    if not m:
        raise RuntimeError(tr("réponse inattendue de claude plugin list"))
    return installed(json.JSONDecoder().raw_decode(out[m.start():])[0])


def change(*args):
    with WRITING:
        return claude(*args)


def enable(pid, on):
    change("plugin", "enable" if on else "disable", pid, "-s", "user")


def update(ids):
    """Rend (mis à jour, échecs). Un échec n'arrête pas les autres."""
    new, failed = [], []
    try:
        change("plugin", "marketplace", "update")  # sans cela, un catalogue ancien cache les nouvelles versions
    except Exception as e:
        failed.append(tr("catalogues : {err}", err=e))
    for pid in ids:
        try:
            if '"updateOutcome":"updated"' in change("plugin", "update", pid, "-s", "user", "--json"):
                new.append(pid.partition("@")[0])
        except Exception as e:
            failed.append(f"{pid.partition('@')[0]}{tr(' : ')}{e}")
    return new, failed


def tokens(text):
    m = re.search(r"Always-on:\s+~?([\d,]+) tok", text)
    return int(m[1].replace(",", "")) if m else None


def costs(ids):
    """{id: tokens ajoutés à chaque session}, ou None quand Claude ne le dit pas."""
    def one(pid):
        try:
            return pid, tokens(claude("plugin", "details", pid))
        except Exception:
            return pid, None
    with ThreadPoolExecutor(4) as pool:
        return dict(pool.map(one, ids))


def server_args(name, target):
    """Arguments de `claude mcp add` pour une adresse web ou une commande locale."""
    name, target = name.strip(), target.strip()
    if target.startswith(("http://", "https://")):
        return ["mcp", "add", "-s", "user", "-t", "http", "--", name, target]
    try:
        return ["mcp", "add", "-s", "user", "--", name, *shlex.split(target)]
    except ValueError:
        raise ValueError(tr("un guillemet n'est pas fermé dans la commande")) from None
