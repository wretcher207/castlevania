#!/usr/bin/env python3
"""
Castlevania (1986, US cart PRG1) ROM asset extractor.

v1 scope: iNES header parse, NES 2C02 palette LUT, raw Level 1 graphics dump
as a tile sheet, raw Stage 1 level data dump. No sprite identification, no
tilemap interpretation -- those are v1.1/v2 work.

Usage:
    python tools/extract_rom.py <path-to-rom> [-o <output-dir>]

Outputs (default output dir: ./dumps/):
    header.json          -- parsed iNES header (mapper, PRG/CHR sizes, etc.)
    palette.json         -- full NES 2C02 64-color LUT as {index: [r,g,b]}
    tiles_level1.png     -- 256x256 tile sheet of Level 1 graphics ($04010-$07FFF)
    level1_data.bin      -- raw Stage 1 level data ($1001A-$10858)
    level1_data.hex      -- same as .bin but hex-encoded for human reading
    manifest.json        -- dump summary (sizes, offsets, sha256)

Notes:
    - Offsets are file offsets into the .nes (after the 16-byte iNES header).
    - "Level 1 Graphics" region from TCRF: https://datacrystal.tcrf.net/wiki/Castlevania:ROM_map
    - "Stage 1 Level Data" region from the same TCRF page.
    - All offsets are PRG-relative; the iNES header is skipped automatically.

Requires: Pillow (pip install pillow). If Pillow is not available, the PNG
output is skipped but everything else still works.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional


# ---------------------------------------------------------------------------
# iNES header
# ---------------------------------------------------------------------------

# PRG-ROM size of this cart (locked decision in Castlevania/CLAUDE.md).
EXPECTED_PRG_KB = 128
EXPECTED_MAPPER = 2  # UNROM
HEADER_SIZE = 16


@dataclass
class INesHeader:
    raw: bytes
    prg_banks: int          # in 16KB units
    chr_banks: int          # in 8KB units
    mapper: int
    mirroring: str          # "vertical" or "horizontal"
    has_battery: bool
    has_trainer: bool
    nes20: bool

    @property
    def prg_bytes(self) -> int:
        return self.prg_banks * 16 * 1024

    @property
    def chr_bytes(self) -> int:
        return self.chr_banks * 8 * 1024

    @property
    def prg_offset_in_file(self) -> int:
        n = HEADER_SIZE
        if self.has_trainer:
            n += 512
        return n

    def to_dict(self) -> dict:
        d = asdict(self)
        d.pop("raw", None)  # raw bytes are not JSON-serializable
        d["prg_bytes"] = self.prg_bytes
        d["chr_bytes"] = self.chr_bytes
        d["prg_offset_in_file"] = self.prg_offset_in_file
        d["raw_hex"] = self.raw.hex()
        return d


def parse_ines(data: bytes) -> INesHeader:
    if len(data) < HEADER_SIZE:
        raise ValueError(f"ROM too small ({len(data)} bytes); not a valid iNES file")
    if data[:4] != b"NES\x1A":
        raise ValueError(f"Bad iNES magic: {data[:4]!r} (expected b'NES\\x1a')")

    prg_banks = data[4]
    chr_banks = data[5]
    flags6 = data[6]
    flags7 = data[7]

    # iNES flags6 bit 0: 0 = horizontal, 1 = vertical.
    # Note: for mapper-controlled games (UNROM, MMC*, etc.) the actual
    # in-game mirroring is set by mapper code, not by this bit. For this
    # CV1 PRG1 cart, the header bit agrees with TCRF: "Mirroring Vertical".
    mirroring = "horizontal" if (flags6 & 0x01) == 0 else "vertical"
    has_battery = bool(flags6 & 0x02)
    has_trainer = bool(flags6 & 0x04)
    nes20 = (flags7 & 0x0C) == 0x08

    if nes20:
        # iNES 2.0: mapper is in flags6, flags7, and the high nibble of flags8
        mapper = (flags7 & 0xF0) | (flags6 >> 4)
    else:
        mapper = (flags7 & 0xF0) | (flags6 >> 4)

    return INesHeader(
        raw=bytes(data[:HEADER_SIZE]),
        prg_banks=prg_banks,
        chr_banks=chr_banks,
        mapper=mapper,
        mirroring=mirroring,
        has_battery=has_battery,
        has_trainer=has_trainer,
        nes20=nes20,
    )


# ---------------------------------------------------------------------------
# NES 2C02 palette LUT
# ---------------------------------------------------------------------------
# Standard NES 2C02 colors. The PPU exposes 64 entries; CV1 selects 16 of
# these for the active palettes (4 BG + 4 sprite, with shared universal bg).
# Source: https://www.nesdev.org/wiki/PPU_palettes

NES_2C02_PALETTE: list[list[int]] = [
    [0x54, 0x54, 0x54], [0x00, 0x1E, 0x74], [0x08, 0x10, 0x90], [0x30, 0x00, 0x88],
    [0x44, 0x00, 0x64], [0x5C, 0x00, 0x30], [0x54, 0x04, 0x00], [0x3C, 0x18, 0x00],
    [0x20, 0x2A, 0x00], [0x08, 0x3A, 0x00], [0x00, 0x40, 0x00], [0x00, 0x3C, 0x00],
    [0x00, 0x32, 0x3C], [0x00, 0x00, 0x00], [0x00, 0x00, 0x00], [0x00, 0x00, 0x00],
    [0x98, 0x96, 0x98], [0x08, 0x4C, 0xC4], [0x30, 0x32, 0xE4], [0x5C, 0x1E, 0xE4],
    [0x88, 0x14, 0xB0], [0xA0, 0x14, 0x64], [0x98, 0x22, 0x20], [0x78, 0x3C, 0x00],
    [0x54, 0x5A, 0x00], [0x28, 0x72, 0x00], [0x08, 0x7C, 0x00], [0x00, 0x76, 0x28],
    [0x00, 0x66, 0x78], [0x00, 0x00, 0x00], [0x00, 0x00, 0x00], [0x00, 0x00, 0x00],
    [0xEC, 0xEE, 0xEC], [0x4C, 0x9A, 0xEC], [0x78, 0x7C, 0xEC], [0xB0, 0x62, 0xEC],
    [0xE4, 0x54, 0xEC], [0xEC, 0x58, 0xB4], [0xEC, 0x6A, 0x64], [0xD4, 0x88, 0x20],
    [0xA0, 0xAA, 0x00], [0x74, 0xC4, 0x00], [0x4C, 0xD0, 0x20], [0x38, 0xCC, 0x6C],
    [0x38, 0xB4, 0xCC], [0x3C, 0x3C, 0x3C], [0x00, 0x00, 0x00], [0x00, 0x00, 0x00],
    [0xEC, 0xEE, 0xEC], [0xA8, 0xCC, 0xEC], [0xBC, 0xBC, 0xEC], [0xD4, 0xB2, 0xEC],
    [0xEC, 0xAE, 0xEC], [0xEC, 0xAE, 0xD4], [0xEC, 0xB4, 0xB0], [0xE4, 0xC4, 0x90],
    [0xCC, 0xD2, 0x78], [0xB4, 0xDE, 0x78], [0xA8, 0xE2, 0x90], [0x98, 0xE2, 0xB4],
    [0xA0, 0xD6, 0xE4], [0xA0, 0xA2, 0xA0], [0x00, 0x00, 0x00], [0x00, 0x00, 0x00],
]


def palette_to_json() -> dict:
    return {
        "chip": "2C02",
        "note": "Full 64-entry NES PPU palette LUT. CV1 selects 16 of these for the active BG+sprite palettes; see Castlevania/CLAUDE.md.",
        "entries": [
            {"index": i, "rgb": NES_2C02_PALETTE[i]} for i in range(64)
        ],
    }


# ---------------------------------------------------------------------------
# NES 2bpp tile decoder
# ---------------------------------------------------------------------------
# Each 8x8 tile is 16 bytes: 8 bytes of bitplane 0 (LSB), 8 bytes of
# bitplane 1 (MSB). Each pixel = (bitplane1 << 1) | bitplane0.
# 0 = universal background color (PPU $3F00).
# 1-3 = palette index offset within the active 4-color set.

def decode_tile_2bpp(tile_bytes: bytes, palette_index: int = 0) -> bytes:
    """Decode one 8x8 2bpp tile to 64 pixel indices (0..3)."""
    if len(tile_bytes) != 16:
        raise ValueError(f"tile must be 16 bytes, got {len(tile_bytes)}")
    out = bytearray(64)
    for y in range(8):
        lo = tile_bytes[y]
        hi = tile_bytes[y + 8]
        for x in range(8):
            bit_lo = (lo >> (7 - x)) & 1
            bit_hi = (hi >> (7 - x)) & 1
            out[y * 8 + x] = (bit_hi << 1) | bit_lo
    return bytes(out)


def make_tile_sheet(
    prg: bytes,
    start_offset: int,
    length: int,
    output_png: Path,
    palette: list[list[int]],
    tiles_per_row: int = 32,
    bg_index: int = 0,
) -> int:
    """Build a tile sheet PNG from a contiguous region of PRG.

    Returns the number of tiles written. Each tile is 8x8 pixels; the sheet
    is tiles_per_row tiles wide. Background pixels (index 0) use bg_index
    into the palette so the sheet renders nicely.

    Requires Pillow; raises ImportError if unavailable.
    """
    from PIL import Image  # local import so stdlib-only mode still works

    tile_count = length // 16
    if tile_count == 0:
        raise ValueError(f"region {start_offset:#x}..{start_offset+length:#x} has no tiles")

    rows = (tile_count + tiles_per_row - 1) // tiles_per_row
    img = Image.new("RGB", (tiles_per_row * 8, rows * 8), tuple(palette[bg_index]))
    px = img.load()

    for tile_idx in range(tile_count):
        src = start_offset + tile_idx * 16
        if src + 16 > len(prg):
            break
        decoded = decode_tile_2bpp(prg[src:src + 16])
        tx = (tile_idx % tiles_per_row) * 8
        ty = (tile_idx // tiles_per_row) * 8
        for py in range(8):
            for px_x in range(8):
                idx = decoded[py * 8 + px_x]
                # Map 2bpp index (0..3) into a palette slice.
                # We use a fixed slice of 4 palette entries per row of tiles
                # to give visual variety; this is a debug aid, not the final
                # in-game palette. Index 0 -> bg color.
                pal_idx = idx if idx > 0 else bg_index
                px[tx + px_x, ty + py] = tuple(palette[pal_idx % 64])

    img.save(output_png)
    return tile_count


# ---------------------------------------------------------------------------
# Manifest + driver
# ---------------------------------------------------------------------------

@dataclass
class DumpManifest:
    rom_path: str
    rom_sha256: str
    rom_size: int
    header: dict
    outputs: dict
    warnings: list[str]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def extract(rom_path: Path, output_dir: Path) -> DumpManifest:
    output_dir.mkdir(parents=True, exist_ok=True)
    rom_bytes = rom_path.read_bytes()
    rom_sha = hashlib.sha256(rom_bytes).hexdigest()

    header = parse_ines(rom_bytes)

    warnings: list[str] = []
    if header.prg_banks * 16 != EXPECTED_PRG_KB:
        warnings.append(
            f"PRG size is {header.prg_banks*16}KB; locked decision is {EXPECTED_PRG_KB}KB"
        )
    if header.mapper != EXPECTED_MAPPER:
        warnings.append(
            f"Mapper is {header.mapper}; locked decision is {EXPECTED_MAPPER} (UNROM)"
        )

    prg = rom_bytes[header.prg_offset_in_file:
                    header.prg_offset_in_file + header.prg_bytes]

    outputs: dict = {}

    # Header
    header_path = output_dir / "header.json"
    header_path.write_text(json.dumps(header.to_dict(), indent=2))
    outputs["header"] = str(header_path.relative_to(output_dir))

    # Palette
    palette_path = output_dir / "palette.json"
    palette_path.write_text(json.dumps(palette_to_json(), indent=2))
    outputs["palette"] = str(palette_path.relative_to(output_dir))

    # Level 1 graphics dump (file offset $04010..$07FFF; PRG-relative, so
    # within bank 1). The PRG view treats the whole 128KB contiguously.
    lvl1_gfx_offset = 0x04010
    lvl1_gfx_length = 0x07FFF - 0x04010 + 1
    if lvl1_gfx_offset + lvl1_gfx_length > len(prg):
        warnings.append("Level 1 graphics region extends past PRG; truncating")
        lvl1_gfx_length = len(prg) - lvl1_gfx_offset

    tile_png_path = output_dir / "tiles_level1.png"
    tile_count = 0
    try:
        tile_count = make_tile_sheet(
            prg=prg,
            start_offset=lvl1_gfx_offset,
            length=lvl1_gfx_length,
            output_png=tile_png_path,
            palette=NES_2C02_PALETTE,
        )
        outputs["tiles_level1"] = str(tile_png_path.relative_to(output_dir))
    except ImportError:
        warnings.append(
            "Pillow not installed; skipping PNG output. "
            "Install with: uv pip install --system pillow  (or)  pip install pillow"
        )

    # Stage 1 level data dump
    lvl1_data_offset = 0x1001A
    lvl1_data_length = 0x10858 - 0x1001A + 1
    if lvl1_data_offset + lvl1_data_length > len(prg):
        warnings.append("Stage 1 level data region extends past PRG; truncating")
        lvl1_data_length = max(0, len(prg) - lvl1_data_offset)

    if lvl1_data_length > 0:
        raw = prg[lvl1_data_offset:lvl1_data_offset + lvl1_data_length]
        bin_path = output_dir / "level1_data.bin"
        hex_path = output_dir / "level1_data.hex"
        bin_path.write_bytes(raw)
        hex_path.write_text(raw.hex())
        outputs["level1_data_bin"] = str(bin_path.relative_to(output_dir))
        outputs["level1_data_hex"] = str(hex_path.relative_to(output_dir))

    manifest = DumpManifest(
        rom_path=str(rom_path),
        rom_sha256=rom_sha,
        rom_size=len(rom_bytes),
        header=header.to_dict(),
        outputs=outputs,
        warnings=warnings,
    )

    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(asdict(manifest), indent=2))
    return manifest


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: Optional[list[str]] = None) -> int:
    p = argparse.ArgumentParser(
        description="Castlevania (1986) ROM asset extractor (v1)"
    )
    p.add_argument("rom", type=Path, help="path to the .nes ROM file")
    p.add_argument(
        "-o", "--output", type=Path, default=Path("dumps"),
        help="output directory (default: ./dumps)",
    )
    p.add_argument(
        "--strict", action="store_true",
        help="exit non-zero on any warning (mapper/PRG size mismatch)",
    )
    args = p.parse_args(argv)

    if not args.rom.exists():
        print(f"error: ROM not found: {args.rom}", file=sys.stderr)
        return 2

    try:
        manifest = extract(args.rom, args.output)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    print(f"OK  wrote {len(manifest.outputs)} files to {args.output}/")
    for name, path in manifest.outputs.items():
        print(f"    {name}: {path}")
    if manifest.warnings:
        print()
        print(f"warnings ({len(manifest.warnings)}):")
        for w in manifest.warnings:
            print(f"  ! {w}")
        if args.strict:
            return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
