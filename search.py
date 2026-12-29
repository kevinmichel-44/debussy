"""Recherche dans le texte des conversations. Rien n'est indexé ni écrit sur le disque."""
import glob
import json
import os
import re
import subprocess
import unicodedata

import core

VARIANTS = {}  # lettre sans accent : ses formes accentuées, minuscules et majuscules
for _c in map(chr, range(0xC0, 0x180)):
    _base = core.fold(_c)
    if len(_base) == 1 and _base.isascii():
        VARIANTS.setdefault(_base, []).append(_c)


def pattern(word):
    """Expression grep, en octets, pour word tel qu'il est écrit dans du JSON, sans tenir compte des accents ni de la casse."""
    out = []
    for c in core.fold(word):
        if c.isascii() and c.isalpha():
            out.append(f"({'|'.join([f'[{c}{c.upper()}]', *VARIANTS.get(c, [])])})")
        else:
            out.append(re.sub(r"([][\\.^$*+?(){}|])", r"\\\1", json.dumps(c, ensure_ascii=False)[1:-1]))
    return "".join(out)


def said(line):
    """Texte écrit par l'utilisateur ou par Claude sur cette ligne de transcript. Ni outils, ni messages internes."""
    try:
        d = json.loads(line)
    except ValueError:
        return ""
    if not isinstance(d, dict) or d.get("type") not in ("user", "assistant") or d.get("isMeta") or d.get("isSidechain"):
        return ""
    content = (d.get("message") or {}).get("content")
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content or [] if isinstance(b, dict) and b.get("type") == "text")


def extract(text, words, width=70):
    """Passage autour du mot le plus long, si tous les mots (déjà repliés) sont dans le texte. Sinon vide."""
    flat = unicodedata.normalize("NFC", " ".join(text.split()))
    folded, longest = core.fold(flat), max(words, key=len)
    if not all(w in folded for w in words):
        return ""
    at = min(folded.find(longest), len(flat))
    left, right = max(0, at - width), at + len(longest) + width
    return ("…" if left else "") + flat[left:right] + ("…" if right < len(flat) else "")


class Search:
    """Messages qui contiennent tous les mots. cancel() l'arrête depuis un autre thread."""

    def __init__(self, text, limit=50):
        self.words, self.limit, self.stopped, self.proc = core.fold(text).split(), limit, False, None
        self.pattern = pattern(max(self.words, key=len)) if self.words else ""  # le mot le plus sélectif

    def cancel(self):
        self.stopped = True
        if self.proc:
            self.proc.kill()

    def grep(self, cmd, stdin=b""):
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                     env={**os.environ, "LC_ALL": "C"})
        if self.stopped:
            self.proc.kill()
        return self.proc.communicate(stdin)[0]

    def run(self):
        """[(infos de la session, extrait)], la plus récente d'abord."""
        files = glob.glob(f"{core.CLAUDE}/projects/*/*.jsonl")
        if not self.words or not files:
            return []
        names = self.grep(["xargs", "-0", "-P4", "-n8", "grep", "-lE", "-e", self.pattern], "\0".join(files).encode())
        out = []
        for path in sorted(filter(os.path.exists, names.decode().splitlines()), key=os.path.getmtime, reverse=True):
            if self.stopped or len(out) >= self.limit:
                break
            for line in reversed(self.grep(["grep", "-hE", "-e", self.pattern, path]).split(b"\n")):
                found = extract(said(line), self.words)
                if found:
                    out.append((core.transcript_info(path), found))
                    break
        return [] if self.stopped else out
