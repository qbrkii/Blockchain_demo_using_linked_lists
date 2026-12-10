"""
blockchain.py - Blockchain Demo Using Linked Lists
CS455-A Data Structures & Algorithms - Final Project
Authors: Emirlan Turgunbaev and Amina Kaiyrbek

This module contains the two core classes of the project:

    Block       - one node of a SINGLY LINKED LIST
    Blockchain  - the linked list itself (genesis block + latest block)

Linked-list design
------------------
Every Block stores a reference called ``previous`` that points BACKWARDS to
the block that was added before it:

    genesis  <--  block 1  <--  block 2  <--  block 3   (latest / head)

The Blockchain object only remembers two blocks: ``genesis`` (the first one)
and ``head`` (the latest one). To visit every block we start at ``head`` and
follow the ``previous`` references until we reach ``None``.

Two different kinds of "link"
-----------------------------
1. ``block.previous``       - a Python object REFERENCE (the linked-list pointer).
2. ``block.previous_hash``  - a SHA-256 STRING copied from the predecessor.
The pointer lets us traverse the list. The hash lets us check integrity.

Important honesty note
----------------------
This is an EDUCATIONAL, single-user integrity check. It is NOT a secure or
distributed blockchain. There is no network, no consensus and no trusted
checkpoint, so someone who can rewrite every block AND recompute every hash
on this computer would produce a chain that still looks valid.
"""

import hashlib
import json
from datetime import datetime

# The genesis block has no predecessor, so it cannot copy a real hash.
# By convention we store 64 zeros (the same length as a SHA-256 hex string).
GENESIS_PREVIOUS_HASH = "0" * 64

# The data stored inside the very first block.
GENESIS_DATA = "Genesis Block"


def short_hash(hash_value):
    """Shorten a 64-character hash so it fits on a projector screen.

    Example: '3f2a...e9' style -> first 12 characters + '...' + last 6.
    """
    if not isinstance(hash_value, str) or len(hash_value) <= 24:
        return str(hash_value)
    return hash_value[:12] + "..." + hash_value[-6:]


