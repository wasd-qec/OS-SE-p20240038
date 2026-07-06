# OS Lab 9 Submission - The Quantum Vault Deadlock

| | |
|---|---|
| **Student Name** | Rith Chankolboth |
| **Student ID** | p20240038 |
| **Linux Username** | se-rith-chankolboth |
| **Partner Username** | se-thai-monika |
| **My Role:** | Player A |

---

## Required Working Files Outside the Repo

Confirm these files and folders existed while you ran the lab:

- [x] `~/bin/sync_up`
- [x] `~/bin/sync_down`
- [x] `~/bin/sync_timeout`
- [x] `~/bin/teardown`
- [x] `~/bin/cross_sync_alpha`
- [x] `~/os-lab-deadlock/README.md`
- [x] `~/os-lab-deadlock/vault_alpha/README.txt`
- [x] `~/os-lab-deadlock/vault_alpha/vault.lock`
- [x] `~/os-lab-deadlock/vault_beta/README.txt`
- [x] `~/os-lab-deadlock/vault_beta/vault.lock`
- [x] `~/os-lab-deadlock/public_dr_alpha/vault.lock`

---

## Task Output Files

Make sure all of the following files are present in your `lab9/` folder:

- [x] `task1_vaults.txt`
- [x] `task2_sync_scripts.txt`
- [x] `task3_local_deadlock.txt`
- [x] `task4_cross_deadlock.txt`
- [x] `task5_ordering_patch.txt`
- [x] `task6_timeout_recovery.txt`
- [x] `task7_teardown.txt`
- [x] `scripts/sync_up`
- [x] `scripts/sync_down`
- [x] `scripts/sync_timeout`
- [x] `scripts/teardown`
- [x] `scripts/cross_sync_alpha`

---

## Screenshots

Insert your screenshots below.

### Screenshot 1 - Level 1: Vault Workspace Setup
Show `vault_alpha`, `vault_beta`, and their `vault.lock` files.

![vault setup](images/level1_vaults.png)

---

### Screenshot 2 - Level 3: Local Deadlock
Show frozen `sync_up` and `sync_down` terminals or process evidence.

![local deadlock](images/level3_local_deadlock.png)

---

### Screenshot 3 - Level 4: Site-to-Site Deadlock
Show partner cross-site scripts frozen in circular wait.

![cross deadlock](images/level4_cross_deadlock.png)

---

### Screenshot 4 - Level 5: Global Resource Ordering Patch
Show ordered locking completing without deadlock.

![ordering patch](images/level5_ordering_patch.png)

---

### Screenshot 5 - Level 6: Timeout Recovery
Show the timeout error and nonzero exit status.

![timeout recovery](images/level6_timeout_recovery.png)

---

### Screenshot 6 - Level 7: Cleanup and Reset
Show the process check and final working tree.

![cleanup reset](images/level7_teardown.png)

---

## Deadlock Observation Table

| Level | Script A Held | Script A Waited For | Script B Held | Script B Waited For | Result |
|:----:|---------------|---------------------|---------------|---------------------|--------|
| 3 | Vault Alpha | Vault Beta | Vault Beta | Vault Alpha | Deadlock (circular wait freeze) |
| 4 | local Alpha | partner Beta | local Beta | partner Alpha | Deadlock (circular wait freeze) |
| 5 | local Alpha | partner Beta | partner Alpha | local Beta | No Deadlock (completed successfully) |

---

## Answers to Lab Questions

1. **What does each `vault.lock` file represent in this lab?**
   Each `vault.lock` file represents a shared resource (Vault Alpha or Vault Beta) that requires exclusive access by synchronization processes to prevent race conditions or data corruption.
2. **Why does `flock` require every script to lock the same shared file to coordinate correctly?**
   Because `flock` uses advisory file locking. It relies on the operating system to coordinate locks on the same underlying file descriptor or path. If scripts lock different files, they are locking independent resources, meaning they cannot coordinate or block each other, defeating the purpose of mutual exclusion.
3. **In the local deadlock, which resource did `sync_up` hold, and which resource did it wait for?**
   `sync_up` held the Vault Alpha lock (`vault_alpha/vault.lock`) and waited for the Vault Beta lock (`vault_beta/vault.lock`).
4. **In the local deadlock, which resource did `sync_down` hold, and which resource did it wait for?**
   `sync_down` held the Vault Beta lock (`vault_beta/vault.lock`) and waited for the Vault Alpha lock (`vault_alpha/vault.lock`).
5. **Which four deadlock conditions were present in Level 3?**
   - **Mutual Exclusion**: Only one process can hold a vault's lock file at a time.
   - **Hold and Wait**: `sync_up` holds Alpha and waits for Beta; `sync_down` holds Beta and waits for Alpha.
   - **No Preemption**: Neither script can forcibly take the lock from the other script; they must wait for it to be released.
   - **Circular Wait**: `sync_up` waits for `sync_down`'s lock, while `sync_down` waits for `sync_up`'s lock, forming a closed loop of dependencies.
6. **How does the global Alpha-before-Beta ordering rule break circular wait?**
   By forcing all scripts to acquire locks in the exact same global order (Alpha then Beta). If `sync_up` locks Alpha first, `sync_down` cannot acquire Alpha, so it blocks before it can even try to lock Beta. Thus, circular wait is broken because no process can hold Beta while waiting for Alpha.
7. **Why is `flock -w` useful for recovery even though it does not prevent every deadlock?**
   Because it sets a timeout on lock acquisition. If a deadlock occurs, a process waiting for a lock will time out, release any locks it currently holds, and exit with an error. This breaks the circular wait by preemptively yielding its resources, allowing other blocked processes to acquire them and recover.
8. **Why should you check for stuck processes before finishing a deadlock lab?**
   Because processes stuck in a deadlock loop or circular wait will run in the background forever (or until system shutdown), wasting CPU/memory resources and keeping lock files permanently locked, which blocks any future runs or other users on the shared server.

---

## Reflection

This lab taught me how lock files represent shared OS resources and how advisory locking via `flock` enforces mutual exclusion between concurrent scripts. I observed firsthand how circular wait causes local and site-to-site deadlocks, and how applying global resource ordering (Alpha-before-Beta) breaks the circular dependency to prevent deadlocks entirely. I also learned that timeout-based lock acquisition (`flock -w`) is an effective recovery mechanism to prevent jobs from hanging indefinitely when deadlock conditions occur.
