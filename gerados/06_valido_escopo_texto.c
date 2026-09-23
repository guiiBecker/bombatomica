/* Gerado pelo transpilador GX a partir do duelo 'escopos' */
#include <stdio.h>
#include <string.h>

int main(void) {
    int carta = 1;
    char dormitorio[256] = "Slifer Vermelho";
    double media = 7 / 2;
    if (carta <= 1) {
        char carta[256] = "Neos";
        printf("carta interna: %s\n", carta);
    }
    if (strcmp(dormitorio, "Obelisco Azul") != 0) {
        snprintf(dormitorio, sizeof dormitorio, "%s", "Ra Amarelo");
    }
    media = media + 0.5;
    printf("carta externa: %d | dormitorio: %s | media: %g\n", carta, dormitorio, media);
    printf("Voce disse \"Gotcha\"? 100%% sim!\n");
    return 0;
}