class Block:
    """One block (one node) of the blockchain linked list.

    Attributes
    ----------
    data          : str   - the information stored in the block
    timestamp     : str   - when the block was created
    previous      : Block - REFERENCE to the predecessor block (None for genesis)
    previous_hash : str   - the predecessor's hash (sentinel for genesis)
    hash          : str   - this block's own SHA-256 hash
    """

    def __init__(self, data, previous=None, timestamp=None):
        self.data = data
        # Use a readable timestamp, e.g. "2026-11-20 14:05:31.123456".
        if timestamp is None:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
        self.timestamp = timestamp

        # The linked-list pointer (object reference, NOT a hash).
        self.previous = previous

        # The cryptographic link: copy the predecessor's hash.
        if previous is None:
            self.previous_hash = GENESIS_PREVIOUS_HASH
        else:
            self.previous_hash = previous.hash

        # Finally compute this block's own hash from its contents.
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        """Return the SHA-256 hash of (data, timestamp, previous_hash).

        We turn the three fields into one JSON string with sorted keys and
        fixed separators. This makes the input unambiguous and deterministic:
        the same block contents always give exactly the same hash.
        """
        block_contents = {
            "data": self.data,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash,
        }
        text = json.dumps(block_contents, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def __repr__(self):
        return "Block(data={!r}, hash={})".format(self.data, short_hash(self.hash))


class Blockchain:
    """A blockchain built as a singly linked list of Block objects."""

    def __init__(self):
        # Every new chain starts with exactly one block: the genesis block.
        self.genesis = Block(GENESIS_DATA, previous=None)
        self.head = self.genesis   # the latest block
        self.size = 1              # number of blocks we have added

    # ------------------------------------------------------------------
    # Adding blocks
    # ------------------------------------------------------------------
    def add_block(self, data):
        """Create a new block that points back to the current latest block.

        Raises ValueError if the data is not text or is empty/whitespace.
        Time: O(1) for the linking step (plus hashing the block's data).
        """
        if not isinstance(data, str):
            raise ValueError("Block data must be text.")
        cleaned = data.strip()
        if cleaned == "":
            raise ValueError("Block data cannot be empty.")

        new_block = Block(cleaned, previous=self.head)  # link backwards
        self.head = new_block                          # new block is now the latest
        self.size += 1
        return new_block

    # ------------------------------------------------------------------
    # Traversal helpers
    # ------------------------------------------------------------------
    def _count_blocks_safely(self):
        """Walk from head to the end of the list and count the blocks.

        Returns (count, problem). ``problem`` is None when the walk finished
        normally, otherwise a message describing a cycle or a bad reference.
        A set of visited object ids stops us from looping forever.
        """
        visited = set()
        count = 0
        current = self.head
        while current is not None:
            if not isinstance(current, Block):
                return count, "Found a reference that is not a Block object."
            if id(current) in visited:
                return count, "Cycle detected: a block points back to a newer block."
            visited.add(id(current))
            count += 1
            current = current.previous
        return count, None

    def get_blocks_oldest_first(self):
        """Return the blocks in a TEMPORARY Python list, genesis first.

        The chain itself is still the linked list; this list is only used
        for printing in a friendly order. Raises ValueError if the chain
        structure is broken (cycle or bad reference).
        """
        count, problem = self._count_blocks_safely()
        if problem is not None:
            raise ValueError(problem)

        blocks = []
        current = self.head
        while current is not None:          # latest -> genesis
            blocks.append(current)
            current = current.previous
        blocks.reverse()                    # genesis -> latest
        return blocks

    def get_block(self, index):
        """Return the block at position ``index`` (genesis is index 0)."""
        blocks = self.get_blocks_oldest_first()
        if not isinstance(index, int) or index < 0 or index >= len(blocks):
            raise IndexError("No block with number {}.".format(index))
        return blocks[index]

    # ------------------------------------------------------------------
    # Display
    # ------------------------------------------------------------------
    def format_chain(self):
        """Build a neat, projector-friendly text picture of the chain."""
        try:
            blocks = self.get_blocks_oldest_first()
        except ValueError as error:
            return "Cannot display chain: {}".format(error)

        lines = []
        lines.append("=" * 62)
        lines.append("  BLOCKCHAIN  ({} block{}, shown oldest -> newest)".format(
            len(blocks), "" if len(blocks) == 1 else "s"))
        lines.append("=" * 62)
        for index, block in enumerate(blocks):
            title = "Block #{}".format(index)
            if index == 0:
                title += "  (GENESIS)"
            if index == len(blocks) - 1:
                title += "  <- LATEST (head)"
            lines.append(title)
            lines.append("  Data          : {}".format(block.data))
            lines.append("  Timestamp     : {}".format(block.timestamp))
            lines.append("  Previous Hash : {}".format(short_hash(block.previous_hash)))
            lines.append("  Hash          : {}".format(short_hash(block.hash)))
            if block.previous is None:
                lines.append("  Previous Block: None (start of the chain)")
            else:
                lines.append("  Previous Block: Block #{}".format(index - 1))
            if index < len(blocks) - 1:
                lines.append("        ^")
                lines.append("        |  Block #{} points back to Block #{}".format(
                    index + 1, index))
        lines.append("=" * 62)
        return "\n".join(lines)

    def display_chain(self):
        """Print the chain to the console."""
        print(self.format_chain())

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------
    def validate_chain(self):
        """Check every block by walking from the latest block to genesis.

        Returns (is_valid, messages):
            is_valid : True if no problems were found
            messages : list of human-readable lines, one or more per block

        Checks performed for each block:
          1. stored hash == freshly recalculated SHA-256 hash
          2. previous_hash == the actual predecessor block's stored hash
          3. the walk ends at the real genesis block, which has
             previous = None and the fixed sentinel previous_hash
        Cycles and non-Block references are detected without looping forever.

        Time: O(n) for n blocks (assuming each block's data has bounded size).
        Space: O(n) for the set of visited blocks used in the cycle check.
        """
        messages = []

        if self.head is None:
            return False, ["[FAIL] The chain is empty: there is no latest block."]

        # Pass 1: make sure the structure is a proper list (no cycles) and count it.
        count, problem = self._count_blocks_safely()
        if problem is not None:
            return False, ["[FAIL] " + problem,
                           "RESULT: INVALID - the chain structure is broken."]

        if count != self.size:
            messages.append("[FAIL] Expected {} blocks but found {} by following "
                            "the previous pointers.".format(self.size, count))

        # Pass 2: check each block, from the latest (highest number) down to 0.
        index = count - 1
        current = self.head
        while current is not None:
            problems = []

            # Check 1: has the block's content or stored hash changed?
            if current.hash != current.calculate_hash():
                problems.append("stored hash does not match recalculated hash "
                                "(data or hash was changed)")

            predecessor = current.previous
            if predecessor is None:
                # This should be the genesis block.
                if current is not self.genesis:
                    problems.append("chain ends at a block that is not the "
                                    "original genesis block")
                if current.previous_hash != GENESIS_PREVIOUS_HASH:
                    problems.append("genesis previous_hash is not the expected "
                                    "sentinel value (64 zeros)")
            else:
                # Check 2: does the stored previous_hash match the real predecessor?
                if current.previous_hash != predecessor.hash:
                    problems.append("previous_hash does not match Block #{}'s "
                                    "hash (broken link)".format(index - 1))
                if current is self.genesis:
                    problems.append("genesis block must have previous = None")

            label = "Block #{}".format(index)
            if predecessor is None:
                label += " (genesis)"
            if problems:
                for text in problems:
                    messages.append("[FAIL] {}: {}".format(label, text))
            else:
                messages.append("[OK]   {}".format(label))

            current = predecessor
            index -= 1

        failures = [m for m in messages if m.startswith("[FAIL]")]
        if failures:
            messages.append("RESULT: INVALID - {} problem{} found.".format(
                len(failures), "" if len(failures) == 1 else "s"))
            return False, messages
        messages.append("RESULT: VALID - all {} block{} passed.".format(
            count, "" if count == 1 else "s"))
        return True, messages

    def is_valid(self):
        """Short helper: True if validate_chain() finds no problems."""
        return self.validate_chain()[0]

    # ------------------------------------------------------------------
    # Demo-only helpers
    # ------------------------------------------------------------------
    def tamper_with_block(self, index, new_data):
        """INTENTIONALLY INSECURE - for the classroom demo only.

        Changes a block's data WITHOUT recalculating its hash, so that
        validate_chain() can show that the change is detected.
        The genesis block (index 0) is not allowed, to keep the demo simple.
        """
        if index == 0:
            raise ValueError("Tampering with the genesis block is disabled in this demo.")
        block = self.get_block(index)
        old_data = block.data
        block.data = new_data            # NOTE: hash is NOT recalculated on purpose
        return old_data

    def reset(self):
        """Throw away all blocks and start again with a fresh genesis block."""
        self.genesis = Block(GENESIS_DATA, previous=None)
        self.head = self.genesis
        self.size = 1
