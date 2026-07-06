#!/usr/bin/env python3
"""paging_translation.py
Implements Part 1C paging‑translation simulator.
Usage:
  python3 paging_translation.py [address ...]
If no addresses are given, the script reads from stdin, one address per line.
It prints translation results or a page‑fault message for invalid pages.
"""
import sys

PAGE_SIZE = 16
# Page table with valid entries only (pages 0‑7). Pages 3 and 5 are invalid.
PAGE_TABLE = {
    0: 5,
    1: 2,
    2: 1,
    4: 7,
    6: 0,
    7: 4,
}

def translate(la: int) -> str:
    page = la // PAGE_SIZE
    offset = la % PAGE_SIZE
    if page in PAGE_TABLE:
        frame = PAGE_TABLE[page]
        physical = frame * PAGE_SIZE + offset
        return f"Logical {la} -> page {page}, offset {offset} -> frame {frame} -> physical {physical}"
    else:
        return f"Logical {la} -> page {page} - Page fault: page not in memory"

def main():
    if len(sys.argv) > 1:
        addrs = [int(arg) for arg in sys.argv[1:]]
    else:
        addrs = [int(line.strip()) for line in sys.stdin if line.strip()]
    for la in addrs:
        print(translate(la))

if __name__ == "__main__":
    main()
