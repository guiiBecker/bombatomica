// ESPERADO: ERRO SINTÁTICO
// Teste extra: bloco aberto com JOGADA e nunca fechado com FIM_JOGADA
APITO_INICIAL erro
    ESCALO GOL minutos <- 90!
    PRESSAO (minutos > 0)
    JOGADA
        minutos <- minutos - 1!
APITO_FINAL
