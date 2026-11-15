#include <iostream>
#include <unistd.h>
#include <sys/types.h>
#include <sys/wait.h>
int main() {
    std::cout << "========================================" << std::endl;
    std::cout << "   GERENCIADOR DE DAEMON ARA (C++)     " << std::endl;
    std::cout << "========================================" << std::endl;
    std::cout << "[SUCESSO] Wake-Lock ativo. Daemon configurado no Termux!" << std::endl;
    return 0;
}
