# Final Report — Blockchain Demo Using Linked Lists

**Course:** CS455-A — Data Structures & Algorithms
**Institution:** San Francisco Bay University
**Students:** Emirlan Turgunbaev and Amina Kaiyrbek
**Submission:** November 2026

---

## 1. Problem Statement

Blockchain is usually explained with abstract words, which makes it hard for
students to see the data structures underneath. Real blockchain systems are
also far too large for a classroom. Our project builds a small Python program
that makes the core idea visible: blocks connected like a **linked list**,
where each block's **hash** depends on its own contents and on the block
before it. When a block's data is changed, validation shows where the chain
breaks.

## 2. Objectives

From our proposal, the project aims to:

1. Implement a `Block` that stores data, a timestamp, a hash, the previous
   hash, and a pointer to the previous block.
2. Build a blockchain as a linked list that starts with a genesis block.
3. Provide a menu to add blocks, display the chain and validate it.
4. Implement a validation algorithm that traverses the blocks and checks
   their hashes and links.
5. Test normal use and edge cases: empty input, a one-block chain and altered
   block data.

All five objectives are met (see Section 9).

## 3. Overall Design

The program has two source files:

| File | Responsibility |
|---|---|
| `blockchain.py` | Data structure and algorithms (`Block`, `Blockchain`) |
| `main.py` | Console menu, input checking, printing |

Keeping the menu separate from the data structure makes the core logic easy
to test. The menu functions accept `input_func` and `output_func` arguments,
so tests can simulate a user typing.

Only the Python standard library is used: `hashlib` (SHA-256), `json`
(serializing block fields), `datetime` (timestamps) and `unittest` (tests).

## 4. Singly Linked List Architecture

The chain is a **singly linked list whose links point backwards**:

```
 [Block 0: GENESIS] <--previous-- [Block 1] <--previous-- [Block 2] <--previous-- [Block 3]
   previous = None                                                                  ^
                                                                               head (latest)
```

- Each block has exactly **one** pointer, `previous`, to its predecessor.
- The `Blockchain` object stores only `genesis` (first block) and `head`
  (latest block), plus a `size` counter.
- **Adding** a block links the new block to the current `head` and then moves
  `head` to the new block. No other block changes.
- **Traversal** starts at `head` and follows `previous` until it reaches
  `None` (the genesis block).

The blocks are **not** stored in a Python list. A temporary list is created
only inside `get_blocks_oldest_first()` so the chain can be printed from
genesis to latest, which is easier for people to read.

There are two different links between neighbouring blocks, and we keep them
clearly separate:

| Link | Type | Purpose |
|---|---|---|
| `previous` | Python object reference | lets us **traverse** the list |
| `previous_hash` | 64-character SHA-256 string | lets us **check integrity** |

## 5. The `Block` and `Blockchain` Classes

### `Block`

| Field | Meaning |
|---|---|
| `data` | the text stored in the block (e.g. `"Quiz 2 grade: 85"`) |
| `timestamp` | creation time, e.g. `2026-11-20 10:27:04.962941` |
| `previous` | reference to the predecessor `Block` (`None` for genesis) |
| `previous_hash` | the predecessor's `hash`; for genesis, 64 zeros |
| `hash` | this block's SHA-256 hash |

Method: `calculate_hash()` — recomputes the SHA-256 hash from the current
fields.

### `Blockchain`

| Member | Purpose |
|---|---|
| `genesis`, `head`, `size` | first block, latest block, block count |
| `add_block(data)` | validates input, creates and links a new block |
| `format_chain()` / `display_chain()` | builds / prints the readable chain |
| `validate_chain()` | traverses and checks every block; returns `(is_valid, messages)` |
| `get_blocks_oldest_first()`, `get_block(i)` | helpers for display and the demo |
| `tamper_with_block(i, data)` | **demo only**: changes data without rehashing |
| `reset()` | starts again with a fresh genesis block |

## 6. SHA-256 Hashing

A hash function turns any input into a fixed-size "fingerprint". SHA-256
always produces 256 bits, shown as 64 hexadecimal characters. Changing even
one character of the input gives a completely different hash.

Each block's hash is computed from three fields: `data`, `timestamp` and
`previous_hash`. To make the input **unambiguous and deterministic**, the
fields are first turned into JSON with sorted keys and fixed separators:

```python
text = json.dumps({"data": ..., "timestamp": ..., "previous_hash": ...},
                  sort_keys=True, separators=(",", ":"))
hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
```

Because `previous_hash` is part of the input, every block's hash depends on
the block before it. The genesis block has no predecessor, so its
`previous_hash` is a documented sentinel: `"0" * 64`.

## 7. Chain Validation Algorithm

`validate_chain()` works in two passes over the linked list.

**Pass 1 — structure check.** Walk from `head` along `previous`, counting
blocks and remembering each visited block in a set. If a block is seen twice,
there is a **cycle**; if a reference is not a `Block`, the reference is
**invalid**. Either case stops immediately with a clear message, so the
program never loops forever.

**Pass 2 — block checks.** Walk again from `head` to genesis. For each block:

1. **Hash check:** `block.hash == block.calculate_hash()`. Detects changed
   data, timestamp or stored hash.
2. **Link check:** `block.previous_hash == block.previous.hash`. Detects a
   broken or altered `previous_hash`.
3. **Genesis check:** the walk must end at the original genesis block, which
   must have `previous = None` and the 64-zero sentinel. Because the list is
   singly linked and the walk stops at the first `None`, exactly one genesis
   block can be reachable.

