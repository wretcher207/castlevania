#!/usr/bin/env python3
"""
Extract Simon's sprite tile indices from PoseTableA using the
data pointer tables in the Castlevania ROM.

The pipeline:
  PoseTableA[$idx] → pose_value
  pose_value → _DataPointerTable_0FBE[pose_value] → pointer to sprite def
  Sprite def → raw OAM-like data containing tile indices

Usage:
    python tools/extract_simon_frames.py <rom_path>
"""

import sys
from pathlib import Path

HEADER_SIZE = 16
PRG_BANK_SIZE = 0x4000  # 16KB per bank

def read_rom(rom_path: Path) -> bytes:
    data = rom_path.read_bytes()
    if data[:4] != b"NES\x1a":
        raise ValueError("Not a valid iNES ROM")
    return data

def prg_addr_to_file_offset(addr: int, prg_offset: int) -> int:
    """
    Convert a 6502 CPU address to file offset in PRG-ROM.
    UNROM has 16KB switchable banks at $8000-$BFFF and fixed bank at $C000-$FFFF.
    
    For addresses $8000-$BFFF: in the first 16KB PRG bank.
    For addresses $C000-$FFFF: in the last 16KB PRG bank.
    
    But our addresses are all in $8xxx-$9xxx range, which are in the first bank.
    """
    if 0x8000 <= addr <= 0xBFFF:
        return prg_offset + (addr - 0x8000)
    elif 0xC000 <= addr <= 0xFFFF:
        return prg_offset + 0x4000 + (addr - 0xC000)
    else:
        raise ValueError(f"Address ${addr:04X} not in PRG range")

def main():
    rom_path = Path(sys.argv[1])
    rom = read_rom(rom_path)
    
    # iNES header parsing
    prg_banks = rom[4]
    prg_size = prg_banks * 16 * 1024
    prg_offset = HEADER_SIZE
    prg = rom[prg_offset:prg_offset + prg_size]
    
    # Step 1: Read PoseTableA entries (3 bytes each)
    # PoseTableA starts at CPU address $F23C (pointer at $F238)
    pose_table_addr = 0xF23C
    pose_table_offset = prg_addr_to_file_offset(pose_table_addr, prg_offset)
    
    poses = []
    offset = pose_table_offset
    while True:
        b1 = prg[offset - prg_offset]  # frame count before change
        b2 = prg[offset + 1 - prg_offset]  # pose index
        b3 = prg[offset + 2 - prg_offset]  # duration
        
        # Check if we've hit the end (next table starts at $F33C)
        if offset >= 0xF33C:
            break
            
        poses.append({
            'frame_count': b1,
            'pose_index': b2,
            'duration': b3,
            'offset': offset,
        })
        offset += 3
    
    print("=== PoseTableA entries (walk cycle) ===")
    for i, p in enumerate(poses):
        print(f"  [{i:2d}] frame_ct={p['frame_count']}, pose=${p['pose_index']:02X}, dur={p['duration']}")

    # Step 2: Read _DataPointerTable_0FBE
    # This table at CPU $8FBE maps pose_index → sprite def pointer
    data_table_addr = 0x8FBE
    data_table_file_off = prg_addr_to_file_offset(data_table_addr, prg_offset)
    
    print("\n=== Sprite definition pointers for walk cycle poses ===")
    for i, p in enumerate(poses):
        pose_idx = p['pose_index']
        entry_offset = data_table_file_off + (pose_idx * 2) - prg_offset
        lo = prg[entry_offset]
        hi = prg[entry_offset + 1]
        ptr = (hi << 8) | lo
        print(f"  Pose ${pose_idx:02X} → pointer ${ptr:04X}")

    # Step 3: Parse sprite definitions for each unique pose
    # Sprite def format (from _func_00D6):
    #   Byte 0: count of sprite entries / flags
    #   Then for each sprite:
    #     Various offset/data/tile bytes depending on encoding
    #
    # Actually looking at the code more carefully:
    #   Byte 0: count/control byte ($03)
    #   Then entries of varying length read by _func_00D6
    # 
    # At $80F7: sta $0201,x  -- stores the tile index from ($08),y
    # The tile index is read from the sprite definition data
    
    print("\n=== Extracting tile indices from sprite definitions ===")
    
    seen_poses = set()
    for p in poses:
        pose_idx = p['pose_index']
        if pose_idx in seen_poses:
            continue
        seen_poses.add(pose_idx)
        
        # Get pointer
        entry_offset = data_table_file_off + (pose_idx * 2) - prg_offset
        lo = prg[entry_offset]
        hi = prg[entry_offset + 1]
        ptr = (hi << 8) | lo
        
        if ptr < 0x8000 or ptr >= 0x10000:
            print(f"  Pose ${pose_idx:02X}: invalid pointer ${ptr:04X}")
            continue
        
        # Get file offset of sprite definition
        def_offset = prg_addr_to_file_offset(ptr, prg_offset) - prg_offset
        
        # Read first byte (count/control)
        count_byte = prg[def_offset]
        print(f"\n  Pose ${pose_idx:02X} (def at ${ptr:04X}, count_byte=${count_byte:02X}):")
        
        # Try to decode the sprite data.
        # From the code analysis:
        # At $80E1-$80E3: if byte >= 0x80, it's a special control byte
        # At $80F7-$80F9: tile index is stored to OAM $0201
        # The format seems to be variable-length entries
        
        # Let me look at _loc_00C2 which stores to OAM:
        # $80C5: sta $0200,x  -- Y position (calculated)
        # $80C8-$80CA: lda ($08),y; sta $0201,x  -- TILE INDEX
        # 
        # So tile indices are the bytes right after Y offset calculations.
        # Let me decode by following the state machine.
        
        pos = def_offset + 1  # skip count byte
        entry_count = 0
        tile_indices = []
        
        while entry_count < count_byte and pos < len(prg):
            b = prg[pos]
            
            if b >= 0x80:
                # Special control byte
                if b == 0x80:
                    # _loc_0141: end of entries for this group
                    pos += 1
                    break
                elif b == 0x81:
                    # _loc_0135
                    pos += 2  # skip control + next byte
                    continue
                else:
                    # b >= 0x80 but not 0x80/0x81: carry set for Y offset
                    # At $80EE-$80F0: sec; ror; bcs → goes to _loc_00C2
                    # Then tile at pos+1
                    if pos + 1 < len(prg):
                        tile_indices.append(prg[pos + 1])
                    pos += 2
                    entry_count += 1
            elif b & 0x80:
                # High bit set (but we already checked >= 0x80 above, so redundant)
                pos += 1
            else:
                # Regular entry: byte is Y offset delta
                # Following code at $80F2-$80FC:
                # lda ($08),y  → tile index at next position
                if pos + 2 < len(prg):
                    # The tile index is at pos+1 (after the Y offset)
                    tile_indices.append(prg[pos + 1])
                pos += 2
                entry_count += 1
                
                # Check if next byte is attribute byte (at $8101-$8107)
                # If $00 != 0, skip the attribute byte
                # Actually this depends on $00, $4B values - hard to decode statically
        
        print(f"    Tile indices: {[f'${t:02X}' for t in tile_indices]}")

if __name__ == "__main__":
    main()
