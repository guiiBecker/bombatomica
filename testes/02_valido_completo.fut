// ESPERADO: OK
// Teste 2: entrada/saída, condicional, repetição e precedência
APITO_INICIAL final_do_campeonato
    ESCALO NOME tecnico!
    ESCALO GOL minutos_restantes <- 90!
    ESCALO GOL ritmo!
    ESCALO GOL minuto <- 1!
    ESCALO MEDIA fator_torcida <- 1.5!

    NARRO "Nome do tecnico:"!
    RECEBO tecnico!
    NARRO "Ritmo do ataque:"!
    RECEBO ritmo!

    VAR (ritmo < 0)                 // ritmo negativo vira positivo (menos unário)
    JOGADA
        ritmo <- -ritmo!
    FIM_JOGADA

    // precedência: 2 + 3 * 4 = 14   e   (2 + 3) * 4 = 20
    ESCALO GOL sem_parenteses <- 2 + 3 * 4!
    ESCALO GOL com_parenteses <- (2 + 3) * 4!
    NARRO "2 + 3 * 4 = ", sem_parenteses, " | (2 + 3) * 4 = ", com_parenteses!

    PRESSAO (minutos_restantes > 0)
    JOGADA
        ESCALO GOL avanco <- ritmo + minuto * 10!   // escopo da JOGADA
        minutos_restantes <- minutos_restantes - avanco!
        NARRO "Lance ", minuto, ": avanco ", avanco, ", restam ", minutos_restantes!
        minuto <- minuto + 1!
    FIM_JOGADA

    VAR (minuto - 1 <= 2)
    JOGADA
        NARRO "Vitoria tranquila de ", tecnico, "! Que golaco!"!
    FIM_JOGADA
    IMPEDIDO
    JOGADA
        NARRO tecnico, " sofreu ate o apito: ", minuto - 1, " lances."!
    FIM_JOGADA

    VAR (tecnico == "Tite")
    JOGADA
        NARRO "Bonus da torcida: ", ritmo * fator_torcida!
    FIM_JOGADA
    IMPEDIDO
    JOGADA
        NARRO "Avanco medio por lance: ", (90 - minutos_restantes) / (minuto - 1)!
    FIM_JOGADA
APITO_FINAL
