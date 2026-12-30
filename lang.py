"""Langue de l'interface. Le code est écrit en français : chaque texte sert de clé, EN donne sa version anglaise."""
import os

NAMES = {"": "Langue du système", "fr": "Français", "en": "English"}  # valeurs du réglage « language »
current = "fr"


def system():
    """Langue du bureau. Le français pour lui, l'anglais pour toutes les autres."""
    name = next(filter(None, map(os.environ.get, ("LC_ALL", "LC_MESSAGES", "LANG"))), "")
    return "fr" if name.lower().startswith("fr") else "en"


def use(name):
    """name : "fr", "en", ou autre chose pour suivre le système."""
    global current
    current = name if name in ("fr", "en") else system()


def tr(text, /, **values):
    """text dans la langue choisie, avec ses {valeurs}. Le nombre n accorde les « (s) »."""
    if current == "en":
        text = EN.get(text, text)
    if "n" in values:
        one = values["n"] == 1 or current == "fr" and values["n"] == 0
        text = text.replace("(s)", "" if one else "s")
    return text.format(**values) if values else text


EN = {
    # Pages et commandes
    "À traiter": "To do", "Accueil": "Home", "Worktrees": "Worktrees", "Extensions": "Extensions", "Terminaux": "Terminals",
    "Rechercher ou lancer": "Find or run", "Nouvelle session": "New session", "Nouveau shell": "New shell",
    "Session suivante à traiter": "Next session to do",
    "Afficher ou masquer la liste des sessions": "Show or hide the session list",
    "Diviser à droite": "Split right", "Diviser en bas": "Split down", "Fermer le panneau": "Close the pane",
    "Arrêter la session d'arrière-plan": "Stop the background session", "Copier": "Copy", "Coller": "Paste",
    "Chercher dans le terminal": "Find in the terminal", "Terminal précédent": "Previous terminal",
    "Terminal suivant": "Next terminal", "Agrandir le texte": "Larger text", "Réduire le texte": "Smaller text",
    "Plein écran": "Full screen", "Réglages": "Settings", "Raccourcis": "Shortcuts", "Aide": "Help",
    # Boutons
    "Fermer": "Close", "Annuler": "Cancel", "Supprimer": "Delete", "Actualiser": "Refresh", "Réessayer": "Try again",
    "Lancer": "Start", "Arrêter": "Stop", "Quitter": "Quit", "Enregistrer": "Save", "Remplacer": "Replace",
    "Ajouter": "Add", "Ajouter…": "Add…", "Installer…": "Install…", "Connecter": "Connect", "Mettre à jour": "Update",
    # Statuts
    "Attend ta réponse": "Needs your answer", "À lire": "To read", "Travaille": "Working", "Commande en cours": "Command running",
    "Prête": "Ready", "Terminée": "Ended", "Statut inconnu": "Unknown status",
    "CI réussie": "CI passed", "CI échouée": "CI failed", "CI en cours": "CI running", "Pas de CI": "No CI",
    "Ouverte": "Open", "Brouillon": "Draft", "Mergée": "Merged", "Fermée": "Closed",
    "À TRAITER": "TO DO", "EN COURS": "WORKING", "PRÊTES": "READY", "DÉMARRAGE": "STARTING", "SHELLS": "SHELLS",
    "TERMINÉES": "ENDED",
    "Arrière-plan": "Background", "Autre terminal": "Other terminal",
    # Nombres et durées
    " : ": ": ", "{p} %": "{p}%", "{v} Go": "{v} GB", "{v} Mo": "{v} MB", "{d} j {h} h": "{d} d {h} h", "{d} j": "{d} d",
    "il y a {age}": "{age} ago", "à l'instant": "just now", "jamais": "never",
    # Sessions
    "Chargement des sessions…": "Loading sessions…", "Sessions illisibles : {err}": "Cannot read sessions: {err}",
    "Aucune session en cours.": "No session is running.", "{n} session(s) en cours": "{n} session(s) running",
    "Arrêter cette session": "Stop this session", "Arrêter la session": "Stop the session",
    "Arrêter cette session ?": "Stop this session?", "Fermer cette session ?": "Close this session?",
    "Fermer ce panneau, la session continue": "Close this pane, the session goes on",
    "« {name} » s'arrête. Tu pourras la reprendre depuis l'accueil.": "“{name}” stops. You can resume it from Home.",
    "« {name} » n'a pas fini. Sa conversation est conservée.": "“{name}” is not finished. Its conversation is kept.",
    "« {name} » est arrêtée. Tu peux la reprendre depuis l'accueil.": "“{name}” is stopped. You can resume it from Home.",
    "« {name} » continue en arrière-plan.": "“{name}” goes on in the background.",
    "Arrêt impossible : {err}": "Cannot stop: {err}",
    "« {name} » tourne dans un autre terminal (pid {pid}). Pour l'ouvrir ici, quitte-la là-bas avec /exit, puis reprends-la "
    "depuis l'accueil.": "“{name}” runs in another terminal (pid {pid}). To open it here, leave it there with /exit, then resume "
    "it from Home.",
    "Aucune autre session à traiter dans cette fenêtre.": "No other session to do in this window.",
    "Ce panneau n'affiche pas une session d'arrière-plan.": "This pane does not show a background session.",
    "Quitter Debussy ?": "Quit Debussy?",
    "Sessions Claude qui s'arrêtent : {n}. L'accueil proposera de les rouvrir.":
    "Claude sessions that stop: {n}. Home will offer to reopen them.",
    "Aucun terminal ouvert.": "No open terminal.",
    # Accueil
    "Limite 5 h": "5-hour limit", "Limite 7 jours": "7-day limit", "Coût du jour": "Cost today",
    "Coût sur 7 jours": "Cost over 7 days", "5 h": "5 h", "7 j": "7 d",
    "Connue après un message envoyé ici.": "Known after a message sent here.",
    "Réinitialisée dans {time}.\nRelevé {age}.": "Resets in {time}.\nRead {age}.",
    "Aucun budget défini.": "No budget set.", "Moyenne {cost} par jour.": "Average {cost} a day.",
    "{p} % de {cost}.": "{p}% of {cost}.", "{cost} sur {limit}": "{cost} of {limit}", "{n} à traiter": "{n} to do",
    "Limites du forfait et coût estimé du jour": "Plan limits and estimated cost today",
    "Budget du jour dépassé": "Daily budget exceeded", "Budget de session dépassé": "Session budget exceeded",
    "Contexte presque plein": "Context almost full", "Tu peux lancer /compact.": "You can run /compact.",
    "Reprendre une session": "Resume a session",
    "Rouvrir {n} session(s) de la dernière fois": "Reopen {n} session(s) from last time",
    "Chercher par titre, dossier ou texte des conversations": "Search by title, folder or conversation text",
    "Chargement des sessions passées…": "Loading past sessions…", "Recherche impossible : {err}": "Cannot search: {err}",
    "DANS LES CONVERSATIONS ({n})": "IN CONVERSATIONS ({n})", "Recherche dans les conversations…": "Searching conversations…",
    "Aucune session passée ne correspond.": "No past session matches.", "Effacer la recherche": "Clear the search",
    "Aucune session passée.": "No past session.",
    # À traiter et pull requests
    "Rien à traiter. Les sessions qui attendent une réponse ou ont fini apparaissent ici.":
    "Nothing to do. Sessions that need an answer or are finished appear here.",
    "Pull requests ouvertes": "Open pull requests",
    "Aucune PR ouverte dans les sessions en cours.": "No open PR in the running sessions.",
    "Lecture de GitHub désactivée dans les réglages : liens seulement.": "Reading GitHub is off in the settings: links only.",
    "GitHub ne répond pas : {err}. État relevé {age}.": "GitHub does not answer: {err}. State read {age}.",
    "En direct : relevé toutes les {s} secondes.": "Live: read every {s} seconds.",
    "{n} fil(s) de review ouvert(s)": "{n} open review thread(s)", "et {n} autre(s) job(s)": "and {n} more job(s)",
    "Ouvrir {url}": "Open {url}", "Échec": "Failed", "{word} : ouvrir le journal de {job}": "{word}: open the log of {job}",
    "{n} PR mergée(s) ou fermée(s)": "{n} merged or closed PR(s)", "Autorisation demandée": "Permission requested",
    "réponse GitHub illisible": "unreadable answer from GitHub",
    # Worktrees
    "Choisis un dépôt dans la liste.": "Choose a repository in the list.", "Supprimables seulement": "Removable only",
    "Tailles": "Sizes", "Calculer la taille de chaque worktree": "Compute the size of each worktree",
    "Tout sélectionner": "Select all", "Supprimer la sélection": "Delete the selection",
    "Dépôts illisibles : {err}": "Cannot read repositories: {err}",
    "Aucun dépôt git dans les dossiers configurés.": "No git repository in the configured folders.",
    "Recherche des dépôts…": "Looking for repositories…", "Lecture des worktrees…": "Reading worktrees…",
    "Worktrees illisibles : {err}": "Cannot read worktrees: {err}", "{name} : {n} worktree(s)": "{name}: {n} worktree(s)",
    "Aucun worktree supprimable ici.": "No removable worktree here.", "Tout afficher": "Show all", "Analyse…": "Checking…",
    "Sélectionner {name}": "Select {name}", "HEAD détachée": "detached HEAD",
    "État illisible : {err}": "Cannot read the state: {err}",
    "Bloqué : ": "Blocked: ", "PR #{number} mergée": "PR #{number} merged", "supprimable": "removable",
    " ou plus": " or more", "{n} sélectionné(s)": "{n} selected", "{n} supprimable(s)": "{n} removable",
    "taille illisible": "size unreadable",
    "{n} worktree(s) supprimé(s). Les branches sont conservées.": "{n} worktree(s) deleted. Branches are kept.",
    "Aucun worktree supprimé.": "No worktree deleted.", "Conservés :": "Kept:",
    "Suppression impossible : {err}": "Cannot delete: {err}", "illisible, conservé": "unreadable, kept",
    "perdu : {file}": "lost: {file}", "… et {n} autre(s)": "… and {n} more",
    " {size} libérés.": " This frees {size}.", " {size} ou plus libérés.": " This frees {size} or more.",
    "Les branches sont conservées. Les fichiers ignorés par git, marqués « perdu », sont supprimés définitivement.":
    "Branches are kept. Files that git ignores, marked “lost”, are deleted for good.",
    "Supprimer {n} worktree(s) ?": "Delete {n} worktree(s)?",
    "dépôt principal": "main repository", "dossier absent": "missing folder", "verrouillé": "locked",
    "{n} fichier(s) non commité(s)": "{n} uncommitted file(s)",
    "contient {n} autre(s) worktree(s)": "contains {n} other worktree(s)",
    "{n} commit(s) non poussé(s)": "{n} unpushed commit(s)", "utilisé par un processus": "used by a process",
    "Suppression bloquée : ": "Deletion blocked: ", "git {command} : code {code}": "git {command}: code {code}",
    # Lancement
    "Nouvelle session Claude": "New Claude session", "Dossier": "Folder", "Modèle Claude": "Claude model", "Effort": "Effort",
    "Nom": "Name", "Worktree": "Worktree", "Story": "Story", "Premier message": "First message", "Par défaut": "Default",
    "facultatif": "optional", "facultatif : sc-123 ou URL Shortcut": "optional: sc-123 or Shortcut URL",
    "facultatif : crée un worktree isolé": "optional: creates an isolated worktree",
    "Un champ {nom} dans le message est demandé au lancement.": "A {name} field in the message is asked at start.",
    "Compléter le premier message": "Complete the first message", "Message envoyé": "Message sent",
    "Préréglage": "Preset", "Aucun": "None", "Supprimer ce préréglage": "Delete this preset",
    "Enregistrer comme préréglage…": "Save as preset…", "Enregistrer comme préréglage": "Save as preset",
    "Nom du préréglage": "Preset name", "Remplacer ce préréglage ?": "Replace this preset?",
    "« {name} » existe déjà.": "“{name}” already exists.", "Supprimer ce préréglage ?": "Delete this preset?",
    "« {name} » disparaît de la liste.": "“{name}” leaves the list.",
    "La session « {name} » travaille déjà sur sc-{number}.": "The session “{name}” already works on sc-{number}.",
    "Ouvrir la session": "Open the session",
    "Un worktree existe déjà pour sc-{number} : {path}": "A worktree already exists for sc-{number}: {path}",
    "Travailler dedans": "Work in it",
    "Ce n'est pas une story. Écris sc-123, 123 ou l'URL Shortcut.": "This is not a story. Write sc-123, 123 or the Shortcut URL.",
    "Le dossier {path} n'existe plus. Choisis-en un autre.": "The folder {path} no longer exists. Choose another one.",
    "Un worktree demande un dossier qui est dans un dépôt git.": "A worktree needs a folder that is in a git repository.",
    "Lis la story Shortcut {ref} et ses commentaires, puis propose un plan avant de coder.":
    "Read the Shortcut story {ref} and its comments, then propose a plan before you code.",
    "Lancement de la session en arrière-plan…": "Starting the session in the background…",
    "Session lancée sans arrière-plan, elle s'arrêtera avec la fenêtre. Cause : {err}":
    "Session started without the background service, it will stop with the window. Cause: {err}",
    "Claude Code ne répond pas. Regarde dans la liste si la session est lancée.":
    "Claude Code does not answer. Check in the list if the session is started.",
    "La session est lancée, mais son identifiant est illisible. Ouvre-la depuis la liste.":
    "The session is started, but its id is unreadable. Open it from the list.",
    # Terminal
    "Échec du lancement : {err}": "Cannot start: {err}", "Session détachée ou arrêtée": "Session detached or stopped",
    "Commande terminée": "Command ended", "Session terminée": "Session ended",
    "{what}. Entrée pour la reprendre, {keys} pour fermer.": "{what}. Enter to resume it, {keys} to close.",
    "{what}. Entrée pour relancer, {keys} pour fermer.": "{what}. Enter to run it again, {keys} to close.",
    "debussy : shell introuvable ({shell})": "debussy: shell not found ({shell})",
    "Options": "Options", "par défaut": "default", "Coût par jour": "Cost per day",
    "lun mar mer jeu ven sam dim": "Mon Tue Wed Thu Fri Sat Sun", "L M M J V S D": "M T W T F S S",
    # Réglages et raccourcis
    "Apparence": "Appearance", "Alertes": "Alerts", "Sessions": "Sessions", "Pages": "Pages", "Terminal": "Terminal",
    "Affichage": "Display",
    "Langue": "Language", "Langue du système": "System language", "Français": "Français", "English": "English",
    "Alerte par jour ($)": "Daily alert ($)", "Alerte par session ($)": "Session alert ($)",
    "Alerte de contexte (%)": "Context alert (%)", "Alerte de contexte (tokens)": "Context alert (tokens)",
    "0 = pas d'alerte": "0 = no alert",
    "Sessions lancées depuis Debussy. 0 = pas d'alerte": "Sessions started from Debussy. 0 = no alert",
    "Autres sessions, dont la fenêtre est inconnue. 0 = pas d'alerte": "Other sessions, whose window is unknown. 0 = no alert",
    "Thème": "Theme", "Aperçu": "Preview",
    "Lire l'état des PR avec gh (lecture seule)": "Read the state of PRs with gh (read-only)",
    "Garder les nouvelles sessions actives quand la fenêtre se ferme": "Keep new sessions alive when the window closes",
    "Utilise le service d'arrière-plan de Claude Code (claude --bg), encore expérimental.":
    "Uses the background service of Claude Code (claude --bg), still experimental.",
    "Dossiers des dépôts git": "Folders of git repositories", "Introuvable : ": "Not found: ",
    "Un dossier par ligne, exploré sur deux niveaux.": "One folder per line, searched two levels deep.",
    "Le coût est une estimation, relevée pour les sessions lancées depuis Debussy.":
    "Cost is an estimate, recorded for sessions started from Debussy.",
    "Réglages illisibles, valeurs par défaut utilisées. {path} : {err}":
    "Cannot read the settings, defaults are used. {path}: {err}",
    "Réglage non enregistré. {err}": "Setting not saved. {err}", "un objet JSON est attendu": "a JSON object is expected",
    "{path} est illisible, il n'est pas modifié : {err}": "{path} is unreadable, it is not changed: {err}",
    "Maj": "Shift", "PgPréc": "PgUp", "PgSuiv": "PgDn", "Ligne 1 à 9 de la liste": "Line 1 to 9 of the list",
    "{key}+1 à 9": "{key}+1 to 9", "Ouvrir un lien": "Open a link", "{key}+clic": "{key}+click",
    "Commande, session ou worktree": "Command, session or worktree", "Aucun résultat": "No result",
    "Chercher « {text} » dans les conversations": "Search “{text}” in conversations", "Reprendre · {path}": "Resume · {path}",
    # Extensions
    "Filtrer": "Filter", "Serveurs MCP": "MCP servers", "Plugins": "Plugins", "Coût": "Cost",
    "Calculer les tokens que chaque plugin ajoute à une session": "Compute the tokens that each plugin adds to a session",
    "Mettre à jour tous tes plugins": "Update all your plugins", "Ajouter un serveur MCP": "Add an MCP server",
    "Ouvrir le gestionnaire de plugins": "Open the plugin manager",
    "Un changement vaut pour les prochaines sessions. Dans une session ouverte, lance /reload-plugins.":
    "A change applies to the next sessions. In an open session, run /reload-plugins.",
    "Serveurs MCP : vérification…": "MCP servers: checking…",
    "Claude contacte chaque serveur, environ 10 secondes…": "Claude contacts each server, about 10 seconds…",
    "Serveurs illisibles : {err}": "Cannot read servers: {err}",
    "Serveurs MCP : {n} connecté(s) sur {total}": "MCP servers: {n} of {total} connected",
    "Aucun serveur MCP.": "No MCP server.", "Aucun serveur ne correspond.": "No server matches.",
    "Connexion à {name}": "Connection to {name}", "Adresse https ou commande": "https address or command",
    "Serveur non ajouté : {err}.": "Server not added: {err}.", "« {name} » est ajouté.": "“{name}” is added.",
    "Supprimer ce serveur MCP ?": "Delete this MCP server?",
    "« {name} » et ses réglages sont retirés de Claude Code. Pour le retrouver, il faudra l'ajouter de nouveau.":
    "“{name}” and its settings are removed from Claude Code. To get it back, you must add it again.",
    "« {name} » est supprimé.": "“{name}” is deleted.", "Commande refusée : {err}": "Command refused: {err}",
    "Connecté": "Connected", "À connecter": "To connect", "En échec": "Failed",
    "En attente d'approbation": "Waiting for approval",
    "Non vérifié": "Not checked", "connecteur claude.ai": "claude.ai connector", "ajouté à la main": "added by hand",
    "Lecture des plugins…": "Reading plugins…", "Plugins illisibles : {err}": "Cannot read plugins: {err}",
    "Plugins : {n} actif(s) sur {total}": "Plugins: {n} of {total} on",
    ", {tokens} tokens par session": ", {tokens} tokens per session",
    "Aucun plugin.": "No plugin.", "Aucun plugin ne correspond.": "No plugin matches.", "Activer {name}": "Turn on {name}",
    "« {name} » n'a pas changé : {err}": "“{name}” did not change: {err}",
    "« {name} » est activé pour les prochaines sessions.": "“{name}” is on for the next sessions.",
    "« {name} » est désactivé pour les prochaines sessions.": "“{name}” is off for the next sessions.",
    "Mise à jour de {n} plugin(s)…": "Updating {n} plugin(s)…",
    "{n} plugin(s) mis à jour : {names}.": "{n} plugin(s) updated: {names}.",
    "Aucune nouvelle version.": "No new version.", "Échec de mise à jour.": "Update failed.",
    "Calcul du coût de chaque plugin…": "Computing the cost of each plugin…", "Coût indisponible.": "Cost not available.",
    "Installer un plugin": "Install a plugin", "imposé par ton organisation": "required by your organisation",
    "synchronisé par Claude": "synced by Claude", "installé par un projet": "installed by a project", "intégré": "built in",
    "{n} serveur(s) MCP": "{n} MCP server(s)", "aussi dans {n} projet(s)": "also in {n} project(s)",
    "catalogues : {err}": "catalogues: {err}",
    "pas de réponse de claude après 60 secondes": "no answer from claude after 60 seconds",
    "réponse inattendue de claude plugin list": "unexpected answer from claude plugin list",
    "un guillemet n'est pas fermé dans la commande": "a quote is not closed in the command",
}
