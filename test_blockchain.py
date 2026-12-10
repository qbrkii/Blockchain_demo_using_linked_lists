"""
Automated tests for the Blockchain Demo Using Linked Lists.

Run from the project folder with:
    python3 -m unittest discover -s tests -v
"""

import hashlib
import json
import os
import sys
import unittest

# Make the project folder importable when running the tests.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blockchain import Block, Blockchain, GENESIS_PREVIOUS_HASH, GENESIS_DATA  # noqa: E402
import main  # noqa: E402


def build_chain(*items):
    chain = Blockchain()
    for item in items:
        chain.add_block(item)
    return chain


def fake_input(answers):
    """Return a function that behaves like input() but reads from a list."""
    answers = list(answers)

    def _input(prompt=""):
        if not answers:
            raise EOFError
        return answers.pop(0)
    return _input


class TestGenesisOnlyChain(unittest.TestCase):
    def test_genesis_fields(self):
        chain = Blockchain()
        g = chain.genesis
        self.assertIs(chain.head, g)
        self.assertIsNone(g.previous)
        self.assertEqual(g.previous_hash, GENESIS_PREVIOUS_HASH)
        self.assertEqual(g.data, GENESIS_DATA)
        self.assertEqual(chain.size, 1)

    def test_genesis_only_chain_is_valid(self):
        is_valid, messages = Blockchain().validate_chain()
        self.assertTrue(is_valid)
        self.assertIn("RESULT: VALID", messages[-1])

    def test_genesis_only_display_does_not_crash(self):
        text = Blockchain().format_chain()
        self.assertIn("GENESIS", text)
        self.assertIn("1 block,", text)


class TestHashing(unittest.TestCase):
    def test_hash_is_sha256_of_json_fields(self):
        block = Block("hello", timestamp="2026-11-20 10:00:00.000000")
        expected_text = json.dumps(
            {"data": "hello", "timestamp": "2026-11-20 10:00:00.000000",
             "previous_hash": GENESIS_PREVIOUS_HASH},
            sort_keys=True, separators=(",", ":"))
        expected = hashlib.sha256(expected_text.encode("utf-8")).hexdigest()
        self.assertEqual(block.hash, expected)
        self.assertEqual(len(block.hash), 64)

    def test_hash_is_deterministic(self):
        a = Block("same", timestamp="t1")
        b = Block("same", timestamp="t1")
        self.assertEqual(a.hash, b.hash)

    def test_hash_changes_when_data_changes(self):
        a = Block("data A", timestamp="t1")
        b = Block("data B", timestamp="t1")
        self.assertNotEqual(a.hash, b.hash)


class TestAddingBlocks(unittest.TestCase):
    def test_add_one_block(self):
        chain = Blockchain()
        block = chain.add_block("First block")
        self.assertIs(chain.head, block)
        self.assertEqual(chain.size, 2)
        self.assertEqual(block.data, "First block")

    def test_add_several_blocks(self):
        chain = build_chain("A", "B", "C")
        self.assertEqual(chain.size, 4)
        datas = [b.data for b in chain.get_blocks_oldest_first()]
        self.assertEqual(datas, [GENESIS_DATA, "A", "B", "C"])

    def test_predecessor_object_references(self):
        chain = build_chain("A", "B", "C")
        c = chain.head
        b = c.previous
        a = b.previous
        self.assertEqual((a.data, b.data, c.data), ("A", "B", "C"))
        self.assertIs(a.previous, chain.genesis)
        self.assertIsNone(chain.genesis.previous)

    def test_previous_hashes(self):
        chain = build_chain("A", "B", "C")
        current = chain.head
        while current.previous is not None:
            self.assertEqual(current.previous_hash, current.previous.hash)
            current = current.previous

    def test_data_is_stripped(self):
        chain = Blockchain()
        self.assertEqual(chain.add_block("  hi  ").data, "hi")

    def test_empty_input_rejected(self):
        chain = Blockchain()
        for bad in ["", "   ", "\t\n"]:
            with self.assertRaises(ValueError):
                chain.add_block(bad)
        self.assertEqual(chain.size, 1)
        self.assertIs(chain.head, chain.genesis)

    def test_non_text_rejected(self):
        with self.assertRaises(ValueError):
            Blockchain().add_block(None)


