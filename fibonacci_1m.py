#!/usr/bin/env python3
import sys
import time
import gc

# Remocao da trava de seguranca de conversao int -> str (Python 3.11+)
if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(0)

def fibonacci_fast_doubling_iterative(n: int) -> int:
    """
    Calculo de Fibonacci O(log n) iterativo utilizando Fast Doubling e bitwise shift.
    Identidades:
      F(2k)   = F(k) * [2*F(k+1) - F(k)]
      F(2k+1) = F(k+1)^2 + F(k)^2
    """
    if n <= 0:
        return 0
    
    # Representacao binaria ignorando o prefixo '0b'
    bits = bin(n)[2:]
    
    a = 0  # F(0)
    b = 1  # F(1)
    
    for bit in bits:
        # c = F(2k)
        # d = F(2k+1)
        c = a * ((b << 1) - a)
        d = a * a + b * b
        
        if bit == '0':
            a, b = c, d
        else:
            a, b = d, c + d
            
    return a

def run_mega_benchmark(n: int):
    print(f"=== BENCHMARK HIGH-SCALE VORTEX (n = {n:,}) ===")
    
    # Forca coleta inicial e desativa GC temporariamente
    gc.collect()
    gc.disable()
    
    # Telemetria 1: Calculo Matematico
    t0_calc = time.perf_counter()
    res = fibonacci_fast_doubling_iterative(n)
    t1_calc = time.perf_counter()
    calc_time = t1_calc - t0_calc
    
    gc.enable()
    
    # Telemetria 2: Conversao Decimal (int -> str)
    t0_str = time.perf_counter()
    str_res = str(res)
    digits_count = len(str_res)
    t1_str = time.perf_counter()
    str_time = t1_str - t0_str
    
    print(f"[Computacao Matematica O(log n)] : {calc_time:.6f} s")
    print(f"[Conversao para String Decimal]  : {str_time:.6f} s")
    print(f"[Tempo Total de Processamento]   : {(calc_time + str_time):.6f} s")
    print(f"[Total de Digitos na Base 10]    : {digits_count:,}")
    print(f"Primeiros 15 digitos: {str_res[:15]}...")
    print(f"Ultimos 15 digitos:    ...{str_res[-15:]}")

if __name__ == "__main__":
    target = int(sys.argv[1]) if len(sys.argv) > 1 else 1000000
    run_mega_benchmark(target)
