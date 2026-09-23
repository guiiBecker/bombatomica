/* Gerado pelo transpilador FUT a partir da partida 'escopos' */
#include <stdio.h>
#include <string.h>

int main(void) {
    int camisa = 1;
    char estadio[256] = "Maracana";
    double media = 7 / 2;
    if (camisa <= 1) {
        char camisa[256] = "10 do Pele";
        printf("camisa interna: %s\n", camisa);
    }
    if (strcmp(estadio, "Morumbi") != 0) {
        snprintf(estadio, sizeof estadio, "%s", "Mineirao");
    }
    media = media + 0.5;
    printf("camisa externa: %d | estadio: %s | media: %g\n", camisa, estadio, media);
    printf("Voce disse \"golaco\"? 100%% sim!\n");
    return 0;
}
