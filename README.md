# cc-home

Terminal léger pour piloter ses sessions Claude Code : sessions, budget, worktrees, dans une seule fenêtre.
Python système + GTK 3 + VTE (le moteur de gnome-terminal). Pas d'Electron, pas de daemon, pas d'appel réseau.

## Installer

```bash
./install.sh              # crée ~/.local/bin/cc-home et l'entrée de menu
./install.sh --uninstall
```

## Raccourcis

| Touches | Action |
|---|---|
| Ctrl+Maj+N | Nouvelle session (dossier, modèle, effort, nom, worktree) |
| Ctrl+Maj+T | Nouveau shell |
| Ctrl+Maj+D / E | Diviser à droite / en bas |
| Ctrl+Maj+J | Session suivante à lire, en attente ou prête |
| Ctrl+Maj+H / G | Accueil / Worktrees |
| Ctrl+Maj+W | Fermer le panneau |
| Ctrl+Maj+C / V / F | Copier / Coller / Chercher |
| Ctrl+PgPréc / PgSuiv | Changer d'onglet |
| Ctrl++ / Ctrl+- / F11 | Zoom / plein écran |
| Ctrl+clic | Ouvrir un lien |

## Limites

- Une session ouverte dans un autre terminal est visible, mais pas ouvrable ici. Il faut la quitter, puis la reprendre.
- Le coût est une estimation de Claude Code. Il n'est relevé que pour les sessions lancées depuis cc-home.
- Un budget déclenche une notification. Il ne bloque pas la session.
- Fermer la fenêtre arrête ses sessions. L'accueil propose de les rouvrir.
- `~/.claude/sessions` et les transcripts sont des formats internes : une version de Claude Code peut les changer.

## Fichiers

- `core.py` : données. `app.py` : interface. `test_core.py` : tests (`/usr/bin/python3 test_core.py`).
- `~/.config/cc-home/config.json` : budgets, zoom, `roots` (dossiers où chercher les dépôts).
- `~/.local/state/cc-home/` : coûts relevés, dernières sessions ouvertes.
- `openspec/` : spécifications.
