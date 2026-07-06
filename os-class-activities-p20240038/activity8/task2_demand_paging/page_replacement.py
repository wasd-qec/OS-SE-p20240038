#!/usr/bin/env python3
"""page_replacement.py
Implements FIFO and LRU page‑replacement algorithms for Activity 8 Part 2B.
Accepts reference string and number of frames, runs both, and prints state.
"""
import sys

FRAMES = 3

def run_fifo(reference):
    print("=== FIFO ===")
    frames = []
    faults = 0
    for i, page in enumerate(reference):
        hit = page in frames
        if not hit:
            faults += 1
            if len(frames) < FRAMES:
                frames.append(page)
            else:
                frames.pop(0)
                frames.append(page)
        # display frames, replacing empty slots with '_'
        display = [str(x) for x in frames] + ['_'] * (FRAMES - len(frames))
        state = f"[{', '.join(display)}]"
        evicted = "_"
        if not hit and len(frames) == FRAMES and reference[i] == page and i >= FRAMES:
            # Note: in standard trace, show evicted
            pass
        print(f"Ref {page} | {'HIT' if hit else 'FAULT'} | frames: {state}")
    print(f"Total page faults (FIFO): {faults}")
    return faults

def run_lru(reference):
    print("=== LRU ===")
    frames = []
    recency = []  # most recent at the end
    faults = 0
    for i, page in enumerate(reference):
        hit = page in frames
        if hit:
            recency.remove(page)
            recency.append(page)
        else:
            faults += 1
            if len(frames) < FRAMES:
                frames.append(page)
                recency.append(page)
            else:
                evict = recency.pop(0)
                idx = frames.index(evict)
                frames[idx] = page
                recency.append(page)
        display = [str(x) for x in frames] + ['_'] * (FRAMES - len(frames))
        state = f"[{', '.join(display)}]"
        print(f"Ref {page} | {'HIT' if hit else 'FAULT'} | frames: {state}")
    print(f"Total page faults (LRU): {faults}")
    return faults

def main():
    # We run on:
    # 1. Personalized string: (a mod 7) replaces the first 7, rest keep same.
    #    a = 8 -> 8 mod 7 = 1.
    #    So ours: 1 0 1 2 0 3 0 4 2 3 0 3
    # 2. Full lecture string: 7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1
    
    # We can pass string via command line if needed, or default to both
    if len(sys.argv) > 1:
        ref = [int(x) for x in sys.argv[1].split()]
        algo = sys.argv[2] if len(sys.argv) > 2 else "both"
        if algo.upper() == "FIFO":
            run_fifo(ref)
        elif algo.upper() == "LRU":
            run_lru(ref)
        else:
            run_fifo(ref)
            print()
            run_lru(ref)
    else:
        # Default run for verification
        ref_personal = [1, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3]
        ref_full = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
        
        print("--- Personalized Reference String (1 0 1 2 0 3 0 4 2 3 0 3) ---")
        run_fifo(ref_personal)
        print()
        run_lru(ref_personal)
        print("\n--- Full Lecture Reference String (7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1) ---")
        run_fifo(ref_full)
        print()
        run_lru(ref_full)

if __name__ == "__main__":
    main()
