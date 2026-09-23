/* Gerado pelo transpilador GX a partir do duelo 'duelo_na_academia' */
#include <stdio.h>
#include <string.h>

int main(void) {
    char duelista[256] = "";
    int lp_rival = 4000;
    int ataque = 0;
    int turno = 1;
    double multiplicador = 1.5;
    printf("Nome do duelista:\n");
    scanf(" %255[^\n]", duelista);
    printf("ATK do monstro:\n");
    scanf("%d", &ataque);
    if (ataque < 0) {
        ataque = -ataque;
    }
    int sem_parenteses = 2 + 3 * 4;
    int com_parenteses = (2 + 3) * 4;
    printf("2 + 3 * 4 = %d | (2 + 3) * 4 = %d\n", sem_parenteses, com_parenteses);
    while (lp_rival > 0) {
        int dano = ataque + turno * 100;
        lp_rival = lp_rival - dano;
        printf("Turno %d: dano %d, LP do rival = %d\n", turno, dano, lp_rival);
        turno = turno + 1;
    }
    if (turno - 1 <= 2) {
        printf("Vitoria rapida de %s! Gotcha!\n", duelista);
    } else {
        printf("%s venceu em %d turnos.\n", duelista, turno - 1);
    }
    if (strcmp(duelista, "Jaden") == 0) {
        printf("Bonus da Slifer Vermelho: %g\n", ataque * multiplicador);
    } else {
        printf("Dano medio por turno: %d\n", (4000 - lp_rival) / (turno - 1));
    }
    return 0;
}
