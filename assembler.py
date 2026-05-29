# ─────────────────────────────────────────
# assembler.py — Core Assembler Logic
# ─────────────────────────────────────────

class Assembler:

    def __init__(self):
        # instruction set — matches our 8-bit CPU exactly
        self.opcodes = {
            'LDA': '0001',
            'ADD': '0010',
            'SUB': '0011',
            'AND': '0100',
            'OR' : '0101',
            'OUT': '1110',
            'HLT': '1111',
            'NOP': '0000',
        }

        # instructions that take no operand
        self.no_operand = {'OUT', 'HLT', 'NOP'}

        self.labels    = {}   # label → address
        self.source    = []   # cleaned source lines
        self.binary    = []   # output binary strings
        self.addresses = []   # address of each line
        self.errors    = []   # any errors found

    # ─────────────────────────────────────
    # Step 1 — Load and clean source code
    # ─────────────────────────────────────
    def load(self, source_code):
        self.source    = []
        self.labels    = {}
        self.binary    = []
        self.addresses = []
        self.errors    = []

        raw_lines = source_code.strip().split('\n')
        for line in raw_lines:
            # remove comments (everything after ;)
            if ';' in line:
                line = line[:line.index(';')]
            # strip whitespace
            line = line.strip()
            # keep non-empty lines
            if line:
                self.source.append(line)

        print(f"Loaded {len(self.source)} lines of source code")
        return self.source

    # ─────────────────────────────────────
    # Step 2 — First Pass: collect labels
    # ─────────────────────────────────────
    def first_pass(self):
        addr = 0
        cleaned = []

        for line in self.source:
            # check if line has a label (ends with :)
            if ':' in line:
                parts = line.split(':')
                label = parts[0].strip().upper()
                rest  = parts[1].strip() if len(parts) > 1 else ''

                # record label address
                self.labels[label] = addr
                print(f"  Label found: {label} → address {addr}")

                # if something after label on same line keep it
                if rest:
                    cleaned.append(rest)
                    addr += 1
            else:
                cleaned.append(line)
                addr += 1

        self.source = cleaned
        print(f"\nLabel table: {self.labels}")
        return self.labels

    # ─────────────────────────────────────
    # Step 3 — Second Pass: generate binary
    # ─────────────────────────────────────
    def second_pass(self):
        self.binary    = []
        self.addresses = []
        addr = 0

        for line in self.source:
            tokens = line.upper().split()
            if not tokens:
                continue

            mnemonic = tokens[0]

            # handle raw data (just a number)
            if mnemonic.lstrip('-').isdigit():
                value = int(mnemonic)
                binary = format(value & 0xFF, '08b')
                self.binary.append(binary)
                self.addresses.append(addr)
                addr += 1
                continue

            # check instruction exists
            if mnemonic not in self.opcodes:
                self.errors.append(
                    f"Line {addr}: Unknown instruction '{mnemonic}'")
                self.binary.append('????????')
                self.addresses.append(addr)
                addr += 1
                continue

            opcode = self.opcodes[mnemonic]

            # no operand instructions
            if mnemonic in self.no_operand:
                binary = opcode + '0000'
                self.binary.append(binary)
                self.addresses.append(addr)
                addr += 1
                continue

            # instructions with operand
            if len(tokens) < 2:
                self.errors.append(
                    f"Line {addr}: '{mnemonic}' needs an operand")
                self.binary.append('????????')
                self.addresses.append(addr)
                addr += 1
                continue

            operand = tokens[1]

            # resolve label or number
            if operand in self.labels:
                operand_val = self.labels[operand]
            elif operand.lstrip('-').isdigit():
                operand_val = int(operand)
            else:
                self.errors.append(
                    f"Line {addr}: Undefined label '{operand}'")
                self.binary.append('????????')
                self.addresses.append(addr)
                addr += 1
                continue

            # check address fits in 4 bits (0-15)
            if operand_val < 0 or operand_val > 15:
                self.errors.append(
                    f"Line {addr}: Address {operand_val} out of range (0-15)")
                self.binary.append('????????')
                self.addresses.append(addr)
                addr += 1
                continue

            binary = opcode + format(operand_val, '04b')
            self.binary.append(binary)
            self.addresses.append(addr)
            addr += 1

        return self.binary

    # ─────────────────────────────────────
    # Step 4 — Assemble (run all passes)
    # ─────────────────────────────────────
    def assemble(self, source_code):
        print("=" * 50)
        print("  Assembler — Pass 1: Label Collection")
        print("=" * 50)
        self.load(source_code)
        self.first_pass()

        print("\n" + "=" * 50)
        print("  Assembler — Pass 2: Code Generation")
        print("=" * 50)
        self.second_pass()

        return self.binary, self.errors

    # ─────────────────────────────────────
    # Step 5 — Generate readable report
    # ─────────────────────────────────────
    def report(self):
        print("\n" + "=" * 60)
        print("  Assembly Report")
        print("=" * 60)
        print(f"  {'Addr':<6} {'Hex':<6} {'Binary':<12} {'Instruction'}")
        print("  " + "-" * 54)

        for i, (addr, binary) in enumerate(
                zip(self.addresses, self.binary)):
            if '?' in binary:
                hex_val = '??'
            else:
                hex_val  = format(int(binary, 2), '02X')

            # get original source line
            src = self.source[i] if i < len(self.source) else ''
            print(f"  {addr:<6} {hex_val:<6} {binary:<12} {src}")

        if self.errors:
            print("\n  ERRORS:")
            for err in self.errors:
                print(f"  ❌ {err}")
        else:
            print("\n  ✅ Assembly successful — no errors!")

        print("=" * 60)

    # ─────────────────────────────────────
    # Step 6 — Get hex output
    # ─────────────────────────────────────
    def get_hex(self):
        result = []
        for b in self.binary:
            if '?' not in b:
                result.append(format(int(b, 2), '02X'))
            else:
                result.append('??')
        return result


# ─────────────────────────────────────────
# Test Program 1 — Addition
# ─────────────────────────────────────────
prog1 = """
; Addition Program
; Loads two numbers, adds them, outputs result

START:
    LDA NUM1    ; load 14 into A
    ADD NUM2    ; add 10 to A
    OUT         ; output A (should be 24)
    HLT         ; stop

NUM1: 14        ; data value 14
NUM2: 10        ; data value 10
"""

asm = Assembler()
binary, errors = asm.assemble(prog1)
asm.report()

print("\nBinary output:")
for addr, b in zip(asm.addresses, binary):
    print(f"  mem[{addr}] = {b}")

print("\nHex output:")
print("  " + " ".join(asm.get_hex()))