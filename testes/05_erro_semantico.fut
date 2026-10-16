// ESPERADO: ERRO SEMÂNTICO
// Teste 5: uso sem declaração, redeclaração e tipos incompatíveis
APITO_INICIAL partida_invalida
    ESCALO GOL gols <- 3!
    ESCALO MEDIA media <- 1.5!
    ESCALO NOME jogador <- "Garrincha"!

    faltas <- 10!                 // R1: 'faltas' não foi declarada
    ESCALO GOL gols <- 7!         // R2: 'gols' já declarada neste escopo
    gols <- gols * media!         // R3: GOL <- MEDIA
    gols <- jogador + 1!          // R4: aritmética com NOME
    VAR (jogador > gols)          // R5: NOME comparado com GOL
    JOGADA
        NARRO "nunca"!
    FIM_JOGADA
APITO_FINAL
