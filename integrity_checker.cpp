#include <iostream>
#include <fstream>
#include <string>
#include <sstream>
#include <iomanip>
#include <vector>
#include <openssl/sha.h>

std::string calculate_sha256(const std::string& filepath) {
    std::ifstream file(filepath, std::ios::binary);
    if (!file) return "";

    SHA256_CTX sha256;
    SHA256_Init(&sha256);
    std::vector<char> buffer(65536);

    while (file.read(buffer.data(), buffer.size()) || file.gcount()) {
        SHA256_Update(&sha256, buffer.data(), file.gcount());
    }

    unsigned char hash[SHA256_DIGEST_LENGTH];
    SHA256_Final(hash, &sha256);

    std::stringstream ss;
    for (int i = 0; i < SHA256_DIGEST_LENGTH; ++i) {
        ss << std::hex << std::setw(2) << std::setfill('0') << (int)hash[i];
    }
    return ss.str();
}

int main(int argc, char* argv[]) {
    if (argc < 3) {
        std::cerr << "Uso: " << argv[0] << " <arquivo_origem> <hash_esperado_ou_mod_check>" << std::endl;
        return 1;
    }
    std::string mode = argv[1];
    std::string file = argv[2];

    if (mode == "--hash") {
        std::cout << calculate_sha256(file) << std::endl;
    } else if (mode == "--verify" && argc == 4) {
        std::string expected = argv[3];
        std::string actual = calculate_sha256(file);
        if (expected == actual) {
            std::cout << "[INTEGRIDADE CONFIRMADA] Hash SHA-256 idêntico: " << actual << std::endl;
            return 0;
        } else {
            std::cerr << "[FALHA CRÍTICA] Corrupção detectada! Esperado: " << expected << " | Obtido: " << actual << std::endl;
            return 2;
        }
    }
    return 0;
}
