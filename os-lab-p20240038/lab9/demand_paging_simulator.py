#!/usr/bin/env python3
"""demand_paging_simulator.py
Implements Lab 9 Part 2B demand‑paging simulator with FIFO and LRU.
Usage:
  python3 demand_paging_simulator.py -a FIFO "7 0 1 2 0 3 0 4 2 3 0 3"
  python3 demand_paging_simulator.py -a LRU "7 0 1 2 0 3 0 4 2 3 0 3"
If no algorithm is specified, FIFO is used by default.
The reference string can be provided as a quoted space‑separated list or via stdin.
The program prints per‑reference frame contents and the total fault count.
"""
import sys
import argparse

FRAMES = 3

def fifo(reference):
    frames = []
    faults = 0
    output_lines = []
    for i, page in enumerate(reference, 1):
        hit = page in frames
        if not hit:
            faults += 1
            if len(frames) < FRAMES:
                frames.append(page)
            else:
                # evict oldest (FIFO)
                frames.pop(0)
                frames.append(page)
        # record state after this reference
        output_lines.append(f"Ref {i}: page {page} | {'HIT' if hit else 'FAULT'} | frames: {frames}")
    return output_lines, faults

def lru(reference):
    frames = []
    recency = []  # most recent at end
    faults = 0
    output_lines = []
    for i, page in enumerate(reference, 1):
        if page in frames:
            # hit: update recency order
            recency.remove(page)
            recency.append(page)
            hit = True
        else:
            faults += 1
            hit = False
            if len(frames) < FRAMES:
                frames.append(page)
                recency.append(page)
            else:
                # evict least recently used (first in recency)
                evict = recency.pop(0)
                idx = frames.index(evict)
                frames[idx] = page
                recency.append(page)
        output_lines.append(f"Ref {i}: page {page} | {'HIT' if hit else 'FAULT'} | frames: {frames}")
    return output_lines, faults

def main():
    parser = argparse.ArgumentParser(description='Demand paging simulator (FIFO/LRU)')
    parser.add_argument('-a', '--algorithm', choices=['FIFO', 'LRU'], default='FIFO', help='Algorithm to use')
    parser.add_argument('reference', nargs='*', help='Reference string as space‑separated pages')
    args = parser.parse_args()

    if args.reference:
        ref_str = ' '.join(args.reference)
    else:
        ref_str = sys.stdin.read().strip()
    # split and convert to ints, ignore empty tokens
    reference = [int(x) for x in ref_str.split() if x]
    if not reference:
        print('No reference string provided.')
        sys.exit(1)

    if args.algorithm == 'FIFO':
        lines, faults = fifo(reference)
    else:
        lines, faults = lru(reference)

    for line in lines:
        print(line)
    print(f"Total page faults ({args.algorithm}): {faults}")

if __name__ == '__main__':
    main()
