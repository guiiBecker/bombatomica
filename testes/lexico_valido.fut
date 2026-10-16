// ESPERADO: OK
/* Teste léxico 1: programa válido que usa todas as categorias de token.
   Cobre todas as palavras reservadas, identificadores, números inteiros e
   reais, textos com sequências de escape, os operadores aritméticos,
   relacionais, lógicos e de atribuição, os delimitadores e os dois tipos
   de comentário. */
APITO_INICIAL teste_lexico_valido
    // declarações: ESCALO, os três tipos, '<-' e o terminador '!'
    ESCALO GOL gols <- 10!
    ESCALO GOL _reserva2 <- 0!
    ESCALO MEDIA nota <- 7.25!
    ESCALO NOME jogador <- "Pele"!
    ESCALO NOME aviso <- "aspas \"dentro\", barra \\, tab\te quebra\n"!
    ESCALO GOL VARIAVEL <- 1!       // prioridade: VARIAVEL é ID, não VAR

    RECEBO gols, _reserva2!

    // aritméticos: + - * / e o menos unário
    gols <- (gols + 2) * 3 - 4 / 2!
    _reserva2 <- -_reserva2 + VARIAVEL!
    nota <- nota * 2.0!

    // relacionais e lógicos: == != < > <= >= E OU NAO
    VAR (gols == 10 E jogador != "Zico")
    JOGADA
        NARRO "gols: ", gols, " | nota: ", nota!
    FIM_JOGADA
    IMPEDIDO
    JOGADA
        NARRO aviso!
    FIM_JOGADA

    PRESSAO (gols > 0 E NAO (nota <= 5.0))
    JOGADA
        gols <- gols - 1!
    FIM_JOGADA

    VAR (gols < 3 OU _reserva2 >= 1)
    JOGADA
        NARRO "fim do teste"!
    FIM_JOGADA
APITO_FINAL
