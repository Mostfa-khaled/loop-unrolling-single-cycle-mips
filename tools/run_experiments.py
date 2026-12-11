"""Runs all 9 programs for 16 input sizes, checks the outputs, prints the counts.
Usage: python run_experiments.py   (from the tools folder, Python 3, no extra packages)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mips_count as M

MAX = 256
A = [i + 1 for i in range(MAX)]
B = [2 * i + 1 for i in range(MAX)]
FILES = {"sum": "ArraySum", "vadd": "VectorAdd", "dot": "DotProduct"}
VERS = {1: "Normal", 2: "Unroll2", 4: "Unroll4"}

ok = True
print("kernel      factor    n  output     dynamic  branches  static")
for k in ("sum", "vadd", "dot"):
    for f in (1, 2, 4):
        src = open(os.path.join(HERE, "..", "src", f"{FILES[k]}_{VERS[f]}.asm")).read()
        for n in (1, 2, 3, 5, 7, 31, 32, 33, 37, 63, 64, 100, 101, 128, 255, 256):
            st, out, mem, lab = M.run(src, n)
            if k == "sum":
                exp = sum(A[:n])
            elif k == "dot":
                exp = sum(a * b for a, b in zip(A[:n], B[:n]))
            else:
                exp = A[n - 1] + B[n - 1]
                C = [mem[lab["C"] + 4 * i] for i in range(MAX)]
                if C[:n] != [a + b for a, b in zip(A[:n], B[:n])] or any(C[n:]):
                    ok = False; print("BAD vector C", k, f, n)
            if out != str(exp):
                ok = False; print("BAD output", k, f, n, out, exp)
            if n in (32, 64, 128, 256):
                print(f"{FILES[k]:<11} x{f:<6} {n:>4}  {out:<9} {st['dynamic']:>8} {st['Branch']:>9} {st['static']:>7}")
print("all correct:", ok)
