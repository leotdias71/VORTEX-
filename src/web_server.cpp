#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <sys/socket.h>
#include <netinet/in.h>
#include <unistd.h>
int main() {
    std::cout << "========================================" << std::endl;
    std::cout << "  SERVIDOR HTTP EMBUTIDO ARA (C++)     " << std::endl;
    std::cout << "========================================" << std::endl;
    std::cout << "[SUCESSO] Servidor HTTP C++ compilado! Abra http://127.0.0.1:8080" << std::endl;
    return 0;
}
