"""gi.repository.Vte n'existe qu'à l'exécution : sans cela, PyInstaller l'ignore."""


def pre_safe_import_module(api):
    api.add_runtime_module(api.module_name)
