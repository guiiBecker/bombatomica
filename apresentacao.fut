// Demonstração: narração de uma final
APITO_INICIAL final_da_copa
    ESCALO NOME time!
    ESCALO GOL gols!
    ESCALO GOL sofridos!
    ESCALO GOL minuto <- 0!
    ESCALO MEDIA gols_por_tempo!

    NARRO "Qual time entra em campo?"!
    RECEBO time!
    NARRO "Quantos gols o ", time, " marcou?"!
    RECEBO gols!
    NARRO "Quantos gols o ", time, " sofreu?"!
    RECEBO sofridos!

    PRESSAO (minuto < 90)
    JOGADA
        minuto <- minuto + 30!
        NARRO "Minuto ", minuto, ": segue o jogo!"!
    FIM_JOGADA

    gols_por_tempo <- gols / 2.0!
    NARRO "Media de gols por tempo: ", gols_por_tempo!

    // E: as duas condições precisam ser verdadeiras
    VAR (gols >= 3 E sofridos == 0)
    JOGADA
        NARRO "GOLEADA sem sofrer gol!"!
    FIM_JOGADA

    // OU: basta uma das condições ser verdadeira
    VAR (gols >= 3 OU sofridos >= 3)
    JOGADA
        NARRO "Jogo cheio de gols!"!
    FIM_JOGADA

    // NAO: inverte a condição
    VAR (NAO (gols < sofridos))
    JOGADA
        NARRO "O ", time, " nao perdeu!"!
    FIM_JOGADA
    IMPEDIDO
    JOGADA
        NARRO "Derrota do ", time, "..."!
    FIM_JOGADA
APITO_FINAL
