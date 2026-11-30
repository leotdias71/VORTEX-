import os, re, sys, json, socket, sqlite3, datetime, urllib.request, urllib.error

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DB_PATH = os.path.join(BASE_DIR, "db", "iara_core.db")

PATTERNS = {
    "EXPOSED_KEY": re.compile(r"(api_key|secret|token|password)\s*=\s*['\"][A-Za-z0-9_\-]{12,}['\"]", re.IGNORECASE),
    "UNSAFE_EVAL": re.compile(r"\b(eval|exec)\s*\("),
    "SHELL_TRUE": re.compile(r"shell\s*=\s*True")
}

def run_devsecops_scan():
    conn = sqlite3.connect(DB_PATH)
    ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
    findings = 0
    for root, _, files in os.walk(BASE_DIR):
        for fname in files:
            fpath = os.path.join(root, fname)
            st_mode = oct(os.stat(fpath).st_mode)[-3:]
            if st_mode == "777":
                os.chmod(fpath, 0o700)
                conn.execute("INSERT INTO audit_logs (timestamp, agente, severidade, alvo, detalhe) VALUES (?, ?, ?, ?, ?)",
                             (ts, "AOSTJ", "ALTA", fpath, "Permissao 777 corrigidamkdir -p "$PREFIX/opt/sistema_comercial/"{src,bin,db,shorts,logs} && \

cat << 'EOF' > "$PREFIX/opt/sistema_comercial/src/iara_orchestrator.cpp"
#include <iostream>
#include <string>
#include <cstdlib>
#include <sys/wait.h>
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

std::string diagnose_exit_code(int code) {
    switch (code) {
        case 0:   return "SUCESSO_OPERACIONAL";
        case 1:   return "ERRO_GERAL_SINTAXE_OU_EXCECAO";
        case 2:   return "USO_INCORRETO_DE_COMANDO_SHELL";
        case 126: return "PERMISSAO_NEGADA_EXECUCAO (Aplicar chmod 700)";
        case 127: return "COMANDO_NAO_ENCONTRADO_NO_PATH (Verificar pkg install)";
        case 130: return "INTERROMPIDO_PELO_OPERADOR (SIGINT)";
        case 137: return "ENCERRADO_POR_FALTA_DE_MEMORIA_RAM (SIGKILL / Android LMK)";
        case 139: return "FALHA_DE_SEGMENTACAO_MEMORIA (SIGSEGV)";
        default:  return "CODIGO_DE_ERRO_NAO_MAPEADO_" + std::to_string(code);
    }
}

std::string escape_sql(const std::string& s) {
    std::string out;
    for (char c : s) {
        if (c == '\'') out += "''";
        else out += c;
    }
    return out;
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
        "CREATE TABLE IF NOT EXISTS apdve_incidents ("
        "  id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,"
        "  comando TEXT NOT NULL,"
        "  exit_code INTEGER NOT NULL,"
        "  diagnostico TEXT NOT NULL"
        ");";

    char* err_msg = nullptr;
    if (sqlite3_exec(db, init_sql, nullptr, nullptr, &err_msg) != SQLITE_OK) {
        std::cerr << "[ERRO-SQL] " << err_msg << std::endl;
        sqlite3_free(err_msg);
        sqlite3_close(db);
        return 1;
    }

    std::string modo = (argc > 1) ? argv[1] : "SYNC";

    if (modo == "EXEC" && argc > 2) {
        std::string cmd = argv[2];
        int raw_status = std::system(cmd.c_str());
        int exit_code = WIFEXITED(raw_status) ? WEXITSTATUS(raw_status) : -1;
        std::string diag = diagnose_exit_code(exit_code);

        if (exit_code != 0) {
            std::string log_sql = "INSERT INTO apdve_incidents (comando, exit_code, diagnostico) VALUES ('" +
                                  escape_sql(cmd) + "', " + std::to_string(exit_code) + ", '" + escape_sql(diag) + "');";
            sqlite3_exec(db, log_sql.c_str(), nullptr, nullptr, nullptr);
            std::cout << "[APDVE-ALERTA] Falha interceptada | ExitCode: " << exit_code << " | Diagnostico: " << diag << std::endl;
        } else {
            std::cout << "[APDVE-OK] Execucao concluida sem erros (ExitCode: 0)." << std::endl;
        }
    } else {
        std::string hash_id = compute_hash(modo);
        std::string check_sql = "SELECT COUNT(*) FROM state_registry WHERE hash_id = '" + hash_id + "';";
        sqlite3_stmt* stmt;
        int exists = 0;

        if (sqlite3_prepare_v2(db, check_sql.c_str(), -1, &stmt, nullptr) == SQLITE_OK) {
            if (sqlite3_step(stmt) == SQLITE_ROW) exists = sqlite3_column_int(stmt, 0);
            sqlite3_finalize(stmt);
        }

        if (exists > 0) {
            std::cout << "[IARA-C++] Idempotencia -> JA_GRAVADO: SIM | Hash: " << hash_id << " | Vetor: " << modo << std::endl;
        } else {
            std::string ins_sql = "INSERT INTO state_registry (hash_id, vetor) VALUES ('" + hash_id + "', '" + escape_sql(modo) + "');";
            sqlite3_exec(db, ins_sql.c_str(), nullptr, nullptr, nullptr);
            std::cout << "[IARA-C++] Idempotencia -> JA_GRAVADO: NAO -> GRAVADO_AGORA: SIM | Hash: " << hash_id << std::endl;
        }
    }

    sqlite3_close(db);
    return 0;
}
