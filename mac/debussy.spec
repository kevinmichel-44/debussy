# Construit Debussy.app, avec Python, GTK et VTE dedans. Lancé par .github/workflows/release.yml.
import os

root = os.path.dirname(SPECPATH)
version = os.environ.get("VERSION", "0.0.0")
a = Analysis(
    [f"{root}/main.py"], pathex=[root], hookspath=[SPECPATH], datas=[
        (f"{root}/icons/logo.png", "icons"), (f"{root}/icons/LICENSE-lucide.txt", "icons"),
        (f"{root}/LICENSE", ".")],
    hooksconfig={"gi": {"icons": ["Adwaita", "hicolor"], "themes": ["Default", "Mac"], "languages": ["fr"],
                        "module-versions": {"Gtk": "3.0", "Gdk": "3.0", "Vte": "2.91"}}},
    excludes=["tkinter"])
exe = EXE(PYZ(a.pure), a.scripts, exclude_binaries=True, name="debussy", console=False)
app = BUNDLE(
    COLLECT(exe, a.binaries, a.datas, name="debussy"), name="Debussy.app", icon="debussy.icns", version=version,
    bundle_identifier="io.github.debussy",
    info_plist={"LSMinimumSystemVersion": "15.0", "NSHighResolutionCapable": True, "CFBundleDevelopmentRegion": "fr",
                "LSApplicationCategoryType": "public.app-category.developer-tools"})
