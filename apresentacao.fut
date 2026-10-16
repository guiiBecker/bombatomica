/* Demonstração: resumo de uma partida
   Lê o placar, narra cada gol e comenta o resultado
   usando os operadores lógicos E, OU e NAO. */
APITO_INICIAL resumo_da_partida
    ESCALO NOME time!
    ESCALO GOL gols!
    ESCALO GOL sofridos!
    ESCALO GOL gol_atual <- 1!
    ESCALO MEDIA aproveitamento!

    NARRO "Qual time jogou?"!
    RECEBO time!
    NARRO "Quantos gols o ", time, " marcou?"!
    RECEBO gols!
    NARRO "Quantos gols o ", time, " sofreu?"!
    RECEBO sofridos!

    NARRO ""!
    NARRO "Placar final: ", time, " ", gols, " x ", sofridos, " adversário"!

    // PRESSAO: narra cada gol marcado
    PRESSAO (gol_atual <= gols)
    JOGADA
        NARRO "GOOOL número ", gol_atual, " do ", time, "!"!
        gol_atual <- gol_atual + 1!
    FIM_JOGADA

    // MEDIA: fatia dos gols da partida que foi do time
    VAR (gols + sofridos > 0)
    JOGADA
        aproveitamento <- gols * 100.0 / (gols + sofridos)!
        NARRO "O ", time, " fez ", aproveitamento, "% dos gols do jogo."!
    FIM_JOGADA

    // E: as duas condições precisam ser verdadeiras
    VAR (gols > sofridos E sofridos == 0)
    JOGADA
        NARRO "Vitória sem sofrer gol!"!
    FIM_JOGADA

    // OU: basta uma das condições ser verdadeira
    VAR (gols - sofridos >= 3 OU sofridos - gols >= 3)
    JOGADA
        NARRO "Foi goleada!"!
    FIM_JOGADA

    // NAO: inverte a condição
    VAR (NAO (gols < sofridos))
    JOGADA
        NARRO "O ", time, " não perdeu!"!
    FIM_JOGADA
    IMPEDIDO
    JOGADA
        NARRO "Derrota do ", time, "..."!
    FIM_JOGADA
APITO_FINAL
