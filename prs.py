"""Pull requests liées aux sessions. Lecture seule, par la connexion gh de l'utilisateur."""
import calendar
import json
import os
import re
import subprocess
import time

from lang import tr

URL = re.compile(r"https://github\.com/([\w.-]+)/([\w.-]+)/pull/(\d+)")
FAILED = {"FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED", "STARTUP_FAILURE"}
FIELDS = """... on PullRequest { number title state isDraft url headRefOid repository { nameWithOwner }
 reviewThreads(first: 100) { nodes { isResolved } }
 commits(last: 1) { nodes { commit { statusCheckRollup { state contexts(first: 100) {
 checkRunCountsByState { state count } statusContextCountsByState { state count } nodes { __typename
 ... on CheckRun { name status conclusion startedAt detailsUrl }
 ... on StatusContext { context state targetUrl } } } } } } } }"""
RUNNING, WAITING = {"IN_PROGRESS"}, {"QUEUED", "PENDING", "WAITING", "EXPECTED"}
IGNORED = {"SKIPPED", "NEUTRAL"}
LIVE_DELAY, MIN_DELAY, MAX_DELAY = 10, 60, 900  # secondes. Une demande coûte 1 point sur les 5000 par heure de GitHub.
NO_CI = {"done": 0, "total": 0, "live": False, "jobs": []}

_seen = {}  # transcript : (octets lus, {url: rang})


def links(path):
    """URL des PR d'un transcript, la dernière citée d'abord. Ne relit que ce qui a été ajouté."""
    size = os.path.getsize(path)
    done, urls = _seen.get(path, (0, {}))
    if size < done:
        done, urls = 0, {}
    if size > done:
        urls = dict(urls)
        with open(path, "rb") as f:
            f.seek(done)
            for line in f:
                if not line.endswith(b"\n"):
                    break  # ligne en cours d'écriture, lue la prochaine fois
                done += len(line)
                if b'"type":"pr-link"' not in line:
                    continue
                try:
                    url = json.loads(line).get("prUrl") or ""
                except ValueError:
                    continue
                if URL.fullmatch(url):
                    urls.pop(url, None)
                    urls[url] = True
        _seen[path] = (done, urls)
    return list(reversed(urls))


def graphql(query):
    r = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}"], capture_output=True, text=True, timeout=30)
    try:
        data = json.loads(r.stdout).get("data")
    except ValueError:
        data = None
    if not data:  # une PR inaccessible donne une erreur partielle : les autres restent lisibles
        raise RuntimeError(r.stderr.strip().split("\n")[0] or tr("réponse GitHub illisible"))
    return data


def timestamp(iso):
    return calendar.timegm(time.strptime(iso, "%Y-%m-%dT%H:%M:%SZ")) if iso else 0


def progress(contexts):
    """Avancement de la CI : jobs finis, total sans les jobs sautés, et le détail des jobs échoués ou en cours."""
    count = {}
    for c in (contexts.get("checkRunCountsByState") or []) + (contexts.get("statusContextCountsByState") or []):
        count[c["state"]] = count.get(c["state"], 0) + c["count"]
    total = sum(n for s, n in count.items() if s not in IGNORED)
    left = sum(count.get(s, 0) for s in RUNNING | WAITING)
    jobs = []
    for c in contexts.get("nodes", []):
        failed = (c.get("conclusion") or c.get("state")) in FAILED
        if failed or c.get("status") in RUNNING:
            jobs.append({"name": c.get("name") or c.get("context"), "url": c.get("detailsUrl") or c.get("targetUrl") or "",
                         "failed": failed, "start": timestamp(c.get("startedAt"))})
    return {"done": total - left, "total": total, "live": bool(count.get("IN_PROGRESS") or count.get("QUEUED")),
            "jobs": sorted(jobs, key=lambda j: (not j["failed"], j["start"]))}


def parse(node):
    commits = node["commits"]["nodes"]
    roll = commits[0]["commit"]["statusCheckRollup"] if commits else None
    failing = [c.get("name") or c.get("context") for c in (roll or {}).get("contexts", {}).get("nodes", [])
               if (c.get("conclusion") or c.get("state")) in FAILED]
    ci = "" if not roll else {"SUCCESS": "passed", "FAILURE": "failed", "ERROR": "failed"}.get(roll["state"], "pending")
    state = "draft" if node["state"] == "OPEN" and node["isDraft"] else node["state"].lower()
    return {"url": node["url"], "number": node["number"], "title": node["title"], "repo": node["repository"]["nameWithOwner"],
            "state": state, "head": node["headRefOid"], "ci": ci, "failing": failing,
            **progress((roll or {}).get("contexts", {})),
            "threads": sum(not t["isResolved"] for t in node["reviewThreads"]["nodes"])}


