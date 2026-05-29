# 8-bit CPU Assembler in Python

A two-pass assembler written in Python for a custom 8-bit CPU instruction set.
Converts human-readable assembly code into binary machine code with full label
resolution, error detection, and Verilog RAM initialization output — directly
compatible with the 8-bit CPU from Project 1.

---

## What is an Assembler?

An assembler converts assembly language into binary machine code that a CPU can execute.

```
Assembly Code        Assembler          Binary Machine Code
─────────────        ────────           ───────────────────
LDA NUM1      →   this program   →     00010100
ADD NUM2      →                  →     00100101
OUT           →                  →     11100000
HLT           →                  →     11110000
```

---

## Connection to 8-bit CPU (Project 1)

This assembler targets the exact instruction set of the 8-bit CPU built in
Project 1. The binary output can be pasted directly into the Verilog RAM
initialization block of that CPU.

```
You write:          Assembler converts:     CPU executes:
LDA NUM1      →     00010100          →     A = mem[4] = 14
ADD NUM2      →     00100101          →     A = A + 10 = 24
OUT           →     11100000          →     output = 24
HLT           →     11110000          →     CPU stops
```

---

## Instruction Set

| Mnemonic | Opcode | Operand | Description |
|---|---|---|---|
| LDA | 0001 | address | Load value from memory into A |
| ADD | 0010 | address | Add memory value to A |
| SUB | 0011 | address | Subtract memory value from A |
| AND | 0100 | address | Bitwise AND memory value with A |
| OR  | 0101 | address | Bitwise OR memory value with A |
| OUT | 1110 | none | Output current value of A |
| HLT | 1111 | none | Halt the CPU |
| NOP | 0000 | none | No operation |

Each instruction is 8 bits — top 4 bits are opcode, bottom 4 bits are address (0-15).

---

## How It Works — Two Pass Assembly

```
Pass 1 — Label Collection:
  Read every line
  Find labels (lines ending with :)
  Record each label's memory address
  Build label table: START→0, NUM1→4, NUM2→5

Pass 2 — Code Generation:
  Read every line again
  Convert mnemonic to 4-bit opcode
  Resolve label names to 4-bit addresses
  Concatenate opcode + address = 8-bit binary
  Output final machine code
```

Two passes are needed because a label may be used before it is defined.

---

## Features

- Two-pass assembly with full label resolution
- Forward label references supported
- Inline comments using semicolons
- Raw data values in program body
- Error detection for unknown instructions
- Error detection for missing operands
- Error detection for undefined labels
- Error detection for out-of-range addresses
- Warning for operands on no-operand instructions
- Verilog RAM initialization code generation
- Hex and binary output formats
- Readable assembly report with addresses

---

## Programs Assembled

### Addition
```asm
; Loads two numbers, adds them, outputs result
START:
    LDA NUM1    ; load 14 into A
    ADD NUM2    ; add 10 to A
    OUT         ; output 24
    HLT
NUM1: 14
NUM2: 10
```

Output:
```
mem[0] = 8'b00010100; // LDA NUM1
mem[1] = 8'b00100101; // ADD NUM2
mem[2] = 8'b11100000; // OUT
mem[3] = 8'b11110000; // HLT
mem[4] = 8'b00001110; // 14
mem[5] = 8'b00001010; // 10
```

---

### Subtraction
```asm
; Subtracts NUM2 from NUM1 and outputs result
START:
    LDA NUM1    ; load 30
    SUB NUM2    ; subtract 12
    OUT         ; output 18
    HLT
NUM1: 30
NUM2: 12
```

---

### Bitwise AND / OR
```asm
; Demonstrates bitwise operations
    LDA VALA    ; load 11001100
    AND VALB    ; AND 10101010 = 10001000
    OUT
    LDA VALA
    OR  VALB    ; OR  10101010 = 11101110
    OUT
    HLT
VALA: 204
VALB: 170
```

---

## Simulation Output

```
============================================================
  Assembler Summary
============================================================
  Program              Instructions    Status
  ------------------------------------------------
  add.asm              6               ✅ OK
  subtract.asm         6               ✅ OK
  bitwise.asm          9               ✅ OK
  cpu_test.asm         6               ✅ OK

  Assembler complete!
============================================================

============================================================
  Direct Connection to 8-bit CPU (Project 1)
============================================================
  Paste this into your cpu.v RAM initialization:

  mem[0] = 8'b00010100; // 0x14
  mem[1] = 8'b00100101; // 0x25
  mem[2] = 8'b11100000; // 0xE0
  mem[3] = 8'b11110000; // 0xF0
  mem[4] = 8'b00001110; // 0x0E
  mem[5] = 8'b00001010; // 0x0A

  CPU will execute and output: 14 + 10 = 24
============================================================
```

---

## Error Detection

The validator catches these errors before assembly:

```
❌ Unknown instruction
❌ Missing operand
❌ Undefined label
❌ Address out of range (0-15)
❌ Data value out of range (0-255)
❌ Program exceeds 16 memory locations
⚠️  Operand given to no-operand instruction
```

---

## File Structure

```
assembler/
├── assembler.py    # Two-pass assembler core logic
├── validator.py    # Error checking and validation
├── main.py         # Runner with all test programs
└── README.md       # This file
```

---

## How to Run

### On Google Colab
1. Go to colab.google.com
2. Create a new notebook
3. Paste assembler.py as Cell 1
4. Paste validator.py as Cell 2
5. Paste main.py as Cell 3
6. Run all cells

### Locally
```bash
# No dependencies needed — pure Python 3
python main.py
```

---

## Concepts Demonstrated

- Two-pass assembly algorithm
- Lexical analysis and tokenization
- Symbol table construction
- Label resolution and forward references
- Binary and hexadecimal number representation
- Instruction encoding and opcode mapping
- Error detection and validation
- Code generation for custom ISA
- Direct toolchain integration with Verilog CPU

---

## Tools Used

| Tool | Purpose |
|---|---|
| Python 3 | Core assembler logic |
| Google Colab | Online Python environment |
| VS Code | Local code editor |
| Git + GitHub | Version control |

---

## Author

Muniem Amjad
Computer Engineering Student
