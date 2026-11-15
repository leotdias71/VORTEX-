import numpy as np

class GatedDeltaRISCVCPU:
    def __init__(self, num_registers: int = 8, word_size: int = 32):
        self.num_registers = num_registers
        self.word_size = word_size
        self.state_matrix = np.zeros((word_size, num_registers), dtype=np.float64)
        self.address_keys = np.eye(num_registers, dtype=np.float64)

    def write(self, reg_index: int, value_vector: np.ndarray, beta: float = 1.0):
        if not (0 <= reg_index < self.num_registers):
            raise IndexError("Endereço fora dos limites.")
        k_t = self.address_keys[:, reg_index].reshape(-1, 1)
        v_t = value_vector.reshape(-1, 1)
        identity = np.eye(self.num_registers, dtype=np.float64)
        erasure_operator = identity - beta * (k_t @ k_t.T)
        self.state_matrix = (self.state_matrix @ erasure_operator) + beta * (v_t @ k_t.T)

    def read(self, reg_index: int) -> np.ndarray:
        k_t = self.address_keys[:, reg_index].reshape(-1, 1)
        return (self.state_matrix @ k_t).flatten()

    def execute_add(self, rd: int, rs1: int, rs2: int):
        """Simula a instrução RISC-V: add rd, rs1, rs2"""
        a_vec = self.read(rs1)
        b_vec = self.read(rs2)
        result_bits = np.zeros(self.word_size, dtype=np.float64)
        carry = 0.0
        for i in range(self.word_size):
            total_sum = a_vec[i] + b_vec[i] + carry
            result_bits[i] = total_sum % 2.0
            carry = 1.0 if total_sum >= 2.0 else 0.0
        self.write(rd, result_bits)

def int_to_bit_vector(val: int, bits: int = 32) -> np.ndarray:
    return np.array([(val >> i) & 1 for i in range(bits)], dtype=np.float64)

def bit_vector_to_int(vec: np.ndarray) -> int:
    return sum(int(round(bit)) << i for i, bit in enumerate(vec))

if __name__ == "__main__":
    cpu = GatedDeltaRISCVCPU(num_registers=8, word_size=32)
    
    # Programa Assembly simulado:
    # 1. li x1, 500  (Carrega 500 em R1)
    # 2. li x2, 24   (Carrega 24 em R2)
    # 3. add x3, x1, x2 (R3 = R1 + R2)
    
    cpu.write(1, int_to_bit_vector(500))
    cpu.write(2, int_to_bit_vector(24))
    
    print("[Executando instrução]: add x3, x1, x2")
    cpu.execute_add(rd=3, rs1=1, rs2=2)
    
    print(f"[R1]: {bit_vector_to_int(cpu.read(1))}")
    print(f"[R2]: {bit_vector_to_int(cpu.read(2))}")
    print(f"[R3 (Resultado RISC-V)]: {bit_vector_to_int(cpu.read(3))}")
