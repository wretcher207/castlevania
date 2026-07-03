#!/usr/bin/env python3
"""
Extract Simon Belmont's sprite frames from the Castlevania ROM tile sheet.

Reads the Level 1 graphics region ($04010-$07FFF) from PRG-ROM,
decodes 8x8 tiles, and identifies tiles that match Simon's sprite
color profile (brown/orange tones, skin color, etc.).

Usage:
    python tools/find_simon_sprites.py <rom_path>
"""

import struct
import sys
from pathlib import Path

HEADER_SIZE = 16

# PRG offset for Level 1 graphics in the ROM file
LVL1_GFX_OFFSET = 0x04010
LVL1_GFX_LENGTH = 0x07FFF - 0x04010 + 1

# NES 2C02 palette (indices that would be Simon's colors in sprite palette)
# CV1 sprite palette for Simon typically uses these 2C02 indices:
# $0F = black (outline/transparent), $07 = dark brown, $16 = orange/brown, $27 = skin
# These are palette indices, not color indices within a tile (0-3).
# Within a tile, pixels are 0-3 mapping to palette entries.

# For finding Simon tiles, we look at the raw 2bpp pixel values (0-3).
# Simon tiles would have distinct patterns of non-zero pixels (not all bg).

def decode_tile(tile_bytes: bytes) -> list[list[int]]:
    """Decode one 8x8 2bpp tile to 64 pixel values (0-3)."""
    pixels = [[0]*8 for _ in range(8)]
    for y in range(8):
        lo = tile_bytes[y]
        hi = tile_bytes[y + 8]
        for x in range(8):
            bit_lo = (lo >> (7 - x)) & 1
            bit_hi = (hi >> (7 - x)) & 1
            pixels[y][x] = (bit_hi << 1) | bit_lo
    return pixels

def tile_nonzero_count(pixels: list[list[int]]) -> int:
    """Count non-background pixels in a tile."""
    return sum(1 for row in pixels for p in row if p != 0)

def tile_left_column_empty(pixels: list[list[int]]) -> bool:
    """Check if leftmost column is all background."""
    return all(pixels[y][0] == 0 for y in range(8))

def tile_right_column_empty(pixels: list[list[int]]) -> bool:
    """Check if rightmost column is all background."""
    return all(pixels[y][7] == 0 for y in range(8))

def tile_print(pixels: list[list[int]]) -> str:
    """Render tile as ASCII art."""
    chars = {0: '.', 1: '1', 2: '2', 3: '3'}
    return '\n'.join(''.join(chars[p] for p in row) for row in pixels)

def extract_tile(prg: bytes, tile_index: int) -> bytes:
    """Get raw 16-byte tile at offset from start of LVL1_GFX_OFFSET."""
    offset = tile_index * 16
    return prg[LVL1_GFX_OFFSET + offset:LVL1_GFX_OFFSET + offset + 16]

def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <rom_path>")
        sys.exit(1)

    rom_path = Path(sys.argv[1])
    rom_bytes = rom_path.read_bytes()

    # Skip iNES header
    if rom_bytes[:4] != b"NES\x1a":
        print("Error: not a valid iNES ROM")
        sys.exit(1)

    prg = rom_bytes[HEADER_SIZE:]

    # Check all tiles in the Level 1 graphics region
    total_tiles = LVL1_GFX_LENGTH // 16
    print(f"Total tiles in Level 1 graphics: {total_tiles}")
    print()

    # Simon's sprite is 16x32 = 4 tiles arranged 2x2.
    # In 8x16 sprite mode, tiles come in pairs (top/bottom).
    # Simon's tiles would typically have:
    # - Non-zero pixels concentrated in center
    # - Characteristic 16x32 shape
    # - Left/right edges of pair-tiles need to align

    # Print tile statistics first
    print("Tile density overview (sample of first 256 tiles):")
    for ti in range(min(256, total_tiles)):
        raw = extract_tile(prg, ti)
        pixels = decode_tile(raw)
        nz = tile_nonzero_count(pixels)
        if nz > 10:  # Only show tiles with significant content
            print(f"  Tile {ti:3d} (${ti:02X}): {nz} non-zero pixels")

    print()
    print("--- Looking for humanoid-shaped tiles (16-40 non-zero pixels, not solid) ---")
    candidates = []
    for ti in range(total_tiles):
        raw = extract_tile(prg, ti)
        pixels = decode_tile(raw)
        nz = tile_nonzero_count(pixels)
        # Simon tiles: typically 20-45 non-zero px, not full block
        if 15 <= nz <= 50:
            left_empty = tile_left_column_empty(pixels)
            right_empty = tile_right_column_empty(pixels)
            candidates.append((ti, nz, left_empty, right_empty))

    # Group candidates by whether they have empty left/right borders
    print(f"\nCandidates with empty LEFT border (possible right-half tiles):")
    for ti, nz, le, re in candidates:
        if le and not re:
            print(f"  Tile {ti:3d} (${ti:02X}): non-zero={nz}")
            print(f"  " + tile_print(decode_tile(extract_tile(prg, ti))).replace('\n', '\n  '))
            print()

    print(f"\nCandidates with empty RIGHT border (possible left-half tiles):")
    for ti, nz, le, re in candidates:
        if re and not le:
            print(f"  Tile {ti:3d} (${ti:02X}): non-zero={nz}")
            print(f"  " + tile_print(decode_tile(extract_tile(prg, ti))).replace('\n', '\n  '))
            print()

    # Also dump a few interesting tile ranges as ASCII art
    print("\n--- Dump of tiles $60-$6F (often character sprite region) ---")
    for ti in range(0x60, min(0x70, total_tiles)):
        raw = extract_tile(prg, ti)
        pixels = decode_tile(raw)
        nz = tile_nonzero_count(pixels)
        print(f"Tile {ti:3d} (${ti:02X}): {nz} non-zero")
        print(tile_print(pixels))
        print()

if __name__ == "__main__":
    main()
