#include <iostream>
#include <fstream>
#include <sstream>
#include <vector>
#include <string>
#include <cmath>
#include <cstdint>
#include <chrono>

struct Clause { int l1, l2, l3; };

int main(int argc, char* argv[]) {
    if (argc < 2) {
        std::cout << "=== [VORTEX v4.1 - MOTOR 3-SAT NATIVO] ===" << std::endl;
        std::cout << "Uso: ./vortex_sat_engine <arquivo.cnf>" << std::endl;
        return 1;
    }

    std::ifstream infile(argv[1]);
    if (!infile.is_open()) return 1;

    int num_vars = 0, num_clauses = 0;
    std::vector<Clause> clauses;
    std::string line;

    while (std::getline(infile, line)) {
        if (line.empty() || line[0] == 'c') continue;
        if (line[0] == 'p') {
            std::stringstream ss(line);
            std::string tmp, format;
            ss >> tmp >> format >> num_vars >> num_clauses;
            continue;
        }
        std::stringstream ss(line);
        int l1, l2, l3, zero;
        if (ss >> l1 >> l2 >> l3 >> zero) clauses.push_back({l1, l2, l3});
    }

    uint64_t total_solutions = 0;
    uint64_t max_states = 1ULL << num_vars;
    auto start = std::chrono::high_resolution_clock::now();

    for (uint64_t state = 0; state < max_states; ++state) {
        bool satisfied = true;
        for (const auto& c : clauses) {
            bool v1 = (c.l1 > 0) ? ((state >> (std::abs(c.l1) - 1)) & 1) : !((state >> (std::abs(c.l1) - 1)) & 1);
            bool v2 = (c.l2 > 0) ? ((state >> (std::abs(c.l2) - 1)) & 1) : !((state >> (std::abs(c.l2) - 1)) & 1);
            bool v3 = (c.l3 > 0) ? ((state >> (std::abs(c.l3) - 1)) & 1) : !((state >> (std::abs(c.l3) - 1)) & 1);
            if (!(v1 || v2 || v3)) { satisfied = false; break; }
        }
        if (satisfied) total_solutions++;
    }

    auto end = std::chrono::high_resolution_clock::now();
    std::chrono::duration<double, std::milli> elapsed = end - start;

    std::cout << "=== [VORTEX v4.1 - RESULTADO DE AUDITORIA #SAT] ===" << std::endl;
    std::cout << "Variaveis: " << num_vars << " | Clausulas: " << clauses.size() << std::endl;
    std::cout << "Solucoes Validas: " << total_solutions << " / " << max_states << std::endl;
    std::cout << "Tempo de Execucao: " << elapsed.count() << " ms" << std::endl;
    return 0;
}
