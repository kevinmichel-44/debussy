# cc-home

Terminal léger pour piloter ses sessions Claude Code : sessions, budget, worktrees, dans une seule fenêtre.
Python système + GTK 3 + VTE (le moteur de gnome-terminal). Pas d'Electron, pas de daemon. Seul appel réseau :
`gh`, en lecture, pour l'état des PR. Il se coupe dans les réglages.

## Installer

```bash
./install.sh              # crée ~/.local/bin/cc-home et l'entrée de menu
./install.sh --uninstall
```

## Utiliser

- **Ctrl+Maj+P** trouve tout : commandes, sessions en cours ou passées, worktrees.
- **Alt+1 à 9** ouvre la ligne de ce rang dans la liste de gauche. **Ctrl+Maj+B** masque la barre latérale.
- **Réglages** propose neuf thèmes pour toute l'application : Padam, iTerm, Dracula, Nord, Solarized…
- **F1** affiche tous les raccourcis. **Ctrl+Maj+J** ouvre la prochaine session à traiter.
- **À traiter** liste les sessions qui attendent une réponse et suit la CI de leurs PR en direct : avancement, jobs en cours, échecs.
- **Nouvelle session** accepte une story (`sc-123` ou URL) et des modèles enregistrés, avec des champs `{nom}`.
- **Accueil** cherche dans les titres et dans le texte des conversations passées.
- **Worktrees** supprime par lot ce qui est propre et mergé. Les branches sont conservées.
- Le réglage « Garder les nouvelles sessions actives » les lance avec `claude --bg` : elles survivent à la fenêtre.
- Les cercles d'une session tournent quand elle travaille, sont figés quand elle est prête, et jaunes quand elle t'attend.
- Les sessions sont triées par urgence. Chaque statut a une forme, une couleur et un mot.

## Limites

- Une session ouverte dans un autre terminal est visible, mais pas ouvrable ici. Il faut la quitter, puis la reprendre.
- Le coût est une estimation de Claude Code. Il n'est relevé que pour les sessions lancées depuis cc-home.
- Un seuil de budget ou de contexte déclenche une notification. Il ne bloque pas la session.
- Sans ce réglage, fermer la fenêtre arrête ses sessions. L'accueil propose de les rouvrir.
- `~/.claude/sessions` et les transcripts sont des formats internes : une version de Claude Code peut les changer.

## Fichiers

- `core.py` : données. `app.py` : fenêtre. `terminal.py`, `dialogs.py`, `widgets.py`, `theme.py` : ses briques.
- `emblem.py` : emblème animé d'une session. `prs.py` : état des PR. `search.py` : recherche dans les conversations.
- Tests : `/usr/bin/python3 -m unittest`.
- `~/.config/cc-home/config.json` : seuils, zoom, modèles, `roots` (dossiers où chercher les dépôts).
- `~/.local/state/cc-home/` : coûts relevés, dernières sessions ouvertes.
- `icons/` : icône de l'application. Elle reprend le symbole de Claude, une marque d'Anthropic : usage privé seulement.
- `openspec/` : spécifications.
