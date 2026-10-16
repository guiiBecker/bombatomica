// ESPERADO: ERRO LÉXICO
/* Teste léxico 2: erros léxicos propositais.
   Cada linha mistura tokens válidos com um erro. O analisador deve
   reportar todos, com linha, coluna e lexema, sem parar no primeiro. */
APITO_INICIAL teste_lexico_erros
    ESCALO GOL gols <- 1 @ 2!               // caractere fora do alfabeto
    ESCALO GOL 9gols <- 3!                  // identificador começando com dígito
    ESCALO MEDIA a <- 1.2.3!                // mais de um ponto decimal
    ESCALO MEDIA b <- 12.!                  // ponto sem dígito depois
    ESCALO MEDIA c <- .5!                   // ponto sem dígito antes
    ESCALO MEDIA d <- 3.5kg!                // letra colada ao número
    ESCALO GOL ação <- 2!                   // letra acentuada em identificador
    gols = 5!                               // '=' isolado: atribuição é '<-'
    gols <- gols #$% 2!                     // sequência de inválidos: um erro só
    NARRO "escape \q invalido"!             // sequência de escape inválida
    // a linha abaixo abre aspas e não fecha
    NARRO "texto sem fechar!
    gols <- gols */ 2!                      // fim de comentário sem início
    NARRO "depois dos erros a analise continua"!
APITO_FINAL
/* comentário que nunca fecha