It also compares the number of blocks found with `size`, which detects blocks
that were cut off by a broken reference.

Every block produces a line such as `[OK]   Block #3` or
`[FAIL] Block #2: stored hash does not match recalculated hash ...`, followed
by a final `RESULT: VALID` or `RESULT: INVALID` line.

Pseudocode:

```
validate(chain):
    if chain.head is None: return INVALID ("empty")
    count, problem = walk from head, using a visited set
    if problem: return INVALID (cycle / bad reference)
    index = count - 1
    for block from head back to genesis:
        if block.hash != recompute(block):         report data/hash changed
        if block.previous is None:
            if block is not original genesis:       report
            if block.previous_hash != 64 zeros:     report
        else if block.previous_hash != block.previous.hash:
                                                    report broken link
        index = index - 1
    return VALID if nothing reported, else INVALID
```

### What validation can and cannot detect

If someone changes only a block's data (what our demo does), the hash check
fails for that block. If they also recompute that block's hash, the **next**
block's `previous_hash` no longer matches, so the link check fails (we test
this). However, if an attacker on the same computer recomputes **every**
hash after the change, the chain becomes internally consistent again and our
program **cannot** detect it. Real systems handle this with many independent
copies of the chain and consensus, or with a trusted checkpoint. Our project
deliberately leaves those out, as stated in the proposal. This is an
educational integrity check, not a secure blockchain.

## 8. Time and Space Complexity

Let *n* be the number of blocks. We assume each block's data has a bounded
size, so hashing one block is O(1).

| Operation | Time | Extra space | Reason |
|---|---|---|---|
| `add_block` | O(1) | O(1) | link to `head`, hash one block |
| `validate_chain` | **O(n)** | O(n) | two linear walks; the visited set holds up to *n* ids |
| `display_chain` | O(n) | O(n) | one walk + temporary list for printing |
| `get_block(i)` / tamper | O(n) | O(n) | must walk from head (no random access in a linked list) |
| `reset` | O(1) | O(1) | creates a new genesis block |

Two passes of O(n) is still O(n). The whole chain uses O(n) memory.

## 9. Testing Results

We wrote 35 automated tests with `unittest` in `tests/test_blockchain.py`.
They were run with:

```
python3 -m unittest discover -s tests -v
```

Actual result (Python 3.13.1, macOS; full log in `outputs/test_results.txt`):

```
Ran 35 tests in 0.002s

OK
```

| Test group | What is checked | Tests |
|---|---|---|
| Genesis-only chain | fields, `previous=None`, sentinel, valid, display | 3 |
| Hashing | matches SHA-256 of the JSON fields, deterministic, changes with data | 3 |
| Adding blocks | one block, several blocks, object references, previous hashes, stripping, empty/whitespace and non-text input rejected | 7 |
| Validation | valid chain; tampered data; altered stored hash; altered `previous_hash`; recomputed tampered block breaks next link; changed genesis sentinel; cycle; non-Block reference; cut-off genesis; genesis with a predecessor; empty chain | 11 |
| Tamper and reset | tamper keeps old hash, genesis refused, bad index, reset restores valid chain | 4 |
| Menu | choice parsing, invalid choices, empty block data, full demo flow, tamper with no blocks, invalid tamper number, end of input | 7 |

### Sample output (real, captured)

The scripted demo in `outputs/demo_inputs.txt` was run with
`python3 main.py < outputs/demo_inputs.txt`. Key parts of
`outputs/sample_output.txt`:

```
Validating: walking from the LATEST block back to GENESIS...
  [OK]   Block #3
  [OK]   Block #2
  [OK]   Block #1
  [OK]   Block #0 (genesis)
  RESULT: VALID - all 4 blocks passed.
```

After option 4 changed Block #2 from `Quiz 2 grade: 85` to
`Quiz 2 grade: 100`:

```
Validating: walking from the LATEST block back to GENESIS...
  [OK]   Block #3
  [FAIL] Block #2: stored hash does not match recalculated hash (data or hash was changed)
  [OK]   Block #1
  [OK]   Block #0 (genesis)
  RESULT: INVALID - 1 problem found.
```

After option 5 (reset): `RESULT: VALID - all 1 block passed.`

Block #3 still shows `[OK]` because its `previous_hash` still equals Block
#2's *stored* hash — the tamper did not update that stored hash. The problem
is reported exactly at the block whose data changed.

## 10. Limitations

- Single user, single process, in memory only: the chain is lost when the
  program exits (no file or database storage, as planned).
- No network, peers, consensus, mining or proof-of-work.
- Not tamper-proof: someone who rewrites all blocks and all hashes locally
  cannot be detected without an outside trusted copy.
- Finding a block by number takes O(n) because a linked list has no random
  access.
- Timestamps come from the local clock and are not verified.
- The genesis block cannot be tampered with through the menu (kept simple on
  purpose); tests still cover changes to genesis.

## 11. Conclusion

We built a working, tested Python program that represents a blockchain as a
singly linked list with backward pointers. Each block stores its
predecessor's SHA-256 hash, and the validation algorithm walks the list once
from the latest block to the genesis block in O(n) time, reporting exactly
which block was changed. The live tamper demonstration shows why linking
hashes makes changes visible. The project helped us practise linked-list
traversal, hashing, cycle detection, input validation and unit testing, and
it also taught us to be honest about what a local integrity check can and
cannot guarantee.
