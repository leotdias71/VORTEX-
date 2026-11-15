#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_BUFFER 512

typedef struct {
    int is_vulnerable;
    char vulnerability_type[64];
    int line_number;
} SecurityCheckResult;

SecurityCheckResult inspect_line_security(const char *line, int line_num) {
    SecurityCheckResult res = {0, "", line_num};
    if (strstr(line, "strcpy(") || strstr(line, "strcat(")) {
        res.is_vulnerable = 1;
        strcpy(res.vulnerability_type, "BUFFER_OVERFLOW_UNBOUNDED_COPY");
    } else if (strstr(line, "gets(")) {
        res.is_vulnerable = 1;
        strcpy(res.vulnerability_type, "CRITICAL_GETS_DEPRECATED");
    } else if (strstr(line, "system(") && !strstr(line, "sanitized")) {
        res.is_vulnerable = 1;
        strcpy(res.vulnerability_type, "COMMAND_INJECTION_RISK");
    }
    return res;
}

int main(int argc, char *argv[]) {
    if (argc < 2) {
        printf("{\"status\": \"error\", \"message\": \"Arquivo fonte não fornecido\"}\n");
        return 1;
    }
    FILE *f = fopen(argv[1], "r");
    if (!f) {
        printf("{\"status\": \"error\", \"message\": \"Falha ao abrir arquivo\"}\n");
        return 1;
    }
    char buffer[MAX_BUFFER];
    int line_num = 0;
    int found_issues = 0;
    printf("{\"status\": \"success\", \"target\": \"%s\", \"findings\": [", argv[1]);
    while (fgets(buffer, sizeof(buffer), f)) {
        line_num++;
        SecurityCheckResult check = inspect_line_security(buffer, line_num);
        if (check.is_vulnerable) {
            if (found_issues > 0) printf(",");
            printf("{\"line\": %d, \"type\": \"%s\"}", check.line_number, check.vulnerability_type);
            found_issues++;
        }
    }
    fclose(f);
    printf("], \"total_issues\": %d}\n", found_issues);
    return 0;
}
