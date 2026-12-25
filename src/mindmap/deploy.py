"""Deploy-time switches for packaged builds (exe / app bundles).

These constants are compiled INTO the executable. They exist for the case
where the build environment is not controllable — no env vars, no config
file on the target machine: flip the value here in the source tree BEFORE
running ``scripts/build_exe.ps1`` (or the CI build), and every shipped build
boots in that state. The matching CLI flags always override.
"""

from __future__ import annotations

# True = the packaged app boots straight into GAME MODE: the header banner is
# hidden, the menu bar keeps only File ▸ Load Scene… / File ▸ Exit, and every
# scene edit is locked (selection + navigation stay live). Same effect as the
# ``--game`` CLI flag; when the flag is not passed this constant decides the
# shipped behaviour (False = the normal editable build). See mindmap/app/gamemode.py for what gets applied.
DEPLOY_GAME_MODE = False
