# Project Explanation (for beginners)

This file explains every idea in our project in plain words.

## Linked list
A linked list is a chain of objects called **nodes**. Each node holds some
data and a **reference** (pointer) to another node. A **singly** linked list
has only one pointer per node. In our project each `Block` is a node.

## Predecessor pointer
Our pointer is called `previous`. It points **backwards** to the block that
was added just before. So the newest block knows the one before it, which
knows the one before it, all the way back to the first block.

```
GENESIS <- Block 1 <- Block 2 <- Block 3 (head)
```

## Genesis block
The very first block. It has nothing before it, so `previous = None`, and its
`previous_hash` is a fixed value of 64 zeros. Every chain starts with one.

## Head (latest block)
The `Blockchain` object remembers the newest block as `head`. Adding a block
means: create the block pointing at `head`, then make it the new `head`.

## Hashing (SHA-256)
A hash function turns any text into a fixed-length fingerprint. SHA-256 gives
64 hex characters. The same input always gives the same hash, and a tiny
change gives a totally different hash. We hash each block's `data`,
`timestamp` and `previous_hash` together (as sorted JSON), using Python's
`hashlib`.

## Pointer vs. hash
- `previous` = where the previous block **is** in memory (for walking the list).
- `previous_hash` = what the previous block's fingerprint **was** (for
  checking nothing changed).

## Tampering
Changing a block's data after it was created. Our menu option 4 does this on
purpose, **without** updating the hash, so we can show it gets caught. This is
insecure by design and only for the demo.

## Validation
Walk from the latest block back to genesis. For each block:
1. Recalculate the hash and compare with the stored hash.
2. Compare `previous_hash` with the real previous block's hash.
3. Make sure the walk ends at the real genesis block.
A set of visited blocks stops the program if the pointers form a loop.

## O(n) time complexity
*n* is the number of blocks. Validation visits each block a fixed number of
times, so the work grows in a straight line with *n*: twice as many blocks,
about twice the time. That is O(n). (We assume each block's data is a normal,
limited size.)

## What this project is NOT
Not a real cryptocurrency, not networked, no mining, no consensus, not
tamper-proof. If someone rewrites every block and every hash on the same
computer, our program cannot tell.
