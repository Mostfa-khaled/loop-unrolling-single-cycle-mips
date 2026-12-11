# =====================================================================
#  Computer Organization (Fall 2026) - Loop Unrolling in Single-Cycle MIPS
#  Kernel : Array Sum
#  Version: Loop unrolled x8 (extension)
#  Runs in QtSPIM and MARS 4.5 (delayed branching OFF - the default).
#  Change the value of n (1..256) to run another input size.
#  Experiments used n = 32, 64, 128, 256.
# =====================================================================
        .data
n:      .word 64              # number of elements to process (1..256)
result: .word 0               # final result is stored here
A:
        .word 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16
        .word 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32
        .word 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48
        .word 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64
        .word 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80
        .word 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96
        .word 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112
        .word 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128
        .word 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144
        .word 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160
        .word 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176
        .word 177, 178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192
        .word 193, 194, 195, 196, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 208
        .word 209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223, 224
        .word 225, 226, 227, 228, 229, 230, 231, 232, 233, 234, 235, 236, 237, 238, 239, 240
        .word 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256

        .text
        .globl main
main:
        la    $s0, A               # $s0 -> A[0]
        lw    $s1, n               # $s1 = n
        sll   $t1, $s1, 2          # $t1 = 4n (bytes)
        addu  $t1, $s0, $t1        # $t1 -> A[n]   (end of array)
        srl   $t5, $s1, 3          # $t5 = n / 8  (unrolled iterations)
        sll   $t5, $t5, 5          # $t5 = bytes covered by unrolled loop
        addu  $t5, $s0, $t5        # $t5 -> end of unrolled part
        addu  $t0, $zero, $zero    # accumulator = 0
        beq   $s0, $t5, cleanup    # skip if n < 8
loop8:
        lw    $t2, 0($s0)          # $t2 = A[i+0]
        addu  $t0, $t0, $t2         # sum += A[i+0]
        lw    $t2, 4($s0)          # $t2 = A[i+1]
        addu  $t0, $t0, $t2         # sum += A[i+1]
        lw    $t2, 8($s0)          # $t2 = A[i+2]
        addu  $t0, $t0, $t2         # sum += A[i+2]
        lw    $t2, 12($s0)          # $t2 = A[i+3]
        addu  $t0, $t0, $t2         # sum += A[i+3]
        lw    $t2, 16($s0)          # $t2 = A[i+4]
        addu  $t0, $t0, $t2         # sum += A[i+4]
        lw    $t2, 20($s0)          # $t2 = A[i+5]
        addu  $t0, $t0, $t2         # sum += A[i+5]
        lw    $t2, 24($s0)          # $t2 = A[i+6]
        addu  $t0, $t0, $t2         # sum += A[i+6]
        lw    $t2, 28($s0)          # $t2 = A[i+7]
        addu  $t0, $t0, $t2         # sum += A[i+7]
        addiu $s0, $s0, 32          # advance A pointer
        bne   $s0, $t5, loop8      # repeat unrolled loop
cleanup:                            # remaining n mod 8 elements
        beq   $s0, $t1, done
loop1:
        lw    $t2, 0($s0)          # $t2 = A[i+0]
        addu  $t0, $t0, $t2         # sum += A[i+0]
        addiu $s0, $s0, 4          # advance A pointer
        bne   $s0, $t1, loop1
done:
        sw    $t0, result          # store result
        addu  $a0, $t0, $zero      # print result
        addiu $v0, $zero, 1
        syscall
        addiu $v0, $zero, 10       # exit
        syscall
