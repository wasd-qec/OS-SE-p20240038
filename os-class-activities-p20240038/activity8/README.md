# Class Activity 8 - Memory Management & Virtual Memory

- **Student Name:** Rith Chankolboth   **Student ID:** p20240038
- **Personalization:** a = 8, b = 3 → N = (10·8 + 3) mod 128 = 83
- **Programming Language Used:** Python

## Part 1A — Address translation (by hand)

Memory model:
- Page size: 16 bytes
- Logical address space: 8 pages (logical addresses 0 .. 127)
- Page table:
  - Page 0 → Frame 5
  - Page 1 → Frame 2
  - Page 2 → Frame 1
  - Page 3 → Invalid (Page Fault)
  - Page 4 → Frame 7
  - Page 5 → Invalid (Page Fault)
  - Page 6 → Frame 0
  - Page 7 → Frame 4

| Logical (LA) | page = LA/16 | offset = LA%16 | valid? | frame | physical = frame·16+offset |
|---|---|---|---|---|---|
| 20  | 1 | 4 | Yes | 2 | 36 |
| 100 | 6 | 4 | Yes | 0 | 4 |
| 48  | 3 | 0 | No  | - | Page fault: page not in memory |
| 16  | 1 | 0 | Yes | 2 | 32 |
| 127 | 7 | 15| Yes | 4 | 79 |
| N = 83 | 5 | 3 | No  | - | Page fault: page not in memory |

1. **Offset unchanged because:**
   Paging divides physical and logical memory into pages and page frames of the exact same size. The address translation process only maps the logical page number to a physical frame number, while the relative offset (position of the byte within that page) remains identical in both logical and physical views.
2. **Largest valid offset =** 15, **bits needed =** 4 (since $16 = 2^4$).
3. **(60 + a) =** 68 bytes:
   - Number of pages allocated: $\lceil 68 / 16 \rceil = 5$ pages.
   - Total space allocated: $5 \times 16 = 80$ bytes.
   - Internal fragmentation: $80 - 68 = 12$ bytes.

---

## Part 1B — TLB & Effective Access Time (by hand)

- **My page‑reference stream:** `2 2 4 2 7 2 4 2 7 2` (since $p = 8 \bmod 3 = 2$)
- **Prediction (expected hits):**
  Initially, the TLB is empty. Since the stream contains only 3 distinct pages (2, 4, 7), the first reference to page 2 (ref 1), page 4 (ref 3), and page 7 (ref 5) must miss the TLB. All remaining 7 references are to pages already resident in the TLB cache (with a size of 4 entries, so no evictions occur). Thus, we predict exactly 7 hits.

| Ref (page) | HIT / MISS | Page table read? | TLB contents after |
|------------|------------|------------------|--------------------|
| 2          | MISS       | Yes              | {2}                |
| 2          | HIT        | No               | {2}                |
| 4          | MISS       | Yes              | {2, 4}             |
| 2          | HIT        | No               | {2, 4}             |
| 7          | MISS       | Yes              | {2, 4, 7}          |
| 2          | HIT        | No               | {2, 4, 7}          |
| 4          | HIT        | No               | {2, 4, 7}          |
| 2          | HIT        | No               | {2, 4, 7}          |
| 7          | HIT        | No               | {2, 4, 7}          |
| 2          | HIT        | No               | {2, 4, 7}          |

**Measured hits: 7 / 10  →  hit ratio α = 0.7**

**Effective Access Time (EAT) Calculation:**
- $t_{mem} = (10 + 8) = 18$ ns
- $t_{tlb} = 1$ ns
- EAT Formula: $EAT = \alpha \cdot (t_{tlb} + t_{mem}) + (1 - \alpha) \cdot (t_{tlb} + 2 \cdot t_{mem})$

1. **EAT at measured $\alpha = 0.7$:**
   $EAT = 0.7 \times (1 + 18) + (1 - 0.7) \times (1 + 2 \times 18)$
   $EAT = 0.7 \times 19 + 0.3 \times 37 = 13.3 + 11.1 = 24.4$ ns
