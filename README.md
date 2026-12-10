# Blockchain Demo Using Linked Lists

**CS455-A — Data Structures & Algorithms — Final Project**
San Francisco Bay University
Emirlan Turgunbaev and Amina Kaiyrbek

A small, single-user, command-line Python program that shows how a blockchain
can be built from a **singly linked list**. Each block points **backwards** to
the block before it, stores the predecessor's **SHA-256** hash, and the program
can **validate** the whole chain and **detect tampering**.

> This is an educational demo, not a real or secure blockchain. There is no
> network, no consensus, no mining, and no cryptocurrency.

---

## Requirements

- Python 3.8 or newer (developed and tested with Python 3.13.1 on macOS)
- Only the Python standard library is used (`hashlib`, `json`, `datetime`, `unittest`).
  No `pip install` is needed, so there is no `requirements.txt`.

## How to run (Mac Terminal)

Open Terminal, then go to the project folder (adjust the path if you moved it):

```bash
cd ~/Desktop/Emir_Amina
```

Start the program:

```bash
python3 main.py
```

Run all automated tests:

```bash
python3 -m unittest discover -s tests -v
```

Re-create the sample output file from the scripted demo inputs:

```bash
python3 main.py < outputs/demo_inputs.txt > outputs/sample_output.txt
```

## The menu

```
  1. Add Block
  2. Display Blockchain
  3. Validate Blockchain
  4. Tamper With a Block (Demo)
  5. Reset Demo / Restore Valid Chain
  6. Exit
```

- Empty or whitespace-only block data is rejected and nothing is added.
- Any choice other than 1–6 prints `Invalid choice...` and shows the menu again.

## Live tampering demonstration (exact inputs)

| Step | Type at the prompt | What you should see |
|---|---|---|
| 1 | `1` then `Homework 1 submitted` | `Block #1 added...` |
| 2 | `1` then `Quiz 2 grade: 85` | `Block #2 added...` |
| 3 | `1` then `Project proposal approved` | `Block #3 added...` |
| 4 | `2` | The chain, Block #0 (GENESIS) to Block #3 (LATEST) |
| 5 | `3` | Four `[OK]` lines and `RESULT: VALID - all 4 blocks passed.` |
| 6 | `4` then `2` then `Quiz 2 grade: 100` | Warning + `Block #2 data changed ...` |
| 7 | `3` | `[FAIL] Block #2: stored hash does not match recalculated hash ...` and `RESULT: INVALID - 1 problem found.` |
| 8 | `5` | `Demo reset: a fresh, valid chain with only the genesis block.` |
| 9 | `3` | `RESULT: VALID - all 1 block passed.` |
| 10 | `6` | `Goodbye!` |

Option 4 is **intentionally insecure**: it changes a block's data *without*
recalculating the hash, only so the class can see validation catch it. The
genesis block cannot be tampered with in this demo.

## Project files

| File | Purpose |
|---|---|
| `blockchain.py` | `Block` and `Blockchain` classes: hashing, adding, display, validation, tamper and reset helpers |
| `main.py` | The console menu (options 1–6) and input checking |
| `tests/test_blockchain.py` | 35 `unittest` tests (genesis, adding, links, hashes, tampering, cycles, menu input, reset) |
| `outputs/demo_inputs.txt` | The exact keyboard inputs used for the scripted demo |
| `outputs/sample_output.txt` | Real output captured by running `main.py` with those inputs |
| `outputs/test_results.txt` | Real output of the test run |
| `docs/final_report.md` | Final report (design, algorithms, complexity, testing, limitations) |
| `docs/project_explanation.md` | Beginner-friendly explanation of every concept |
| `docs/demo_script.md` | Step-by-step live demo plan with exact inputs |
| `docs/speaking_script.md` | Full 7-minute speaking script, timeline and likely professor questions |
| `presentation/Blockchain_Final_Presentation.pptx` | The 8-slide editable PowerPoint presentation |
| `presentation/Blockchain_Final_Presentation.pdf` | PDF preview of the slides (exported from PowerPoint) |
| `presentation/build_presentation.py` | Optional script that regenerates the .pptx from the real outputs (needs `pip install python-pptx`; run as `python3 presentation/build_presentation.py .`) — not needed to run the project |
| `E0B51331-...pdf` | Our original Final Project Proposal |

Note: when input is piped from a file (as in `sample_output.txt`), the typed
answers are not echoed, so prompts and replies appear on the same line.
