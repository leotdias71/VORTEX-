import numpy as np

class GatedDeltaRegisterBank:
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

def int_to_bit_vector(val: int, bits: int = 32) -> np.ndarray:
    return np.array([(val >> i) & 1 for i in range(bits)], dtype=np.float64)

def bit_vector_to_int(vec: np.ndarray) -> int:
    return sum(int(round(bit)) << i for i, bit in enumerate(vec))

if __name__ == "__main__":
    cpu_ram = GatedDeltaRegisterBank(num_registers=8, word_size=32)
    cpu_ram.write(2, int_to_bit_vector(42))
    print(f"[R2 Leitura 1]: {bit_vector_to_int(cpu_ram.read(2))}")
    cpu_ram.write(2, int_to_bit_vector(1337))
    cpu_ram.write(5, int_to_bit_vector(255))
    print(f"[R2 Sobrescrito]: {bit_vector_to_int(cpu_ram.read(2))}")
    print(f"[R5 Leitura]: {bit_vector_to_int(cpu_ram.read(5))}")
