## Installer

**Mac** (puce Apple, macOS 15 ou plus récent) : ouvre le `.dmg` et glisse Debussy dans Applications. L'application n'est pas signée par
un compte Apple, donc macOS la bloque au premier lancement. Autorise-la une fois avec
`xattr -dr com.apple.quarantine /Applications/Debussy.app`, ou dans Réglages Système > Confidentialité et sécurité > Ouvrir quand même.

**Ubuntu, Debian** : `sudo apt install ./debussy_*_all.deb`

Debussy s'appelait cc-home. Tes réglages et tes coûts sont repris. Sur Ubuntu et Debian, le paquet remplace l'ancien. Sur Mac,
mets l'ancien `cc-home.app` à la corbeille.

La commande `claude` doit déjà être installée. `gh` est facultatif : il sert à l'état des PR.

L'icône reprend le symbole de Claude, une marque d'Anthropic : usage privé seulement.
