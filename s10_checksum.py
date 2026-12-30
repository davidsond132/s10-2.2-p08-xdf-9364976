#!/usr/bin/env python3
"""Checksum tool for the 1998 Chevy S10 2.2L P08 PCM (OSID 9364976).

Algorithm per Universal Patcher L4-98.xml + source (PatcherFunctions.cs):
  CSMethod enum: 2 = crc32, 3 = Bytesum.
  Trailing '@' in a block end = relative to end of file:
      End = file_length - N - 1        (PcmFile.cs ParseSegmentAddresses)
  CS1 (stored, 2 bytes BE at 0x8004, method 3 Bytesum, complement 0, no swap):
      blocks 0-3fff, 8010-4@  =>  [0x0000-0x3FFF] + [0x8010-0x7FFFB]
      sum of all bytes & 0xFFFF.  (Checksum word itself is outside the blocks;
      0x8000-0x800F header is excluded. Final 4 bytes A5 5A A5 A5 excluded.)
  CS2 (NOT stored; CS2Address empty, CVN=2 so this is the CVN, method 2 crc32):
      blocks 0-3fff, 8000-0@  =>  [0x0000-0x3FFF] + [0x8000-0x7FFFF]
      standard CRC-32 (poly 0xEDB88320, init/xorout 0xFFFFFFFF) = zlib.crc32.

Usage:
  s10_checksum.py verify <bin>          # report stored vs calculated, no writes
  s10_checksum.py fix <copy-of-bin>     # rewrite CS1 word in that file (a COPY!)
  s10_checksum.py selftest <bin>        # in-memory 1-byte edit proof, no writes
"""
import sys, zlib, hashlib

CS1_ADDR = 0x8004

def cs1(data: bytes) -> int:
    return (sum(data[0x0000:0x4000]) + sum(data[0x8010:len(data) - 4])) & 0xFFFF

def cs2_cvn(data: bytes) -> int:
    return zlib.crc32(data[0x0000:0x4000] + data[0x8000:]) & 0xFFFFFFFF

def stored(data: bytes) -> int:
    return int.from_bytes(data[CS1_ADDR:CS1_ADDR + 2], "big")

def report(data: bytes, label: str) -> bool:
    s, c = stored(data), cs1(data)
    ok = s == c
    print(f"{label}: size={len(data)} sha256={hashlib.sha256(data).hexdigest()}")
    print(f"  CS1 stored @0x8004 = 0x{s:04x}   calculated Bytesum = 0x{c:04x}   {'[OK]' if ok else '[MISMATCH]'}")
    print(f"  CS2/CVN crc32 (not stored) = 0x{cs2_cvn(data):08x}")
    return ok

def main(argv):
    if len(argv) != 3 or argv[1] not in ("verify", "fix", "selftest"):
        print(__doc__); return 2
    mode, path = argv[1], argv[2]
    data = open(path, "rb").read()
    if len(data) != 524288:
        print(f"WARNING: expected 524288 bytes, got {len(data)} (block math assumes this layout)")
    if mode == "verify":
        return 0 if report(data, path) else 1
    if mode == "selftest":
        report(data, "stock (in memory)")
        edited = bytearray(data)
        addr = 0x9B95  # first main-VE data byte, example only
        old = edited[addr]; edited[addr] = (old + 1) & 0xFF
        print(f"  example edit: byte @0x{addr:05x} 0x{old:02x} -> 0x{edited[addr]:02x} (+1)")
        print(f"  CS1 before fix: stored 0x{stored(edited):04x} vs calc 0x{cs1(edited):04x}")
        edited[CS1_ADDR:CS1_ADDR + 2] = cs1(edited).to_bytes(2, "big")
        ok = report(bytes(edited), "edited copy (in memory, after fix)")
        print("  NOTE: any byte change inside CS1 blocks changes CS1 by the same delta (mod 0x10000).")
        print("  Bytes in 0x4000-0x800F (EEPROM/header) and last 4 bytes do NOT affect CS1,")
        print("  but DO affect CS2/CVN crc32 (except 0x4000-0x7FFF, in neither).")
        return 0 if ok else 1
    # fix mode
    print("WARNING: fix rewrites the checksum word in this file in place.")
    print("Only run it on an edited COPY - never on your untouched stock backup.")
    before = stored(data)
    fixed = bytearray(data)
    fixed[CS1_ADDR:CS1_ADDR + 2] = cs1(data).to_bytes(2, "big")
    with open(path, "wb") as f:
        f.write(fixed)
    print(f"CS1 @0x8004: 0x{before:04x} -> 0x{cs1(data):04x} [Fixed] in {path}")
    return 0 if report(bytes(fixed), path) else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv))
