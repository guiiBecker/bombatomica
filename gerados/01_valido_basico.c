/* Gerado pelo transpilador FUT a partir da partida 'primeira_partida' */
#include <stdio.h>
#include <string.h>

int main(void) {
    int gols_casa = 3;
    int gols_fora = 0;
    int saldo = 0;
    double posse_de_bola = 62.5;
    char artilheiro[256] = "Ronaldo Fenomeno";
    gols_fora = 1;
    saldo = gols_casa - gols_fora;
    printf("Golaco de %s!\n", artilheiro);
    printf("Saldo da partida: %d\n", saldo);
    printf("Gols ponderados pela posse: %g\n", gols_casa * posse_de_bola);
    return 0;
}
