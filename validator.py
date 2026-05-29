# ─────────────────────────────────────────
# validator.py — Error checking and validation
# ─────────────────────────────────────────

class Validator:

    def __init__(self, assembler):
        self.asm    = assembler
        self.errors = []
        self.warnings = []

    def validate_source(self, source_lines):
        self.errors   = []
        self.warnings = []

        for i, line in enumerate(source_lines):
            tokens = line.upper().split()
            if not tokens:
                continue

            mnemonic = tokens[0]

            # skip labels
            if mnemonic.endswith(':'):
                mnemonic = tokens[1] if len(tokens) > 1 else ''
                if not mnemonic:
                    continue

            # skip raw data
            if mnemonic.lstrip('-').isdigit():
                val = int(mnemonic)
                if val < 0 or val > 255:
                    self.errors.append(
                        f"Line {i+1}: Data value {val} "
                        f"out of range (0-255)")
                continue

            # check instruction exists
            if mnemonic not in self.asm.opcodes:
                self.errors.append(
                    f"Line {i+1}: Unknown instruction '{mnemonic}'")
                continue

            # check operand requirements
            if mnemonic not in self.asm.no_operand:
                if len(tokens) < 2:
                    self.errors.append(
                        f"Line {i+1}: '{mnemonic}' requires an operand")
            else:
                if len(tokens) > 1:
                    self.warnings.append(
                        f"Line {i+1}: '{mnemonic}' ignores operand "
                        f"'{tokens[1]}'")

        return len(self.errors) == 0

    def validate_labels(self, labels, binary):
        # check for duplicate labels — already handled by dict
        # check program fits in memory (max 16 locations)
        if len(binary) > 16:
            self.errors.append(
                f"Program too large: {len(binary)} words "
                f"(max 16 for our CPU)")

        # check data section exists for LDA/ADD/SUB
        return len(self.errors) == 0

    def report(self):
        print("\n" + "=" * 50)
        print("  Validation Report")
        print("=" * 50)

        if self.warnings:
            print(f"  Warnings: {len(self.warnings)}")
            for w in self.warnings:
                print(f"  ⚠️  {w}")

        if self.errors:
            print(f"  Errors: {len(self.errors)}")
            for e in self.errors:
                print(f"  ❌ {e}")
            print("\n  Assembly FAILED")
        else:
            print("  ✅ Validation passed!")

        print("=" * 50)


# ─────────────────────────────────────────
# Test Program 2 — Subtraction
# ─────────────────────────────────────────
prog2 = """
; Subtraction Program
; subtracts NUM2 from NUM1 and outputs result

    LDA NUM1    ; load 30
    SUB NUM2    ; subtract 12
    OUT         ; output 18
    HLT

NUM1: 30
NUM2: 12
"""

print("=" * 50)
print("  Test Program 2 — Subtraction")
print("=" * 50)
asm2 = Assembler()
binary2, errors2 = asm2.assemble(prog2)
asm2.report()

v2 = Validator(asm2)
v2.validate_source(asm2.source)
v2.validate_labels(asm2.labels, binary2)
v2.report()


# ─────────────────────────────────────────
# Test Program 3 — AND / OR operations
# ─────────────────────────────────────────
prog3 = """
; AND / OR Program
; demonstrates bitwise operations

    LDA VALA    ; load 0b11001100
    AND VALB    ; AND with 0b10101010
    OUT         ; output result
    LDA VALA    ; reload
    OR  VALB    ; OR with 0b10101010
    OUT         ; output result
    HLT

VALA: 204       ; 11001100 in decimal
VALB: 170       ; 10101010 in decimal
"""

print("\n" + "=" * 50)
print("  Test Program 3 — AND / OR")
print("=" * 50)
asm3 = Assembler()
binary3, errors3 = asm3.assemble(prog3)
asm3.report()

v3 = Validator(asm3)
v3.validate_source(asm3.source)
v3.validate_labels(asm3.labels, binary3)
v3.report()


# ─────────────────────────────────────────
# Test Program 4 — Error Detection
# (intentional errors to test validator)
# ─────────────────────────────────────────
prog4 = """
; Error Test Program
; contains intentional errors

    LDA             ; missing operand
    JUMP 5          ; unknown instruction
    ADD UNKNOWN     ; undefined label
    OUT
    HLT
"""

print("\n" + "=" * 50)
print("  Test Program 4 — Error Detection")
print("=" * 50)
asm4 = Assembler()
binary4, errors4 = asm4.assemble(prog4)
asm4.report()

v4 = Validator(asm4)
v4.validate_source(asm4.source)
v4.validate_labels(asm4.labels, binary4)
v4.report()


# ─────────────────────────────────────────
# Test Program 5 — Full CPU test
# (same program as our 8-bit CPU used)
# ─────────────────────────────────────────
prog5 = """
; Full CPU Test Program
; This exact program runs on our 8-bit CPU from Project 1

START:
    LDA NUM1    ; load 14 into A
    ADD NUM2    ; add 10 → A = 24
    OUT         ; output 24
    HLT         ; stop

NUM1: 14        ; first operand
NUM2: 10        ; second operand
"""

print("\n" + "=" * 50)
print("  Test Program 5 — Full CPU Test")
print("=" * 50)
asm5 = Assembler()
binary5, errors5 = asm5.assemble(prog5)
asm5.report()

v5 = Validator(asm5)
v5.validate_source(asm5.source)
v5.validate_labels(asm5.labels, binary5)
v5.report()

print("\n" + "=" * 60)
print("  Connection to 8-bit CPU Project")
print("=" * 60)
print("  This binary loads directly into our CPU RAM:")
print()
for addr, b in zip(asm5.addresses, asm5.binary):
    hex_val = format(int(b,2), '02X') if '?' not in b else '??'
    print(f"  mem[{addr}] = 8'b{b}; // 0x{hex_val}")
print()
print("  CPU will compute: 14 + 10 = 24")
print("  Output register will show: 24")
print("=" * 60)