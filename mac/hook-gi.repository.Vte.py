"""PyInstaller connaît GTK, pas VTE."""
from PyInstaller.utils.hooks.gi import GiModuleInfo

binaries, datas, hiddenimports = GiModuleInfo("Vte", "2.91").collect_typelib_data()
