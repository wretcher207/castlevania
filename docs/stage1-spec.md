# Stage 1 — Walking Skeleton (Vertical Slice 1)

**Date:** 2026-06-06
**Status:** Draft
**Goal:** Prove the player controller + stage-clear loop work end-to-end. Nothing else.

This is the smallest slice that exercises sprite rendering, input, physics, camera, and a win condition. Combat, enemies, sub-weapons, hearts, HP, music, scrolling, and the actual Stage 1 block layout are all deferred to later slices.

---

## What's in

- Player character (Simon sprite, 16×32, NES-authentic walk cycle extracted from ROM)
- Walk left + walk right
- Jump (single jump, no double jump, no variable height)
- Land on platforms; no falling through
- One flat floor + one raised platform for jump testing
- Right-edge trigger → "STAGE CLEAR" overlay
- Camera follows player, bounded to level extents
- One-screen test level, no scrolling
- Palette-correct sprite rendering (2C02 colors via ROM extract)

## What's NOT in (deferred)

Whip, sub-weapons, enemies, hearts, HP, damage, knockback, i-frames, music, audio bus, scrolling, the actual Stage 1 block layout, save states, pause menu, screen transitions, death/respawn, title screen, ending.

---

## Player spec (locked values)

| Property | Value | Notes |
|---|---|---|
| Sprite size | 16×32 | matches NES Simon |
| Colors per sprite | 4 (3 + transparency) | NES hardware constraint |
| Walk speed | 60 px/s | CV1 reference (mr-arc) |
| Jump initial velocity | -180 px/s | tune in impl to feel right |
| Gravity | 600 px/s² | tune in impl to feel right |
| Input | Arrow keys + WASD | no gamepad yet |
| States | idle, walk, jump, fall | single FSM, no combat states |
| Sprite frames needed | 5–6 | idle ×1, walk ×3, jump ×1, fall ×1 |
| Sprite source | ROM extract via `tools/extract_rom.py` | do NOT hand-draw |

## Level spec

- One test stage, 512×240 (two screens wide, no scrolling in this slice)
- Floor: full-width flat platform at y = 224
- One raised platform (16 px tall, 64 px wide) for jump testing
- Win zone: 16×240 trigger area at right edge
- Out of bounds: if player y > 240, log "FELL" and halt (no respawn logic yet)

## Camera spec

- Camera2D, follows player with lerp
- Bounded to level extents (no scroll past right edge)
- Snap to integer pixels (matches pixel-perfect recipe in `Castlevania/CLAUDE.md`)

## Win condition

When the player enters the right-edge trigger area:

1. Print `STAGE CLEAR` to console
2. Show a `STAGE CLEAR` Label overlay, centered in the viewport
3. Disable player input
4. Do not quit — leave the scene running so David can poke at it

---

## Acceptance criteria

Slice is done when ALL of these are true:

- [ ] Player sprite renders at 16×32 in the 256×240 viewport
- [ ] Sprite colors match the NES 2C02 palette (extracted from ROM, not guessed)
- [ ] Walk left and walk right at NES-authentic speed
- [ ] Jump rises, falls, lands cleanly
- [ ] Player does not fall through the floor or raised platform
- [ ] Player does not walk off the left edge of the screen
- [ ] Player does not walk off the right edge until the win trigger
- [ ] Walking into the right-edge trigger fires the "STAGE CLEAR" overlay
- [ ] Camera follows with no jitter at 60fps
- [ ] 60fps sustained, vsync on, no GC stutter
- [ ] All sprite frames came from the ROM via the extraction tool (no hand-drawn pixels)
- [ ] Run command: `Godot_v4.6.3-stable_win64.exe --path .` from `Castlevania/` boots the slice

## Open questions

None for this slice. Keep scope tight.

---

## References (already on disk)

- `Castlevania/CLAUDE.md` — locked decisions + Godot pixel-perfect recipe (do not relitigate)
- `Castlevania/docs/research-2026-06-05.md` — deep research report
- `Castlevania/rom/Castlevania (U) (PRG1) [T+Spa1.00_Chilensis].nes` — source ROM (gitignored)
- `Castlevania/tools/godot-mcp/` — godot-mcp source (read-only reference; wired via `.mcp.json`)
- `Castlevania/.mcp.json` — godot-mcp server config (project-scoped, trust approval pending)
- `Castlevania/docs/reference/castlevania-godot-public/` — mr-arc's working CV1 port (CC0, read-only — do not import or wire into `project.godot`)

## External references

- [Godot 4 CharacterBody2D](https://docs.godotengine.org/en/stable/classes/class_characterbody2d.html)
- [Godot 4 TileMap tutorial](https://docs.godotengine.org/en/stable/tutorials/2d/using_tilemaps.html)
- [Godot 4 multiple resolutions (pixel-perfect recipe)](https://docs.godotengine.org/en/stable/tutorials/rendering/multiple_resolutions.html)
- [josephstevenspgh/Castlevania-Labelled-Disassembly](https://github.com/josephstevenspgh/Castlevania-Labelled-Disassembly) — sprite data offsets

---

## After this slice

When the walking skeleton lands cleanly, the next slice adds the whip. Slice after that: one enemy. Slice after that: one sub-weapon. Each slice must land before the next starts — the goal is a tight feedback loop, not a big-bang release.
