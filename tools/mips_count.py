"""mips_count.py - tiny MIPS32 assembler + instruction-level simulator.

Used to (1) check every program produces the correct output and
(2) count static instructions, dynamic instructions and the instruction mix.

Pseudo-instructions are expanded exactly the way MARS 4.5 expands them:
    la   rd, label        -> lui $at, hi ; ori rd, $at, lo        (2 instructions)
    lw/sw rt, label       -> lui $at, hi ; lw/sw rt, lo($at)       (2 instructions)
so static and dynamic counts here equal the "basic instruction" counts that
MARS reports (Tools -> Instruction Counter / Instruction Statistics).

Usage:  python mips_count.py file.asm [n]
"""
import re, sys

REG = {n: i for i, n in enumerate(
    "zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra".split())}
DATA_BASE, TEXT_BASE = 0x10010000, 0x00400000
CATEGORY = {"addu": "ALU", "addiu": "ALU", "sll": "ALU", "srl": "ALU", "mul": "ALU",
            "lui": "ALU", "ori": "ALU", "lw": "Memory", "sw": "Memory",
            "beq": "Branch", "bne": "Branch", "j": "Jump", "syscall": "Other"}

def r(tok):
    return REG[tok.strip().lstrip("$")]

def assemble(src, n_override=None):
    data_lines, text_lines, seg = [], [], None
    for raw in src.splitlines():
        line = raw.split("#")[0].strip()
        if not line:
            continue
        if line.startswith(".data"):
            seg = "d"; continue
        if line.startswith(".text"):
            seg = "t"; continue
        if line.startswith(".globl"):
            continue
        (data_lines if seg == "d" else text_lines).append(line)
    # ---- data segment
    mem, labels, addr = {}, {}, DATA_BASE
    for line in data_lines:
        m = re.match(r"(\w+):\s*(.*)", line)
        if m:
            labels[m.group(1)] = addr
            line = m.group(2)
            if not line:
                continue
        if line.startswith(".word"):
            for v in line[5:].split(","):
                mem[addr] = int(v.strip()) & 0xFFFFFFFF; addr += 4
        elif line.startswith(".space"):
            for _ in range(int(line[6:]) // 4):
                mem[addr] = 0; addr += 4
    if n_override is not None:
        mem[labels["n"]] = n_override
    # ---- text segment: expand pseudo-instructions, then resolve labels
    prog, tlabels = [], {}
    for line in text_lines:
        m = re.match(r"(\w+):\s*(.*)", line)
        if m:
            tlabels[m.group(1)] = len(prog)
            line = m.group(2)
            if not line:
                continue
        op, _, rest = line.partition(" ")
        args = [a.strip() for a in rest.split(",")] if rest.strip() else []
        if op == "la":
            a = labels[args[1]]
            prog += [("lui", 1, None, a >> 16), ("ori", r(args[0]), 1, a & 0xFFFF)]
        elif op in ("lw", "sw"):
            mm = re.match(r"(-?\d+)\((\$\w+)\)", args[1])
            if mm:
                prog.append((op, r(args[0]), r(mm.group(2)), int(mm.group(1))))
            else:
                a = labels[args[1]]
                hi = (a + 0x8000) >> 16; lo = a - (hi << 16)
                prog += [("lui", 1, None, hi), (op, r(args[0]), 1, lo)]
        elif op in ("addu", "mul"):
            prog.append((op, r(args[0]), r(args[1]), r(args[2])))
        elif op in ("addiu", "sll", "srl"):
            prog.append((op, r(args[0]), r(args[1]), int(args[2])))
        elif op in ("beq", "bne"):
            prog.append((op, r(args[0]), r(args[1]), args[2]))
        elif op == "syscall":
            prog.append(("syscall", None, None, None))
        else:
            raise ValueError("unsupported instruction: " + line)
    prog = [(o, a, b, tlabels[c] if o in ("beq", "bne") else c) for (o, a, b, c) in prog]
    return prog, mem, labels

def run(src, n_override=None, step_limit=10_000_000):
    prog, mem, labels = assemble(src, n_override)
    R = [0] * 32; R[29] = 0x7FFFEFFC; R[28] = 0x10008000
    pc, out = 0, []
    stats = {"dynamic": 0, "ALU": 0, "Memory": 0, "Branch": 0, "Jump": 0, "Other": 0,
             "taken": 0}
    M = lambda x: x & 0xFFFFFFFF
    S = lambda x: x - (1 << 32) if x & 0x80000000 else x
    while True:
        o, a, b, c = prog[pc]
        stats["dynamic"] += 1; stats[CATEGORY[o]] += 1
        if stats["dynamic"] > step_limit:
            raise RuntimeError("step limit")
        npc = pc + 1
        if o == "addu":   R[a] = M(R[b] + R[c])
        elif o == "addiu": R[a] = M(R[b] + c)
        elif o == "sll":  R[a] = M(R[b] << c)
        elif o == "srl":  R[a] = R[b] >> c
        elif o == "mul":  R[a] = M(S(R[b]) * S(R[c]))
        elif o == "lui":  R[a] = M(c << 16)
        elif o == "ori":  R[a] = R[b] | c
        elif o == "lw":
            ad = M(R[b] + c); assert ad % 4 == 0, "unaligned"; R[a] = mem.get(ad, 0)
        elif o == "sw":
            ad = M(R[b] + c); assert ad % 4 == 0, "unaligned"; mem[ad] = R[a]
        elif o in ("beq", "bne"):
            if (R[a] == R[b]) == (o == "beq"):
                npc = c; stats["taken"] += 1
        elif o == "syscall":
            if R[2] == 1: out.append(str(S(R[4])))
            elif R[2] == 10: break
        R[0] = 0
        pc = npc
    stats["static"] = len(prog)
    stats["code_bytes"] = 4 * len(prog)
    return stats, "".join(out), mem, labels

if __name__ == "__main__":
    src = open(sys.argv[1]).read()
    n = int(sys.argv[2]) if len(sys.argv) > 2 else None
    st, out, _, _ = run(src, n)
    print("output:", out)
    for k, v in st.items():
        print(f"{k:>10}: {v}")
