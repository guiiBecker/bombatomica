// ESPERADO: OK
// Teste 1: declaração, atribuição e saída
APITO_INICIAL primeira_partida
    ESCALO GOL gols_casa <- 3!
    ESCALO GOL gols_fora!
    ESCALO GOL saldo!
    ESCALO MEDIA posse_de_bola <- 62.5!
    ESCALO NOME artilheiro <- "Ronaldo Fenomeno"!

    gols_fora <- 1!
    saldo <- gols_casa - gols_fora!

    NARRO "Golaco de ", artilheiro, "!"!
    NARRO "Saldo da partida: ", saldo!
    NARRO "Gols ponderados pela posse: ", gols_casa * posse_de_bola!
APITO_FINAL
