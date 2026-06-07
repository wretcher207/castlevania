# Reference repos

Cloned locally for development reference. **Not tracked in git** — re-clone with the commands below as needed.

## castlevania-godot-public (mr-arc, CC0)

A from-scratch Godot 4 port of Castlevania (1986). Used as a structural reference for scene composition, autoloads, and player/enemy patterns. We're building from scratch (not forking) so we can match the original mechanics 1:1.

```bash
git clone https://github.com/mr-arc/castlevania-godot-public.git docs/reference/castlevania-godot-public
```

Source: https://github.com/mr-arc/castlevania-godot-public (CC0)

## Adding more references

Drop a sibling folder here and add it to `.gitignore`. If the reference is meant to be vendored (not just consulted), open a conversation first — vendoring third-party code needs a deliberate decision.
