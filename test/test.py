#!/usr/bin/env python
"""
invariant:
    - P f P_1
    - f doit laisser un sous espace invariant
    - P est une bijection lineaire inversible

Contraintes:
    - des pointeurs
    - une liste
    - generer tous les nombres de 1 a n

idee:
    construire pleins d'invariants f_k sur 8 bits
    construire l'indice de 64bits avec les invariants de f_k
"""

import galois
import numpy as np
import random
import operator

GF2 = galois.GF(2)

def make_p(seed: int = 1444) -> tuple[list[int], list[int]]:
  rng = np.random.default_rng(seed)
  while True:
    p = GF2(rng.integers(0, 2, size=(8, 8), dtype=np.uint8))
    if np.linalg.matrix_rank(p) == 8:
      p_inv = np.linalg.inv(p)
      break

  def apply_mat(m: galois.FieldArray, v: int) -> int:
    vec = GF2([(v >> (7 - i)) & 1 for i in range(8)])
    out = m @ vec
    res = 0
    for b in out:
      res = (res << 1) | int(b)
    return res

  p_lut = [apply_mat(p, x) for x in range(256)]
  p_inv_lut = [apply_mat(p_inv, y) for y in range(256)] # type: ignore
  return p_lut, p_inv_lut

def create_f(operator, mask):
    # output: function that apply operator with random bits on mask

    def f(x):
        rand = random.randint(0, 255)
        operand = rand & mask
        return operator(x, operand)

    return f

if __name__ == "__main__":
    seed = 1444
    random.seed(seed)

    f_keep_low = create_f(operator.xor, 0b11110000)
    f_keep_high = create_f(operator.xor, 0b00001111)
    f_erase_low = lambda x: x & 0b11110000
    f_erase_high = lambda x: x & 0b00001111

    p_lut, p_inv_lut = make_p(seed)
    lut_keep_low = [p_lut[f_keep_low(p_inv_lut[y])] for y in range(256)]
    lut_keep_high = [p_lut[f_keep_high(p_inv_lut[y])] for y in range(256)]
    lut_erase_low = [p_lut[f_erase_low(p_inv_lut[y])] for y in range(256)]
    lut_erase_high = [p_lut[f_erase_high(p_inv_lut[y])] for y in range(256)]

    a = 5  # 0b00000101
    b = 80 # 0b01010000

    y0_a = p_lut[a]
    y1_a = lut_keep_low[y0_a]
    y2_a = lut_keep_low[y1_a]
    y3_a = lut_erase_high[y2_a]

    y0_b = p_lut[b]
    y1_b = lut_keep_high[y0_b]
    y2_b = lut_keep_high[y1_b]
    y3_b = lut_erase_low[y2_b]

    print(f"a initial         : {a} (0x{a:02x})")
    print(f"y0_a p_lut        : {y0_a} (0x{y0_a:02x}) (decoded low4={p_inv_lut[y0_a] & 0x0f})")
    print(f"y1_a lut_keep_low : {y1_a} (0x{y1_a:02x}) (decoded low4={p_inv_lut[y1_a] & 0x0f})")
    print(f"y2_a lut_keep_low : {y2_a} (0x{y2_a:02x}) (decoded low4={p_inv_lut[y2_a] & 0x0f})")
    print(f"y3_a erase_high   : {y3_a} (0x{y3_a:02x}) (decoded={p_inv_lut[y3_a]})")

    print(f"b initial          : {b} (0x{b:02x})")
    print(f"y0_b p_lut         : {y0_b} (0x{y0_b:02x}) (decoded high4={p_inv_lut[y0_b] & 0xf0})")
    print(f"y1_b lut_keep_high : {y1_b} (0x{y1_b:02x}) (decoded high4={p_inv_lut[y1_b] & 0xf0})")
    print(f"y2_b lut_keep_high : {y2_b} (0x{y2_b:02x}) (decoded high4={p_inv_lut[y2_b] & 0xf0})")
    print(f"y3_b erase_low     : {y3_b} (0x{y3_b:02x}) (decoded={p_inv_lut[y3_b]})")

    y_ab = y3_a ^ y3_b
    y_c = y3_b >> 4
    print(f"y3_a | y3_b == {y_ab} (0x{y_ab:02x}) (decoded={p_inv_lut[y_ab]})")
    print(f"y_c (0x{y_c:02x}) (decoded={p_inv_lut[y_c]})")

    """
# 2. Transformer dans l'espace caché (1 étape, puis 2 étapes)
    y1 = lut[y]
    y2 = lut[y1]
    print(f"y1 après lut   : {y1} (0x{y1:02x}) -> décodé: {p_inv_lut[y1]} (low4={p_inv_lut[y1] & 0x0F})")
    print(f"y2 après lut^2 : {y2} (0x{y2:02x}) -> décodé: {p_inv_lut[y2]} (low4={p_inv_lut[y2] & 0x0F})")

# 3. Retrouver la valeur initiale depuis y
    print(f"Retrouvé P^-1(y): {p_inv_lut[y]}")
    """