2. **EAT at $\alpha = 0.80$:**
   $EAT = 0.80 \times 19 + 0.20 \times 37 = 15.2 + 7.4 = 22.6$ ns
3. **EAT at $\alpha = 0.99$:**
   $EAT = 0.99 \times 19 + 0.01 \times 37 = 18.81 + 0.37 = 19.18$ ns
4. **EAT at no TLB:**
   $EAT = t_{tlb} + 2 \cdot t_{mem} = 1 + 36 = 37$ ns
5. **Why 99% beats no‑TLB by 48.16%:**
   Without a TLB, every logical memory access requires translating through the page table in memory (18 ns) and then accessing the actual data in memory (18 ns) plus TLB search overhead (1 ns), totaling 37 ns. With a 99% hit ratio, 99% of the accesses resolve instantly in the TLB cache (1 ns search) and proceed directly to memory access (18 ns), taking only 19 ns, reducing EAT by 48.16% and making it run almost twice as fast.

![EAT](screenshots/part1_eat.png)   ![TLB](screenshots/part1_tlb.png)

---

## Part 1C — Paging simulator verification

![Translation](screenshots/task1_translation.png)
- **Did the simulator match my 1A table?**
  Yes, the simulator output matches the manual table translations exactly for all six addresses, including the page faults for page 3 (address 48) and page 5 (address 83).

---

## Part 2A — Page replacement (by hand)

- **My reference string:** `1 0 1 2 0 3 0 4 2 3 0 3` (replaces first 7 with 8 mod 7 = 1)
- **Prediction (FIFO vs LRU):**
  Since the reference string has repeated accesses to recently used pages (like 1 and 0), I expect LRU's recency tracking to keep them resident. However, when we encounter cold pages or a capacity limit, LRU might suffer from premature eviction on a short string compared to FIFO, leading to a tie or LRU having slightly more page faults due to the small capacity (3 frames).

**FIFO** (evict the page resident longest)

| Ref | H/F | F1 | F2 | F3 | Evicted |
|-----|-----|----|----|----|---------|
| 1   | FAULT | 1 | _ | _ | - |
| 0   | FAULT | 1 | 0 | _ | - |
| 1   | HIT   | 1 | 0 | _ | - |
| 2   | FAULT | 1 | 0 | 2 | - |
| 0   | HIT   | 1 | 0 | 2 | - |
| 3   | FAULT | 3 | 0 | 2 | 1 |
| 0   | HIT   | 3 | 0 | 2 | - |
| 4   | FAULT | 3 | 4 | 2 | 0 |
| 2   | HIT   | 3 | 4 | 2 | - |
| 3   | HIT   | 3 | 4 | 2 | - |
| 0   | FAULT | 3 | 4 | 0 | 2 |
| 3   | HIT   | 3 | 4 | 0 | - |

**Total FIFO faults: 6**

**LRU** (evict the page unused for longest; hits also update recency)

| Ref | H/F | F1 | F2 | F3 | Evicted |
|-----|-----|----|----|----|---------|
| 1   | FAULT | 1 | _ | _ | - |
| 0   | FAULT | 1 | 0 | _ | - |
| 1   | HIT   | 1 | 0 | _ | - |
| 2   | FAULT | 1 | 0 | 2 | - |
| 0   | HIT   | 1 | 0 | 2 | - |
| 3   | FAULT | 3 | 0 | 2 | 1 |
| 0   | HIT   | 3 | 0 | 2 | - |
| 4   | FAULT | 3 | 0 | 4 | 2 |
| 2   | FAULT | 2 | 0 | 4 | 3 |
| 3   | FAULT | 2 | 3 | 4 | 0 |
| 0   | FAULT | 2 | 3 | 0 | 4 |
| 3   | HIT   | 2 | 3 | 0 | - |

**Total LRU faults: 8**

