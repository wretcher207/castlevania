# MEMORY.md — Castlevania Project

## 2026-06-10 — Stage 1 Walking Skeleton: player controller + level scaffolded

**What was done:**
- Godot 4.6.3 installed on Mac (`brew install --cask godot`)
- godot-expert skill installed from local tarball to `~/.pi/agent/skills/godot-expert/`
- ROM extracted: header confirmed mapper 2 (UNROM), palette LUT generated, tile sheet (256×256, 1024 tiles) and Stage 1 level data dumped to `dumps/`
- Labeled disassembly cloned to `docs/reference/cv1-disasm/`

**Player controller (`src/player/player.gd`):**
- CharacterBody2D with 4-state FSM: IDLE, WALK, JUMP, FALL
- Physics: 60px/s walk, -180px/s jump, 600px/s² gravity (per spec)
- Sprite rendering: Sprite2D with region_rect from 10×5 sprite sheet, facing flip via scale.x

**Test level (`src/levels/test_stage.tscn`):**
- 512×240 stage, full-width floor at y=224, raised platform (64×16) at y=176
- Area2D win trigger at right edge (16×240)

**UI:**
- STAGE CLEAR overlay (`src/ui/stage_clear_overlay.tscn`): CanvasLayer with gold text on 70% black panel

**Main scene (`src/main.tscn`, `src/main.gd`):**
- Instantiates stage, player, Camera2D, overlay
- Camera2D with smoothing, bounded to level extents (0,0 to 512,240)
- Player clamped to level bounds (8–496 px), fall detection at y > 240
- Win trigger wired to overlay + input disable

**What was rejected:**
- Decoding sprite tile indices from assembly disassembly — too deep a rabbit hole for this session. PoseTableA → data pointer table → variable-length sprite defs → OAM tile indices → unknown CHR bank mapping.

**Decision: use CC0 reference sprites temporarily:**
The mr-arc castlevania-godot-public project (CC0) has a complete Simon sprite sheet (`textures/Simon.png`, 160×160, 50 frames at 16×32). We're using this for Stage 1 to verify the full pipeline. **This is temporary.** The next step is to write a proper sprite extraction tool that identifies Simon's tiles in the ROM tile sheet and builds our own sprite sheet from ROM-extracted tiles.

**Why:** The spec requires "All sprite frames came from the ROM via the extraction tool" for acceptance. The CC0 sprites ARE ROM-extracted (same ROM source), but not via our tool. This is a pragmatic shortcut to get the slice playable while the extraction tool is completed.

**Sprite frame layout** (from mr-arc, matching NES Simon):
- Frame 0: Idle (standing)
- Frame 1: Walk frame 1 (stride left)
- Frame 2: Walk frame 2 (stride right)  
- Frame 9: Air/duck (legs tucked up)
- Frames 10-12: Whip/throwing (deferred)
- Frames 6-8: Death (deferred)

**Next session priorities:**
1. Write sprite extraction tool that finds Simon's tiles in the ROM tile sheet
2. Verify pixel-perfect rendering with Godot editor
3. Test walk/jump/land/win-trigger end-to-end manually
4. Address any physics tuning (jump height, gravity feel)
5. Track down which 2C02 palette entries Simon uses for authentic colors
