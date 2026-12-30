"""Ce qui change d'un système à l'autre : processus et services du bureau. Linux lit /proc, macOS passe par libproc."""
import ctypes
import glob
import os
import re
import struct
import subprocess
import sys

MAC = sys.platform == "darwin"
FROZEN = getattr(sys, "frozen", False)  # dans cc-home.app
if MAC:
    LIB = ctypes.CDLL("/usr/lib/libproc.dylib")


def _stat(pid):
    """Champs de /proc/<pid>/stat après le nom : [1] parent, [19] démarrage."""
    try:
        with open(f"/proc/{pid}/stat") as f:
            return f.read().rsplit(")", 1)[1].split()
    except (OSError, IndexError):
        return None


def _info(pid, flavor, size):
    """Structure de proc_pidinfo, ou None si le processus n'existe plus ou appartient à un autre utilisateur."""
    buf = ctypes.create_string_buffer(size)
    if not isinstance(pid, int) or LIB.proc_pidinfo(pid, flavor, ctypes.c_uint64(0), buf, size) != size:
        return None
    return buf.raw


def _bsd(pid):
    return _info(pid, 3, 136)  # PROC_PIDTBSDINFO, struct proc_bsdinfo


def parent_pid(pid):
    if MAC:
        raw = _bsd(pid)
        return struct.unpack_from("I", raw, 16)[0] if raw else 0
    stat = _stat(pid)
    return int(stat[1]) if stat else 0


def alive(session):
    """Le processus de la session tourne encore, et son numéro n'a pas été repris par un autre."""
    if MAC:  # repris : le processus a démarré après la session
        raw, at = _bsd(session.get("pid")), session.get("startedAt")
        return bool(raw) and (not at or struct.unpack_from("Q", raw, 120)[0] <= at / 1000 + 5)
    stat = _stat(session.get("pid"))
    return bool(stat) and (not session.get("procStart") or str(session["procStart"]) == stat[19])


def cwd(pid):
    """Dossier courant d'un processus, ou une chaîne vide."""
    if MAC:
        raw = _info(pid, 9, 2352)  # PROC_PIDVNODEPATHINFO : le chemin suit les 152 octets de vnode_info
        return os.fsdecode(raw[152:152 + 1024].split(b"\0", 1)[0]) if raw else ""
    try:
        return os.readlink(f"/proc/{pid}/cwd")
    except OSError:
        return ""


def cwds():
    """Dossiers courants de tous les processus de l'utilisateur."""
    if MAC:
        n = LIB.proc_listallpids(None, 0) + 64
        pids = (ctypes.c_int * n)()
        found = pids[:max(0, LIB.proc_listallpids(pids, ctypes.sizeof(pids)))]
    else:
        found = [p.rsplit("/", 1)[1] for p in glob.glob("/proc/[0-9]*")]
    return {c for c in map(cwd, found) if c}


def notify(title, body):
    """Notification macOS. Le texte passe en argument, jamais dans le script."""
    subprocess.Popen(["osascript", "-e", "on run a", "-e", "display notification (item 2 of a) with title (item 1 of a)", "-e",
                      "end run", title, body], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _locale():
    name = subprocess.run(["defaults", "read", "-g", "AppleLocale"], capture_output=True, text=True).stdout.strip()
    m = re.match(r"[a-z]{2}_[A-Z]{2}(?=@|$)", name)
    return f"{m[0]}.UTF-8" if m and os.path.isdir(f"/usr/share/locale/{m[0]}.UTF-8") else "en_US.UTF-8"


def prepare():
    """Une application lancée depuis le Finder ne reçoit ni le PATH ni la langue d'un terminal."""
    if not MAC:
        return
    path = os.environ.get("PATH", "/usr/bin:/bin:/usr/sbin:/sbin").split(":")
    more = [os.path.expanduser("~/.local/bin"), "/opt/homebrew/bin", "/usr/local/bin"]
    os.environ["PATH"] = ":".join([p for p in more if p not in path] + path)
    if not any(os.environ.get(k) for k in ("LANG", "LC_ALL", "LC_CTYPE")):
        os.environ["LANG"] = _locale()


def clean():
    """Retire les chemins internes de cc-home.app : un programme lancé dans un terminal ne doit pas les suivre."""
    if FROZEN:
        for k, v in list(os.environ.items()):
            if sys._MEIPASS in v or k.startswith("_PYI") or k == "GDK_PIXBUF_MODULE_FILE":
                del os.environ[k]
