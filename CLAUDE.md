# CLAUDE.md — Castlevania (1986) Recreation Project

Project-specific instructions for Claude Code working on this faithful PC recreation of the original NES Castlevania (1986). Project lives at `C:\Users\David\dead-pixel-os\Castlevania`.

---

## What this is

A 1:1 PC recreation of NES Castlevania (US cart version, 1987, PRG1). Engine: **Godot 4.6.3-stable** (binary at `tools/godot/`). Cross-platform (Win/Mac/Linux) from day one. AI agents write code, generate pixel art, compose chiptune covers, design levels.

**Stage 1 first** — prove the loop end-to-end, then scale to all 6 blocks.

---

## User: David Russell

- Death metal musician, web developer, runs Dead Pixel Design (Houlton, ME)
- Strong: audio engineering, web dev, bias to action
- New to: game dev, Godot, NES internals — needs real explanations, not jargon
- Voice: stream of consciousness, varied sentence lengths, direct

**Match this exactly when writing anything on his behalf.** Never default to polished corporate prose.

---

## Non-negotiable project decisions (locked 2026-06-06)

| Decision | Choice | Why |
|---|---|---|
| ROM source | US cart version (PRG1, 128KB, mapper 2/UNROM) | Already on disk at `rom/`, US region |
| Stage scope | Stage 1 first, all 6 if it works | Prove the loop before scaling |
| Music | Original track covers, DefleMask (.ftm) | Authenticity over AI chiptune-flavored |
| Multiplayer | Single-player solo | Learning project, no IP concerns |
| Platforms | Win/Mac/Linux from start | Godot cross-platform is free, set up early |
| Engine version | Godot 4.6.3-stable (verified) | Pre-installed at `tools/godot/`, `project.godot` boots clean at 256×240 |
| IP posture | Not for distribution, learning only | David's call, no need to over-engineer clean IP |

**These decisions are locked. Do not relitigate them in conversation. If a later requirement forces a change, surface the conflict and ask before changing.**

---

## Technical baseline

- **Resolution:** 256×240 (NTSC native) — render at this internal res, integer scale up
- **Tile size:** 8×8 BG, 16×16 metatiles
- **Sprites:** 4 colors per sprite (3 + transparency)
- **Palette:** 2C02, ~52 unique colors
- **Audio:** 2A03 stock (2 pulse + 1 triangle + 1 noise + 1 DPCM) — **NO VRC6**
- **Mapper:** UNROM (iNES mapper 2) per the actual ROM header. The earlier research said MMC3, but the iNES header on this ROM says mapper 2. We're not emulating, so the mapper number only matters for understanding bank layout when reading the disassembly.
- **Game logic:** 1:1 with original — same HP, same whip upgrades, same sub-weapons, same heart costs

**Common mistakes to avoid:**
- Confusing Castlevania I (1986) with Castlevania III (1989) — CV1 has no VRC6
- Confusing the NES cart version with the Famicom Disk System version (FDS has different mapper)
- Citing "Koji Yamada" as composer — it's **Kinuyo Yamashita**
- Treating fan-translated English block names as official

---

## Godot 4 project settings (recipe)

```ini
# project.godot — display + rendering sections
display/window/size/viewport_width = 256
display/window/size/viewport_height = 240
display/window/stretch/mode = "viewport"
display/window/stretch/aspect = "keep"
display/window/stretch/scale_mode = "integer"
rendering/textures/canvas_textures/default_texture_filter = 0  # nearest neighbor
rendering/textures/default_canvas_item_texture_filter = 0
rendering/2d/snap/snap_2d_transforms_to_pixel = true
rendering/2d/snap/snap_2d_vertices_to_pixel = true
```

These settings are the foundation of any pixel-art Godot project. Apply once at project bootstrap, never touch again unless the spec changes. **Note:** in Godot 4, `Viewport.CONTENT_SCALE_MODE_*` enum is gone — pixel-perfect rendering is configured in `project.godot` only, not from script.

---

## AI agent integration

- **Coding agent:** Claude Code (already in use) + [Coding-Solo/godot-mcp](https://github.com/Coding-Solo/godot-mcp) for scene/run/debug tools
- **Pixel art:** PixelLab cloud for character consistency, Aseprite for hand-tweaks, [aseprite-mcp](https://github.com/diivi/aseprite-mcp) for AI-iteration
- **Music:** DefleMask for authentic 2A03 sound
- **Reference repos:**
  - [josephstevenspgh/Castlevania-Labelled-Disassembly](https://github.com/josephstevenspgh/Castlevania-Labelled-Disassembly) — 28k lines 6502 asm
  - [mr-arc/castlevania-godot-public](https://github.com/mr-arc/castlevania-godot-public) — active Godot 4 CV1 from-scratch port (CC0)

---

## Workflow conventions

- **When starting work on a stage:** read the relevant section of `docs/stage{N}-spec.md` first, then read the asm reference for that stage's level data
- **When extracting assets from ROM:** use `tools/extract_rom.py`, never hand-edit raw ROM bytes
- **When generating AI art:** post-process with nearest-neighbor downscale to force pixel grid
- **When writing GDScript:** use the `snake_case` Godot convention, type everything, prefer composition over inheritance
- **When unsure about engine API:** check the Godot 4.6 docs (https://docs.godotengine.org/en/stable/) before guessing

---

## Don't / Do

**Don't:**
- Don't add features not in the original (no modern QoL, no save states, no rewind)
- Don't refactor code that works just because you'd do it differently
- Don't add abstractions for single-use code
- Don't commit `rom/`, `.godot/`, or extracted ROM dumps to git
- Don't use VRC6 audio (that's Castlevania III)
- Don't assume CV3 mechanics (no level select, no partner system, no time-traversal)

**Do:**
- Do match original mechanics 1:1 (HP, hearts, whip levels, sub-weapons)
- Do use integer scaling, nearest neighbor, 256×240 internal res
- Do use 2A03 audio (no VRC6)
- Do reference the labeled disassembly for game-logic edge cases
- Do ship cross-platform (Win/Mac/Linux) from the start
- Do log new decisions to MEMORY.md at the workspace root (parent dir, `C:\Users\David\dead-pixel-os\MEMORY.md`)

---

## Reference research

Full deep-research report at `docs/research-2026-06-05.md` — 5 angles, verified sources, recommended stack rationale.

External references:
- [Nesdev wiki PPU](https://www.nesdev.org/wiki/PPU) — for technical PPU/2C02 questions
- [DataCrystal/TCRF — Castlevania (NES)](https://datacrystal.tcrf.net/wiki/Castlevania) — technical wiki, ROM map, RAM map
- [NESMaps — Castlevania](https://www.nesmaps.com/maps/Castlevania/Castlevania.html) — full level PNGs
- [Godot 4 — multiple resolutions](https://docs.godotengine.org/en/stable/tutorials/rendering/multiple_resolutions.html) — pixel-art recipe