def fetch(urls):
    out = {}
    for i in range(0, len(urls), 20):
        part = [u for u in urls[i:i + 20] if URL.fullmatch(u)]
        data = graphql("query {" + " ".join(f'p{n}: resource(url: "{u}") {{ {FIELDS} }}' for n, u in enumerate(part)) + "}")
        out.update({u: parse(data[f"p{n}"]) for n, u in enumerate(part) if data.get(f"p{n}")})
    return out


def merged_heads(repo_url, commits):
    """{commit: numéro de PR} pour les commits qui sont exactement la tête d'une PR mergée."""
    m = re.search(r"github\.com[:/]([\w.-]+)/([\w.-]+?)(?:\.git)?/?$", repo_url.strip())
    commits = [c for c in commits if re.fullmatch(r"[0-9a-f]{40}", c)]
    out = {}
    for i in range(0, len(commits) if m else 0, 40):
        part = commits[i:i + 40]
        found = graphql(f'query {{ repository(owner: "{m[1]}", name: "{m[2]}") {{ ' + " ".join(
            f'c{n}: object(oid: "{c}") {{ ... on Commit {{ associatedPullRequests(first: 10) '
            '{ nodes { number state headRefOid } } } }' for n, c in enumerate(part)) + " } }")["repository"] or {}
        for n, c in enumerate(part):
            for pr in ((found.get(f"c{n}") or {}).get("associatedPullRequests") or {}).get("nodes", []):
                if pr["state"] == "MERGED" and pr["headRefOid"] == c:
                    out[c] = pr["number"]
    return out


def is_open(pr):
    return pr["state"] in ("open", "draft")


class Tracker:
    """Dernier état connu des PR, et quand le redemander."""

    def __init__(self, get=fetch):
        self.get, self.data, self.missing = get, {}, {}
        self.at, self.next, self.delay, self.error = 0, 0, MIN_DELAY, ""
        self.watched = []

    def due(self, urls, now=None):
        """PR à demander maintenant. Une PR fermée n'est demandée qu'une fois, une PR inaccessible toutes les 15 minutes."""
        now, self.watched = now or time.time(), urls
        new = [u for u in urls if u not in self.data and now >= self.missing.get(u, 0)]
        if self.error or not new:
            return [] if now < self.next else new + [u for u in urls if u in self.data and is_open(self.data[u])]
        return new

    def poll(self, urls, now=None):
        """Demande urls et rend les PR dont la CI vient de finir."""
        now = now or time.time()
        try:
            fresh = self.get(urls)
        except Exception as e:  # le dernier état connu reste affiché, avec son âge
            self.error, self.delay = str(e), min(self.delay * 2, MAX_DELAY) if self.error else MIN_DELAY * 2
            self.next = now + self.delay
            return []
        ended = []
        for u, pr in fresh.items():
            old = self.data.get(u)
            if old and pr["ci"] in ("passed", "failed") and (old["ci"], old["head"]) != (pr["ci"], pr["head"]):
                ended.append(pr)
        self.missing = {**self.missing, **{u: now + MAX_DELAY for u in set(urls) - set(fresh)}}
        self.data.update(fresh)
        self.error, self.delay, self.at, self.next = "", MIN_DELAY, now, now + (LIVE_DELAY if self.live() else MIN_DELAY)
        return ended

    def live(self):
        """Une CI tourne-t-elle dans une PR ouverte des sessions en cours ?"""
        return any(is_open(p) and p.get("live") for p in map(self.data.get, self.watched) if p)

    def view(self, urls, links_only=False):
        """PR connues, ouvertes d'abord. Les autres gardent leur lien."""
        data = {} if links_only else self.data
        found = [data.get(u) or {"url": u, "number": int(u.rsplit("/", 1)[1]), "title": "", "state": "", "ci": "",
                                      "repo": "/".join(URL.fullmatch(u).group(1, 2)), "failing": [], "threads": 0, **NO_CI}
                 for u in urls]
        return sorted(found, key=lambda p: {"open": 0, "draft": 0, "": 1}.get(p["state"], 2))
