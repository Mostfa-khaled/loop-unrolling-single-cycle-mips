# Loop Unrolling in Single-Cycle MIPS

**Performance and Code-Size Trade-offs of Loop Unrolling in Single-Cycle MIPS**
Computer Organization, Fall 2026, Nile University (Dr. Salma Moustafa)

Team: Mostafa Khaled Shehab, Adham Ehab Abdelfattah, Ibrahim Wahdan, Alhassan Zohny, Yousef Ehab

## Research question
How does loop unrolling affect dynamic instruction count, branch frequency, estimated execution time and
code size for programs running on a single-cycle MIPS processor?

On a single-cycle CPU, CPI = 1 and the clock period is fixed (800 ps, set by `lw`), so
`Execution time = Instruction count x 800 ps`. The only way software can run faster is to execute fewer instructions.

## What is in this repository

| Path | Contents |
|---|---|
| `src/` | 9 MIPS programs: Array Sum, Vector Addition, Dot Product, each as Normal, Unroll x2, Unroll x4 |
| `src/extension_x8/` | Extra x8 versions (diminishing returns) |
| `tools/mips_count.py` | Small MIPS assembler + simulator that counts static/dynamic instructions (pseudo-instructions expanded like MARS 4.5) |
| `tools/run_experiments.py` | Runs every program for 16 input sizes, checks the outputs, prints all counts |
| `results/results.csv` | All measurements (n = 1..256, factors 1, 2, 4, 8) |

All programs run unchanged in **QtSPIM** and **MARS 4.5** (delayed branching off). Change `n: .word 64` at the top
of a file (1..256) to try another input size. Unrolled versions include a cleanup loop, so any `n` works.

## Verification
* QtSPIM 9.1.24: all 9 programs print the expected result at n = 64.
* MARS 4.5 (`java -jar Mars4_5.jar nc ic <file>.asm`): instruction counts match the paper exactly.

| Program | Output (n=64) | MARS dynamic count N / x2 / x4 | Static N / x2 / x4 |
|---|---|---|---|
| Array Sum | 2080 | 271 / 211 / 179 | 19 / 29 / 33 |
| Vector Addition | 191 (prints C[n-1]) | 531 / 407 / 343 | 27 / 43 / 51 |
| Dot Product | 176800 | 465 / 373 / 325 | 24 / 39 / 47 |

## Main results (n = 256)

| Kernel | Speedup x2 | Speedup x4 | Code-size increase x2 / x4 | Branch reduction x4 |
|---|---|---|---|---|
| Array Sum | 1.32x | 1.58x | 52.6% / 73.7% | 74.3% |
| Vector Addition | 1.33x | 1.59x | 59.3% / 88.9% | 74.3% |
| Dot Product | 1.27x | 1.46x | 62.5% / 95.8% | 74.3% |

Model: `D(n, f) = (w + o/f) * n + c` predicts every measured count exactly; the speedup limit is `(w + o) / w`
(2.0x for Array Sum and Vector Addition, 1.75x for Dot Product). Measured as speedup gained per unit of code
growth, unrolling by 4 is the most efficient factor for all three kernels.

## Reproduce
```
cd tools
python run_experiments.py          # Python 3, no extra packages
```
MARS, from the `src` folder (Windows Command Prompt):
```
for %f in (*.asm) do @echo ===== %f & java -jar Mars4_5.jar nc ic "%f"
```
