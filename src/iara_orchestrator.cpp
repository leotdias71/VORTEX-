#include <iostream>
#include <string>
#include <sqlite3.h>
#include <functional>
#include <sstream>
#include <iomanip>

std::string compute_hash(const std::string& input) {
    std::hash<std::string> hasher;
    std::stringstream ss;
    ss << std::hex << std::setw(16) << std::setfill('0') << hasher(input);
    return ss.str();
}

int main(int argc, char* argv[]) {
    const char* env_prefix = std::getenv("PREFIX");
    std::string base_dir = env_prefix ? std::string(env_prefix) + "/opt/sistema_comercial" : "/data/data/com.termux/files/usr/opt/sistema_comercial";
    std::string db_path = base_dir + "/db/iara_core.db";

    sqlite3* db;
    if (sqlite3_open(db_path.c_str(), &db) != SQLITE_OK) {
        std::cerr << "[ERRO-C++] Falha ao abrir SQLite: " << sqlite3_errmsg(db) << std::endl;
        return 1;
    }

    const char* init_sql =
        "PRAGMA journal_mode=WAL;"
        "PRAGMA synchronous=NORMAL;"
        "CREATE TABLE IF NOT EXISTS state_registry ("
        "  hash_id TEXT PRIMARY KEY,"
        "  vetor TEXT NOT NULL,"
        "  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP"
        ");"
        "CREATE TABLE IF NOT EXISTS osint_intel ("
        "  id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,"
        "  alvo TEXT NOT NULL,"
        "  tipo TEXT NOT NULL,"
        "  dado TEXT NOT NULL"
        ");";

    char* err_msg = nullptr;
    if (sqlite3_exec(db, init_sql, nullptr, nullptr, &err_msg) != SQLITE_OK) {
        std::cerr << "[ERRO-SQL] " << err_msg << std::endl;
        sqlite3_free(err_msg);
        sqlite3_close(db);
        return 1;
    }

    std::string vetor_atual = (argc > 1) ? argv[1] : "VORTEX_4_1_CORE_SYNC";
    std::string hash_id = compute_hash(vetor_atual);

    std::string check_sql = "SELECT COUNT(*) FROM state_registry WHERE hash_id = '" + hash_id + "';";
    sqlite3_stmt* stmt;
    int exists = 0;

    if (sqlite3_prepare_v2(db, check_sql.c_str(), -1, &stmt, nullptr) == SQLITE_OK) {
        if (sqlite3_step(stmt) == SQLITE_ROW) {
            exists = sqlite3_column_int(stmt, 0);
        }
        sqlite3_finalize(stmt);
    }

    if (exists > 0) {
        std::cout << "[IARA-C++] Verificacao de Idempotencia -> JA_GRAVADO: SIM | Hash: " << hash_id << " | Vetor: " << vetor_atual << std::endl;
    } else {
        std::string ins_sql = "INSERT INTO state_registry (hash_id, vetor) VALUES ('" + hash_id + "', '" + vetor_atual + "');";
        sqlite3_exec(db, ins_sql.c_str(), nullptr, nullptr, nullptr);
        std::cout << "[IARA-C++] Verificacao de Idempotencia -> JA_GRAVADO: NAO -> GRAVADO_AGORA: SIM | Hash: " << hash_id << std::endl;
    }

    const char* queue_sql = "SELECT id, agente_destino, vetor FROM ipc_queue WHERE status = 'PENDING' LIMIT 10;";
    if (sqlite3_prepare_v2(db, queue_sql, -1, &stmt, nullptr) == SQLITE_OK) {
        int count = 0;
        while (sqlite3_step(stmt) == SQLITE_ROW) {
            int id = sqlite3_column_int(stmt, 0);
            const unsigned char* agente = sqlite3_column_text(stmt, 1);
            const unsigned char* vetor = sqlite3_column_text(stmt, 2);
            std::cout << "[IPC-DISPATCH] Tarefa #" << id << " | Agente: " << agente << " | Vetor: " << vetor << std::endl;
            count++;
        }
        if (count == 0) {
            std::cout << "[IPC-DISPATCH] Fila limpa. Nenhuma tarefa pendente." << std::endl;
        }
        sqlite3_finalize(stmt);
    }

    sqlite3_close(db);
    return 0;
}
