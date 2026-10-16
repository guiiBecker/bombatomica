// ESPERADO: OK
// Teste extra: escopo de JOGADA, sombreamento, textos e maior casamento
APITO_INICIAL escopos
    ESCALO GOL camisa <- 1!
    ESCALO NOME estadio <- "Maracana"!
    ESCALO MEDIA media <- 7 / 2!        // GOL / GOL = GOL (3), promovido a MEDIA
    ESCALO GOL recuo <- -7 / 2!         // divisao inteira trunca para zero: -3

    VAR (camisa<=1)                     // '<=' reconhecido por maior casamento
    JOGADA
        ESCALO NOME camisa <- "10 do Pele"!   // sombreia a 'camisa' externa
        NARRO "camisa interna: ", camisa!
    FIM_JOGADA

    VAR (estadio != "Morumbi")
    JOGADA
        estadio <- "Mineirao"!
    FIM_JOGADA

    media <- media + 0.5!
    NARRO "camisa externa: ", camisa, " | estadio: ", estadio, " | media: ", media!
    NARRO "recuo: ", recuo!
    NARRO "Voce disse \"golaco\"? 100% sim!"!
APITO_FINAL
