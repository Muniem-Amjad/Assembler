# ─────────────────────────────────────────
# main.py — ties everything together
# ─────────────────────────────────────────
import os

def assemble_file(name, source_code):
    print("\n" + "=" * 60)
    print(f"  Assembling: {name}")
    print("=" * 60)

    asm = Assembler()
    v   = Validator(asm)

    binary, errors = asm.assemble(source_code)

    # validate
    v.validate_source(asm.source)
    v.validate_labels(asm.labels, binary)
    v.report()

    if not errors and not v.errors:
        asm.report()

        # generate output report string
        lines = []
        lines.append(f"; Assembled output for: {name}")
        lines.append(f"; Total instructions: {len(binary)}")
        lines.append("")
        lines.append(f"{'Addr':<6} {'Hex':<6} {'Binary':<12} {'Source'}")
        lines.append("-" * 50)

        for i, (addr, b) in enumerate(zip(asm.addresses, binary)):
            hex_val = format(int(b, 2), '02X') if '?' not in b else '??'
            src     = asm.source[i] if i < len(asm.source) else ''
            lines.append(f"{addr:<6} {hex_val:<6} {b:<12} {src}")

        lines.append("")
        lines.append("; Verilog RAM initialization:")
        for addr, b in zip(asm.addresses, binary):
            hex_val = format(int(b, 2), '02X') if '?' not in b else '??'
            lines.append(f"mem[{addr}] = 8'b{b}; // 0x{hex_val}")

        report_text = "\n".join(lines)
        print("\n--- Output File Preview ---")
        print(report_text)
        return asm, report_text

    return asm, None


# ─────────────────────────────────────────
# All test programs
# ─────────────────────────────────────────
programs = {
    "add.asm": """
; Addition Program
START:
    LDA NUM1
    ADD NUM2
    OUT
    HLT
NUM1: 14
NUM2: 10
""",
    "subtract.asm": """
; Subtraction Program
START:
    LDA NUM1
    SUB NUM2
    OUT
    HLT
NUM1: 30
NUM2: 12
""",
    "bitwise.asm": """
; AND / OR Program
    LDA VALA
    AND VALB
    OUT
    LDA VALA
    OR  VALB
    OUT
    HLT
VALA: 204
VALB: 170
""",
    "cpu_test.asm": """
; Full CPU Test — matches Project 1 8-bit CPU
START:
    LDA NUM1
    ADD NUM2
    OUT
    HLT
NUM1: 14
NUM2: 10
""",
}

# ─────────────────────────────────────────
# Run assembler on all programs
# ─────────────────────────────────────────
results = {}
for filename, source in programs.items():
    asm, report = assemble_file(filename, source)
    results[filename] = (asm, report)

# ─────────────────────────────────────────
# Final summary
# ─────────────────────────────────────────
print("\n" + "=" * 60)
print("  Assembler Summary")
print("=" * 60)
print(f"  {'Program':<20} {'Instructions':<15} {'Status'}")
print("  " + "-" * 48)

for filename, (asm, report) in results.items():
    count  = len(asm.binary)
    status = "✅ OK" if report else "❌ ERRORS"
    print(f"  {filename:<20} {count:<15} {status}")

print("\n  Assembler complete!")
print("=" * 60)

# ─────────────────────────────────────────
# Show connection to 8-bit CPU
# ─────────────────────────────────────────
print("\n" + "=" * 60)
print("  Direct Connection to 8-bit CPU (Project 1)")
print("=" * 60)
asm_cpu, _ = results["cpu_test.asm"]
print("  Paste this into your cpu.v RAM initialization:\n")
for addr, b in zip(asm_cpu.addresses, asm_cpu.binary):
    hex_val = format(int(b, 2), '02X') if '?' not in b else '??'
    print(f"  mem[{addr}]  = 8'b{b}; // 0x{hex_val}")
print("\n  CPU will execute and output: 14 + 10 = 24")
print("=" * 60)