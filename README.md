# Castlevania (1986) — Faithful PC Recreation

A from-scratch 1:1 PC recreation of the original NES Castlevania (1986, US cart version). Built with **Godot 4.4+** using **AI agents as a full pipeline partner** (code, pixel art, chiptune covers, level design).

## Scope

- **Engine:** Godot 4.4+ (GDScript first, C# if needed)
- **Targets:** Windows, macOS, Linux (cross-platform from the start)
- **Stages:** Start with Stage 1 (Block 1: "The Gates of Dracula"), scale to all 6
- **Art:** ROM-extracted sprites/tiles as the reference, AI-assisted pixel art (PixelLab + aseprite-mcp) for clean versions where needed
- **Music:** Original track covers, recreated in DefleMask (FamiTracker-compatible), in 2A03 stock (no VRC6 — that's Castlevania III)
- **Mapper reference:** UNROM (mapper 2) per the iNES header, though we don't emulate the mapper — we port the data

## Layout

```
Castlevania/
├── rom/              Original NES ROM (not in git)
├── docs/             Research, design specs, level data
├── tools/            ROM extraction scripts, palette dumper, asset converters
├── assets/           Game-ready assets
│   ├── sprites/      Sprite sheets
│   ├── tilesets/     Level tile sets
│   ├── music/        .ftm, .vgm, .nsf files
│   ├── sfx/          Sound effects
│   └── palettes/     NES palette dumps
├── src/              Game source code (GDScript/C#)
├── levels/           Level data
├── CLAUDE.md         Project-specific Claude instructions
└── README.md         This file
```

## Status

- [x] Research complete (see `docs/research-2026-06-05.md`)
- [x] Project folder initialized
- [ ] ROM extraction tools
- [ ] Stage 1 design spec
- [ ] Godot project bootstrap
- [ ] Stage 1 vertical slice
- [ ] All 6 stages

## Goals & non-goals

**Goals:**
- 1:1 faithful — same mechanics, same look, same feel as the original
- Cross-platform from the start (Win/Mac/Linux)
- AI-agent-driven development — agents write code, generate art, compose music

**Non-goals:**
- Multiplayer / online
- Modern graphics (HD, shaders, lighting) — period-faithful pixel art
- Monetization / distribution
- Copyright-clean for redistribution (single-player solo learning project)

## Credits

- Original game: Konami, 1986 (designed by Hitoshi Akamatsu, music by Kinuyo Yamashita + Satoe Terashima)
- This recreation: A learning project, not for distribution
