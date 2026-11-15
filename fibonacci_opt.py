#!/usr/bin/env python3
import time
import sys

# Desativa o limite de conversao de digitos int -> str (Python 3.11+)
if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(0)

def fibonacci_iterative(n: int) -> int:
    """Complexidade Temporal: O(n) | Espacial: O(1)"""
    if n <= 0:
        return 0
    elif n == 1:
        return 1
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

def fibonacci_fast_doubling(n: int) -> int:
    """Complexidade Temporal: O(log n) | Espacial: O(log n)"""
    if n <= 0:
        return 0
    
    def _fd(k: int):
        if k == 0:
            return (0, 1)
        a, b = _fd(k >> 1)
        c = a * ((b << 1) - a)
        d = a * a + b * b
        if k & 1:
            return (d, c + d)
        else:
            return (c, d)

    return _fd(n)[0]

def run_benchmark(n: int):
    print(f"=== BENCHMARK FIBONACCI (n = {n}) ===")
    
    # Teste O(n) Iterativo
    t0 = time.perf_counter()
    res_linear = fibonacci_iterative(n)
    t1 = time.perf_counter()
    time_linear = t1 - t0
    
    # Teste O(log n) Fast Doubling
    t0 = time.perf_counter()
    res_log = fibonacci_fast_doubling(n)
    t1 = time.perf_counter()
    time_log = t1 - t0
    
    assert res_linear == res_log, "Inconsistencia entre os algoritmos!"
    
    print(f"[O(n) Iterativo]     Tempo: {time_linear:.8f} s")
    print(f"[O(log n) Fast-Db]   Tempo: {time_log:.8f} s")
    
    str_res = str(res_log)
    print(f"Total de digitos do resultado: {len(str_res)}")
    print(f"Primeiros 10 digitos: {str_res[:10]}...")
    print(f"Ultimos 10 digitos:    ...{str_res[-10:]}")

if __name__ == "__main__":
    target = int(sys.argv[1]) if len(sys.argv) > 1 else 100000
    run_benchmark(target)
