## Installer

**Mac** (puce Apple, macOS 15 ou plus récent) : ouvre le `.dmg` et glisse cc-home dans Applications. L'application n'est pas signée par
un compte Apple, donc macOS la bloque au premier lancement. Autorise-la une fois avec
`xattr -dr com.apple.quarantine /Applications/cc-home.app`, ou dans Réglages Système > Confidentialité et sécurité > Ouvrir quand même.

**Ubuntu, Debian** : `sudo apt install ./cc-home_*_all.deb`

La commande `claude` doit déjà être installée. `gh` est facultatif : il sert à l'état des PR.

L'icône reprend le symbole de Claude, une marque d'Anthropic : usage privé seulement.