class TestValidation(unittest.TestCase):
    def test_valid_chain(self):
        is_valid, messages = build_chain("A", "B", "C").validate_chain()
        self.assertTrue(is_valid)
        self.assertEqual(sum(m.startswith("[OK]") for m in messages), 4)

    def test_tampered_data_detected(self):
        chain = build_chain("A", "B", "C")
        chain.tamper_with_block(2, "FAKE")
        is_valid, messages = chain.validate_chain()
        self.assertFalse(is_valid)
        self.assertTrue(any("Block #2" in m and "stored hash" in m for m in messages))
        self.assertIn("RESULT: INVALID", messages[-1])

    def test_altered_stored_hash_detected(self):
        chain = build_chain("A", "B")
        chain.get_block(1).hash = "f" * 64
        is_valid, messages = chain.validate_chain()
        self.assertFalse(is_valid)
        # Block 1's own hash check fails AND Block 2's link to it breaks.
        self.assertTrue(any("Block #1" in m and "stored hash" in m for m in messages))
        self.assertTrue(any("Block #2" in m and "broken link" in m for m in messages))

    def test_altered_previous_hash_detected(self):
        chain = build_chain("A", "B")
        chain.head.previous_hash = "1" * 64
        is_valid, messages = chain.validate_chain()
        self.assertFalse(is_valid)
        self.assertTrue(any("Block #2" in m and "broken link" in m for m in messages))

    def test_recomputed_tampered_block_breaks_next_link(self):
        chain = build_chain("A", "B", "C")
        block = chain.get_block(1)
        block.data = "FAKE"
        block.hash = block.calculate_hash()   # attacker fixes only this block
        is_valid, messages = chain.validate_chain()
        self.assertFalse(is_valid)
        self.assertTrue(any("Block #2" in m and "broken link" in m for m in messages))

    def test_genesis_sentinel_changed_detected(self):
        chain = build_chain("A")
        chain.genesis.previous_hash = "x" * 64
        self.assertFalse(chain.is_valid())

    def test_cycle_detected_without_infinite_loop(self):
        chain = build_chain("A", "B", "C")
        chain.get_block(1).previous = chain.head   # A -> C creates a cycle
        is_valid, messages = chain.validate_chain()
        self.assertFalse(is_valid)
        self.assertTrue(any("Cycle detected" in m for m in messages))
        self.assertIn("Cannot display chain", chain.format_chain())

    def test_invalid_reference_detected(self):
        chain = build_chain("A", "B")
        chain.head.previous = "not a block"
        is_valid, messages = chain.validate_chain()
        self.assertFalse(is_valid)
        self.assertTrue(any("not a Block" in m for m in messages))

    def test_broken_reference_cuts_off_genesis(self):
        chain = build_chain("A", "B", "C")
        chain.get_block(2).previous = None   # lose blocks 0 and 1
        is_valid, messages = chain.validate_chain()
        self.assertFalse(is_valid)
        self.assertTrue(any("not the original genesis" in m for m in messages))
        self.assertTrue(any("Expected 4 blocks but found 2" in m for m in messages))

    def test_genesis_with_predecessor_detected(self):
        chain = build_chain("A")
        chain.genesis.previous = Block("intruder", timestamp="t0")
        chain.size += 1  # keep the count check out of the way
        is_valid, messages = chain.validate_chain()
        self.assertFalse(is_valid)
        self.assertTrue(any("genesis block must have previous = None" in m
                            for m in messages))

    def test_empty_chain_does_not_crash(self):
        chain = Blockchain()
        chain.head = None
        is_valid, messages = chain.validate_chain()
        self.assertFalse(is_valid)
        self.assertIn("empty", messages[0])


class TestTamperAndReset(unittest.TestCase):
    def test_tamper_does_not_recompute_hash(self):
        chain = build_chain("A", "B")
        old_hash = chain.get_block(1).hash
        chain.tamper_with_block(1, "FAKE")
        self.assertEqual(chain.get_block(1).hash, old_hash)
        self.assertEqual(chain.get_block(1).data, "FAKE")

    def test_tamper_genesis_refused(self):
        with self.assertRaises(ValueError):
            build_chain("A").tamper_with_block(0, "x")

    def test_tamper_bad_index(self):
        with self.assertRaises(IndexError):
            build_chain("A").tamper_with_block(5, "x")

    def test_reset_restores_valid_chain(self):
        chain = build_chain("A", "B")
        chain.tamper_with_block(1, "FAKE")
        self.assertFalse(chain.is_valid())
        chain.reset()
        self.assertTrue(chain.is_valid())
        self.assertEqual(chain.size, 1)
        self.assertIs(chain.head, chain.genesis)
        chain.add_block("rebuilt")
        self.assertTrue(chain.is_valid())


class TestMenu(unittest.TestCase):
    def test_parse_menu_choice(self):
        self.assertEqual(main.parse_menu_choice("1"), 1)
        self.assertEqual(main.parse_menu_choice(" 6 "), 6)
        for bad in ["", "0", "7", "abc", "1.5", "-1", None]:
            self.assertIsNone(main.parse_menu_choice(bad))

    def run_script(self, answers):
        out = []
        chain = main.run_menu(Blockchain(), fake_input(answers), out.append)
        return chain, "\n".join(str(x) for x in out)

    def test_invalid_menu_input_handled(self):
        chain, text = self.run_script(["9", "hello", "", "6"])
        self.assertEqual(text.count("Invalid choice"), 3)
        self.assertIn("Goodbye!", text)

    def test_empty_block_data_via_menu(self):
        chain, text = self.run_script(["1", "   ", "6"])
        self.assertIn("Block was NOT added", text)
        self.assertEqual(chain.size, 1)

    def test_full_demo_flow(self):
        answers = ["1", "Homework 1 submitted", "1", "Quiz 2 grade: 85",
                   "3", "4", "2", "Quiz 2 grade: 100", "3", "5", "3", "6"]
        chain, text = self.run_script(answers)
        self.assertIn("RESULT: VALID - all 3 blocks passed.", text)
        self.assertIn("RESULT: INVALID", text)
        self.assertIn("RESULT: VALID - all 1 block passed.", text)
        self.assertEqual(chain.size, 1)

    def test_tamper_menu_with_no_blocks(self):
        chain, text = self.run_script(["4", "6"])
        self.assertIn("no blocks to tamper with", text)

    def test_tamper_menu_invalid_number(self):
        chain, text = self.run_script(["1", "A", "4", "0", "4", "abc", "6"])
        self.assertEqual(text.count("Invalid block number"), 2)
        self.assertTrue(chain.is_valid())

    def test_eof_exits_cleanly(self):
        chain, text = self.run_script([])
        self.assertIn("Goodbye", text)


if __name__ == "__main__":
    unittest.main()
