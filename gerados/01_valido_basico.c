/* Gerado pelo transpilador GX a partir do duelo 'primeiro_duelo' */
#include <stdio.h>
#include <string.h>

int main(void) {
    int lp_jaden = 4000;
    int dano = 0;
    double bonus_campo = 1.5;
    char heroi[256] = "Elemental HERO Flame Wingman";
    dano = 2100;
    lp_jaden = lp_jaden - dano;
    printf("Invoco %s!\n", heroi);
    printf("LP do Jaden apos o ataque: %d\n", lp_jaden);
    printf("Ataque com bonus de campo: %g\n", dano * bonus_campo);
    return 0;
}
