import numpy as np

class GatedDeltaCPU:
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

    def alu_add(self, reg_src_a: int, reg_src_b: int, reg_dest: int):
        a_vec = self.read(reg_src_a)
        b_vec = self.read(reg_src_b)
        result_bits = np.zeros(self.word_size, dtype=np.float64)
        carry = 0.0
        for i in range(self.word_size):
            bit_a = a_vec[i]
            bit_b = b_vec[i]
            total_sum = bit_a + bit_b + carry
            result_bits[i] = total_sum % 2.0
            carry = 1.0 if total_sum >= 2.0 else 0.0
        self.write(reg_dest, result_bits)

def int_to_bit_vector(val: int, bits: int = 32) -> np.ndarray:
    return np.array([(val >> i) & 1 for i in range(bits)], dtype=np.float64)

def bit_vector_to_int(vec: np.ndarray) -> int:
    return sum(int(round(bit)) << i for i, bit in enumerate(vec))

if __name__ == "__main__":
    cpu = GatedDeltaCPU(num_registers=8, word_size=32)
    cpu.write(2, int_to_bit_vector(1337))
    cpu.write(5, int_to_bit_vector(255))
    cpu.alu_add(2, 5, 3)
    print(f"[R2]: {bit_vector_to_int(cpu.read(2))}")
    print(f"[R5]: {bit_vector_to_int(cpu.read(5))}")
    print(f"[R3 (R2 + R5)]: {bit_vector_to_int(cpu.read(3))}")
