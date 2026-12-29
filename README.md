# cc-home

Terminal léger pour piloter ses sessions Claude Code : sessions, budget, worktrees, dans une seule fenêtre.
Python système + GTK 3 + VTE (le moteur de gnome-terminal). Pas d'Electron, pas de daemon, pas d'appel réseau.

## Installer

```bash
./install.sh              # crée ~/.local/bin/cc-home et l'entrée de menu
./install.sh --uninstall
```

## Utiliser

- **Ctrl+Maj+P** trouve tout : commandes, sessions en cours ou passées, worktrees.
- **F1** affiche tous les raccourcis. **Ctrl+Maj+J** ouvre la prochaine session à traiter.
- Les sessions sont triées par urgence. Chaque statut a une forme, une couleur et un mot.

## Limites

- Une session ouverte dans un autre terminal est visible, mais pas ouvrable ici. Il faut la quitter, puis la reprendre.
- Le coût est une estimation de Claude Code. Il n'est relevé que pour les sessions lancées depuis cc-home.
- Un budget déclenche une notification. Il ne bloque pas la session.
- Fermer la fenêtre arrête ses sessions. L'accueil propose de les rouvrir.
- `~/.claude/sessions` et les transcripts sont des formats internes : une version de Claude Code peut les changer.

## Fichiers

- `core.py` : données. `app.py` : fenêtre. `terminal.py`, `dialogs.py`, `widgets.py`, `theme.py` : ses briques.
- Tests : `/usr/bin/python3 -m unittest`.
- `~/.config/cc-home/config.json` : budgets, zoom, `roots` (dossiers où chercher les dépôts).
- `~/.local/state/cc-home/` : coûts relevés, dernières sessions ouvertes.
- `openspec/` : spécifications.
