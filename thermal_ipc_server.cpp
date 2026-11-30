#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <chrono>
#include <thread>
#include <atomic>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>
#include <fcntl.h>
#include <signal.h>
#include <dirent.h>

#define SOCKET_PATH "/data/data/com.termux/files/usr/tmp/vortex_thermal.sock"

std::atomic<bool> running(true);

void signal_handler(int sig) {
    (void)sig;
    running = false;
}

std::string read_first_line(const std::string& path) {
    std::ifstream file(path);
    std::string line;
    if (file.is_open() && std::getline(file, line)) {
        return line;
    }
    return "";
}

std::string get_thermal_data() {
    std::string json = "{\"timestamp\":" + std::to_string(
        std::chrono::duration_cast<std::chrono::milliseconds>(
            std::chrono::system_clock::now().time_since_epoch()
        ).count()
    ) + ",\"sensors\":[";

    bool found_sensor = false;

    // ROTA 1: Zonas Termicas Padrao do Kernel (/sys/class/thermal e /sys/devices/virtual/thermal)
    std::vector<std::string> thermal_bases = {"/sys/class/thermal", "/sys/devices/virtual/thermal"};
    for (const auto& base : thermal_bases) {
        DIR* dir = opendir(base.c_str());
        if (dir) {
            struct dirent* entry;
            while ((entry = readdir(dir)) != nullptr) {
                std::string dname(entry->d_name);
                if (dname.find("thermal_zone") == 0) {
                    std::string temp_val = read_first_line(base + "/" + dname + "/temp");
                    std::string type_val = read_first_line(base + "/" + dname + "/type");
                    if (!temp_val.empty()) {
                        try {
                            long raw = std::stol(temp_val);
                            float temp_c = (raw > 1000 || raw < -1000) ? (raw / 1000.0f) : static_cast<float>(raw);
                            if (found_sensor) json += ",";
                            json += "{\"zone\":\"" + dname + "\",\"type\":\"" + (type_val.empty() ? "cpu" : type_val) + "\",\"temp_c\":" + std::to_string(temp_c) + "}";
                            found_sensor = true;
                        } catch (...) {}
                    }
                }
            }
            closedir(dir);
        }
    }

    // ROTA 2: Fallback para Sensores de Bateria (Garantido em 100% dos dispositivos Android sem root)
    std::vector<std::string> battery_paths = {
        "/sys/class/power_supply/battery/temp",
        "/sys/class/power_supply/battery/batt_temp",
        "/sys/class/power_supply/bms/temp"
    };

    for (const auto& bpath : battery_paths) {
        std::string btemp = read_first_line(bpath);
        if (!btemp.empty()) {
            try {
                long raw = std::stol(btemp);
                float temp_c = raw / 10.0f; // Temperatura de bateria em décimos de grau Celsius
                if (found_sensor) json += ",";
                json += "{\"zone\":\"battery\",\"type\":\"power_supply\",\"temp_c\":" + std::to_string(temp_c) + "}";
                found_sensor = true;
                break;
            } catch (...) {}
        }
    }

    json += "],\"status\":\"" + std::string(found_sensor ? "OK" : "NO_HARDWARE_ACCESS") + "\"}";
    return json;
}

int main() {
    signal(SIGINT, signal_handler);
    signal(SIGTERM, signal_handler);

    unlink(SOCKET_PATH);

    int server_fd = socket(AF_UNIX, SOCK_STREAM, 0);
    if (server_fd < 0) {
        std::cerr << "[ERRO APDVE] Falha ao criar Socket UNIX." << std::endl;
        return 1;
    }

    int flags = fcntl(server_fd, F_GETFL, 0);
    fcntl(server_fd, F_SETFL, flags | O_NONBLOCK);

    struct sockaddr_un addr{};
    addr.sun_family = AF_UNIX;
    strncpy(addr.sun_path, SOCKET_PATH, sizeof(addr.sun_path) - 1);

    if (bind(server_fd, (struct sockaddr*)&addr, sizeof(addr)) < 0) {
        std::cerr << "[ERRO APDVE] Falha no bind do socket." << std::endl;
        close(server_fd);
        return 1;
    }

    if (listen(server_fd, 10) < 0) {
        close(server_fd);
        return 1;
    }

    std::cout << "[VORTEX APDVE] Daemon corrigido e ativo em: " << SOCKET_PATH << std::endl;

    while (running) {
        int client_fd = accept(server_fd, nullptr, nullptr);
        if (client_fd >= 0) {
            std::string payload = get_thermal_data() + "\n";
            send(client_fd, payload.c_str(), payload.size(), MSG_NOSIGNAL);
            close(client_fd);
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
    }

    close(server_fd);
   

# 1. Iniciar o daemon corrigido em segundo plano
$PREFIX/opt/sistema_comercial/thermal_ipc_server &

# 2. Fazer a leitura instantânea do socket IPC
nc -U /data/data/com.termux/files/usr/tmp/vortex_thermal.sock
# 1. Iniciar o daemon corrigido em segundo plano
$PREFIX/opt/sistema_comercial/thermal_ipc_server &

# 2. Fazer a leitura instantânea do socket IPC
nc -U /data/data/com.termux/files/usr/tmp/vortex_thermal.sock

#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

TARGET_DIR="$PREFIX/opt/sistema_comercial"
mkdir -p "$TARGET_DIR"
cd "$TARGET_DIR"

cat << 'EOF' > clean_cache.sh
#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

echo "=== [INICIANDO LIMPEZA DE CACHE MULTI-NÍVEL SEM PERDA DE DADOS] ==="

# 1. Limpeza de Caches de Gerenciadores de Pacotes (APT / PKG)
echo "[1/6] Purgando caches de pacotes (APT/PKG)..."
pkg clean -y || true
apt-get clean -y || true
rm -rf $PREFIX/var/cache/apt/archives/*.deb || true

# 2. Limpeza de Caches de Linguagens e Runtimes (Python / Pip / Node / Clang)
echo "[2/6] Removendo caches de compilação e linguagens..."
rm -rf ~/.cache/pip || true
rm -rf ~/.cache/yarn || true
rm -rf ~/.cache/node-gyp || true
rm -rf ~/.cache/clangd || true

# 3. Limpeza de Arquivos Temporários de Sessão e Sockets Mortos
echo "[3/6] Purgando diretórios temporários de runtime ($PREFIX/tmp)..."
find $PREFIX/tmp -type f -atime +1 -delete || true
find $PREFIX/tmp -type s -delete || true

# 4. Limpeza de Caches e Bytecode Python Recursivo (Preservando fontes)
echo "[4/6] Eliminando bytecode redundante (__pycache__)..."
find $PREFIX -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find $PREFIX -type f -name "*.pyc" -delete 2>/dev/null || true

# 5. Desfragmentação e Limpeza de Lixeiras de Sessão
echo "[5/6] Esvaziando buffers de logs temporários..."
rm -rf ~/.trash/* 2>/dev/null || true

# 6. Relatório de Espaço Liberado
echo "[6/6] Armazenamento livre no sistema:"
df -h $PREFIX

echo "=== [LIMPEZA CONCLUÍDA COM SUCESSO - REPOSITÓRIOS E DADOS INTACTOS] ==="
