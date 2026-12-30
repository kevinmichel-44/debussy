# Debussy

Terminal léger pour piloter ses sessions Claude Code : sessions, budget, worktrees, dans une seule fenêtre.
Python système + GTK 3 + VTE (le moteur de gnome-terminal). Pas d'Electron, pas de daemon. Seul appel réseau automatique :
`gh`, en lecture, pour l'état des PR. Il se coupe dans les réglages. La page Extensions lance aussi `claude mcp list` et
`claude plugin`, qui contactent tes serveurs et tes catalogues.

## Installer

Télécharge la [dernière version](https://github.com/kevinmichel-44/debussy/releases/latest).

- **Mac** (puce Apple, macOS 15 ou plus récent) : ouvre le `.dmg` et glisse Debussy dans Applications. L'application n'est pas
  signée par un compte Apple. Autorise-la une fois : `xattr -dr com.apple.quarantine /Applications/Debussy.app`.
- **Ubuntu, Debian** : `sudo apt install ./debussy_*_all.deb`. Pour désinstaller : `sudo apt remove debussy`.

Depuis les sources, sur Linux :

```bash
./install.sh              # crée ~/.local/bin/debussy et l'entrée de menu
./install.sh --uninstall  # à lancer avant d'installer le .deb : les sources passent devant le paquet
```

Publier : pousse un tag `v1.2.3`. GitHub Actions construit, essaie et publie le `.deb` (`package.sh`) et le `.dmg` (`mac/build.sh`).

## Utiliser

- **Ctrl+Maj+P** trouve tout : commandes, sessions en cours ou passées, worktrees.
- **Alt+1 à 9** ouvre la ligne de ce rang dans la liste de gauche. **Ctrl+Maj+B** masque la barre latérale.
- **Réglages** propose dix thèmes pour toute l'application, dont deux clairs : GitHub clair et Catppuccin Latte.
- **F1** affiche tous les raccourcis. **Ctrl+Maj+J** ouvre la prochaine session à traiter.
- **À traiter** liste les sessions qui attendent une réponse et suit la CI de leurs PR en direct : avancement, jobs en cours, échecs.
- **Nouvelle session** accepte une story (`sc-123` ou URL) et des modèles enregistrés, avec des champs `{nom}`.
- **Accueil** cherche dans les titres et dans le texte des conversations passées.
- **Worktrees** supprime par lot ce qui est propre et mergé. Les branches sont conservées.
- **Extensions** (Ctrl+Maj+X) active, met à jour et installe tes plugins, et connecte, ajoute ou supprime tes serveurs MCP. **Coût**
  montre les tokens que chaque plugin ajoute à une session.
- Le réglage « Garder les nouvelles sessions actives » les lance avec `claude --bg` : elles survivent à la fenêtre.
- Les cercles d'une session tournent quand elle travaille, sont figés quand elle est prête, et jaunes quand elle t'attend.
- Les sessions sont triées par urgence. Chaque statut a une forme, une couleur et un mot.

## Limites

- Les boutons de fenêtre sont ceux du bureau sur Linux, et les boutons rouge, jaune et vert sur Mac.
- Sur Mac, Cmd remplace Ctrl+Maj : Cmd+T, Cmd+P, Cmd+1 à 9. Un clic sur une notification n'ouvre pas la session.
- Extensions montre ce qui vaut pour toi partout. Un plugin réglé dans un projet garde le réglage de ce projet.
- Une session ouverte dans un autre terminal est visible, mais pas ouvrable ici. Il faut la quitter, puis la reprendre.
- Le coût est une estimation de Claude Code. Il n'est relevé que pour les sessions lancées depuis Debussy.
- Un seuil de budget ou de contexte déclenche une notification. Il ne bloque pas la session.
- Sans ce réglage, fermer la fenêtre arrête ses sessions. L'accueil propose de les rouvrir.
- `~/.claude/sessions` et les transcripts sont des formats internes : une version de Claude Code peut les changer.

## Fichiers

- `system.py` : ce qui change entre Linux et macOS. `mac/` : construction et essais de Debussy.app.
- `core.py` : données. `app.py` : fenêtre. `terminal.py`, `dialogs.py`, `widgets.py`, `theme.py` : ses briques.
- `extensions.py` : page Extensions. `plugins.py` : lecture et commandes des plugins et serveurs MCP.
- `emblem.py` : emblème animé d'une session. `prs.py` : état des PR. `search.py` : recherche dans les conversations.
- Tests : `/usr/bin/python3 -m unittest`.
- `~/.config/debussy/config.json` : seuils, zoom, modèles, `roots` (dossiers où chercher les dépôts).
- `~/.local/state/debussy/` : coûts relevés, dernières sessions ouvertes.
- `icons/` : icône de l'application. Elle reprend le symbole de Claude, une marque d'Anthropic : usage privé seulement.
- `openspec/` : spécifications.
