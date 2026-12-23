"""Game-layer package: Qt-free rules machinery that turns a scene into an
interactive world (triggers, zones, conditions). Imported by io (schema
normalisation) and app (window wiring); this package itself imports nothing
from the rest of mindmap so the dependency direction stays io ← app, game ← *."""
