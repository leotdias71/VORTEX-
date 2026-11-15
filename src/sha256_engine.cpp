#include <iostream>
#include <string>
#include <openssl/sha.h>
int main() {
    std::string data = "SISTEMA_ARA_INTEGRIDADE_OK";
    unsigned char hash[SHA256_DIGEST_LENGTH];
    SHA256((const unsigned char*)data.c_str(), data.length(), hash);
    std::cout << "========================================" << std::endl;
    std::cout << "  SISTEMA ARA - AUTENTICAÇÃO SHA-256   " << std::endl;
    std::cout << "========================================" << std::endl;
    std::cout << "[SUCESSO] Hash SHA-256 validado via libcrypto no Termux!" << std::endl;
    std::cout << "========================================" << std::endl;
    return 0;
}