**Which faulted more, and did it match my prediction:**
LRU faulted more (8 faults) than FIFO (6 faults). This matched the prediction that LRU's recency tracking could lead to suboptimal evictions on a short, shifting reference stream with small frame capacity.

---

## Part 2B — Demand‑paging simulator verification

![FIFO](screenshots/task2_fifo.png)   ![LRU](screenshots/task2_lru.png)
- **Did the simulator's counts for my 2A string match my hand totals?**
  Yes, the simulator's trace matches my hand trace perfectly, with 6 faults for FIFO and 8 faults for LRU.

---

## Part 3 — Applied reasoning

1. **Why is paging free of external fragmentation, while contiguous allocation is not?**
   Contiguous allocation requires a process's address space to be loaded in a single contiguous block of physical memory. As processes are loaded and terminated, free memory gets broken into small, non-contiguous holes (external fragmentation) that may be too small for new processes even if the sum of all free space is sufficient. Paging avoids this entirely by dividing logical memory into fixed-size pages and physical memory into page frames of the exact same size. Since any logical page can be mapped to any free physical frame anywhere in memory, no contiguous block is required, and there is zero external fragmentation.
2. **Why does loading a page into an empty frame still count as a page fault?**
   A page fault occurs whenever the CPU accesses a logical page whose valid/invalid bit in the page table is set to invalid (meaning the page is not currently resident in physical RAM). Even if there are empty physical frames available, the data must still be loaded from secondary storage (disk) into one of those empty frames. The hardware trap that halts the process and transfers control to the operating system's page-fault handler is what defines a page fault, regardless of whether a page eviction is required.
3. **A program with a 99% TLB hit ratio runs much closer to ideal speed than one at 80%, even though both "usually hit." Using your Part 1B EAT numbers, explain why that last 1% matters so much.**
   Using my EAT values, no TLB costs 37 ns, 80% hit EAT is 22.6 ns, and 99% hit EAT is 19.18 ns (ideal is close to 19 ns). A TLB miss is extremely expensive because it requires an extra memory access (37 ns vs 19 ns, almost double). The transition from 99% hit ratio (1% miss rate) to 80% hit ratio (20% miss rate) represents a 20-fold increase in the number of expensive TLB misses. This disproportionate weight of the miss penalty is why high hit ratios are critical for performance.
4. **On your Part 2A string, why did LRU and FIFO differ (or tie)? Point to the specific reference where their behavior diverged.**
   LRU and FIFO diverged at Reference 8 (page 4). At Reference 7 (page 0), both algorithms had the same page set `{3, 0, 2}`. When page 4 was referenced (Reference 8), it caused a page fault. FIFO evicted page 0 (which was loaded at Reference 2, resident longest), leaving `{3, 4, 2}`. LRU, however, updated its recency of page 0 when it was hit at Reference 7, making page 2 the least recently used. Thus, LRU evicted page 2, leaving `{3, 0, 4}`. This divergence caused LRU to incur two more faults later when pages 2 and 3 were referenced.
5. **What is thrashing, and what would you observe if you re-ran Part 2B with only 1 frame for a working set that needs several pages? What happens to both the page-fault rate and the TLB hit ratio?**
   Thrashing occurs when a system spends more time page-faulting and swapping pages in and out of disk than executing actual instructions, usually because the allocated physical frames are fewer than the process's active working set. If we re-run Part 2B with only 1 frame, every reference to a different page will immediately cause a page fault (almost 100% page-fault rate) because the frame can only hold one page at a time. The TLB hit ratio will also plummet to near 0% because the TLB entries will constantly be overwritten and invalidated by the frequent page faults.
6. **Demand paging loads a page only when first referenced. Give one benefit and one risk of this versus loading the whole program up front.**
   One benefit is that it saves physical memory and I/O time because pages that are never executed (such as error handling routines or unused features) are never loaded into RAM, allowing more processes to run simultaneously. One risk is the initial performance latency (page-fault storms) during startup or phase changes, as the program repeatedly pauses to handle page faults and fetch data from slow secondary storage.
