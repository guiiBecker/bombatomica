# FUT — linguagem temática de futebol → C

Transpilador da linguagem **FUT** (inspirada na narração de uma partida de futebol) para **C**,
desenvolvido para o Trabalho Prático 1 de Linguagens Formais e Compiladores (UNIJUÍ).

```
fonte .fut → LÉXICO → tokens → PARSER → AST → SEMÂNTICA → código C
```

## Pré-requisitos

- Python 3.10 ou superior (sem bibliotecas externas)
- `gcc` (ou `clang`) para compilar o C gerado; necessário só para `--executar` e para a verificação da suíte

## Uso

```bash
python3 futc.py testes/02_valido_completo.fut                 # gera testes/02_valido_completo.c
python3 futc.py testes/02_valido_completo.fut -o saida.c      # escolhe a saída
python3 futc.py testes/01_valido_basico.fut --executar        # gera, compila e executa
python3 futc.py testes/01_valido_basico.fut --tokens --arvore --ast --simbolos --stdout
python3 run_testes.py                                         # roda a suíte inteira
```

| Opção        | Mostra                                                     |
|--------------|------------------------------------------------------------|
| `--tokens`   | tabela de tokens (linha:coluna, categoria, lexema)          |
| `--arvore`   | árvore de derivação (todas as produções aplicadas)         |
| `--ast`      | árvore sintática abstrata                                  |
| `--simbolos` | tabela de símbolos (nome, tipo, nível de escopo, linha)    |
| `--stdout`   | o código C gerado no terminal                              |
| `--executar` | compila com gcc e executa o programa                        |

Compilação manual: `gcc -Wall -o jogo gerados/02_valido_completo.c && ./jogo`

## Exemplo

```
APITO_INICIAL primeira_partida
    ESCALO GOL minutos <- 90!
    PRESSAO (minutos > 0)
    JOGADA
        minutos <- minutos - 15 * 2!
        NARRO "Minutos restantes: ", minutos!
    FIM_JOGADA
    VAR (minutos < 0)
    JOGADA
        NARRO "Acrescimos!"!
    FIM_JOGADA
    IMPEDIDO
    JOGADA
        NARRO "No tempo certo!"!
    FIM_JOGADA
APITO_FINAL
```

## Resumo da linguagem

| FUT                                   | Significado            | C gerado                  |
|---------------------------------------|------------------------|---------------------------|
| `APITO_INICIAL nome ... APITO_FINAL`  | programa               | `int main(void) {...}`    |
| `ESCALO GOL x <- 1!`                  | declaração inteiro     | `int x = 1;`              |
| `ESCALO MEDIA y <- 1.5!`              | declaração real        | `double y = 1.5;`         |
| `ESCALO NOME s <- "Pele"!`            | declaração texto       | `char s[256] = "Pele";`   |
| `x <- x + 1!`                         | atribuição             | `x = x + 1;`              |
| `RECEBO x, s!`                        | entrada                | `scanf(...)` por variável |
| `NARRO "x = ", x!`                    | saída (com `\n`)       | `printf("x = %d\n", x);`  |
| `VAR (c) JOGADA...FIM_JOGADA IMPEDIDO JOGADA...FIM_JOGADA` | if/else | `if (c) {...} else {...}` |
| `PRESSAO (c) JOGADA...FIM_JOGADA`     | while                  | `while (c) {...}`         |
| `// ...`                              | comentário             | (descartado)              |

## Estrutura

```
futc.py             ponto de entrada (linha de comando)
run_testes.py       executa a suíte de testes
fut/lexer.py        analisador léxico (AFD manual, maior casamento)
fut/parser.py       analisador sintático LL(1) por descida recursiva + árvore de derivação
fut/ast_nos.py      nós da AST e impressão da árvore
fut/semantico.py    tabela de símbolos com escopos e verificação de tipos
fut/gerador_c.py    geração de C a partir da AST
fut/erros.py        erros léxicos, sintáticos e semânticos
testes/             01–05 (obrigatórios) e 06–08 (extras)
gerados/            código C gerado para os programas válidos
```

## Suíte de testes

| Arquivo                       | Objetivo                                              |
|-------------------------------|-------------------------------------------------------|
| `01_valido_basico`            | declaração, atribuição e saída                        |
| `02_valido_completo`          | entrada/saída, if/else, while, precedência, menos unário |
| `03_erro_lexico`              | símbolo `@` não reconhecido                            |
| `04_erro_sintatico`           | declaração sem expressão após `<-`                     |
| `05_erro_semantico`           | não declarada, redeclaração, tipos incompatíveis       |
| `06_valido_escopo_texto`      | escopo de JOGADA, sombreamento, textos, `%` na saída   |
| `07_erro_lexico_igual`        | `=` isolado (atribuição em FUT é `<-`)                 |
| `08_erro_sintatico_bloco`     | JOGADA sem FIM_JOGADA                                  |
