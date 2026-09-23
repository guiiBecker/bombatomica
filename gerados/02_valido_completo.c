/* Gerado pelo transpilador FUT a partir da partida 'final_do_campeonato' */
#include <stdio.h>
#include <string.h>

int main(void) {
    char tecnico[256] = "";
    int minutos_restantes = 90;
    int ritmo = 0;
    int minuto = 1;
    double fator_torcida = 1.5;
    printf("Nome do tecnico:\n");
    scanf(" %255[^\n]", tecnico);
    printf("Ritmo do ataque:\n");
    scanf("%d", &ritmo);
    if (ritmo < 0) {
        ritmo = -ritmo;
    }
    int sem_parenteses = 2 + 3 * 4;
    int com_parenteses = (2 + 3) * 4;
    printf("2 + 3 * 4 = %d | (2 + 3) * 4 = %d\n", sem_parenteses, com_parenteses);
    while (minutos_restantes > 0) {
        int avanco = ritmo + minuto * 10;
        minutos_restantes = minutos_restantes - avanco;
        printf("Lance %d: avanco %d, restam %d\n", minuto, avanco, minutos_restantes);
        minuto = minuto + 1;
    }
    if (minuto - 1 <= 2) {
        printf("Vitoria tranquila de %s! Que golaco!\n", tecnico);
    } else {
        printf("%s sofreu ate o apito: %d lances.\n", tecnico, minuto - 1);
    }
    if (strcmp(tecnico, "Tite") == 0) {
        printf("Bonus da torcida: %g\n", ritmo * fator_torcida);
    } else {
        printf("Avanco medio por lance: %d\n", (90 - minutos_restantes) / (minuto - 1));
    }
    return 0;
}
