"""Entrée de cc-home.app : la fenêtre, ou le relevé d'usage que Claude Code lance à chaque message."""
import sys

if sys.argv[1:] == ["statusline"]:
    import core
    core.statusline_main()
else:
    import app
    sys.exit(app.main())
