# GX — linguagem temática Yu-Gi-Oh! GX → C

Transpilador da linguagem **GX** (inspirada no anime Yu-Gi-Oh! GX) para **C**,
desenvolvido para o Trabalho Prático 1 de Linguagens Formais e Compiladores (UNIJUÍ).

```
fonte .gx → LÉXICO → tokens → PARSER → AST → SEMÂNTICA → código C
```

## Pré-requisitos

- Python 3.10 ou superior (sem bibliotecas externas)
- `gcc` (ou `clang`) para compilar o C gerado; necessário só para `--executar` e para a verificação da suíte

## Uso

```bash
python3 gxc.py testes/02_valido_completo.gx                 # gera testes/02_valido_completo.c
python3 gxc.py testes/02_valido_completo.gx -o saida.c      # escolhe a saída
python3 gxc.py testes/01_valido_basico.gx --executar        # gera, compila e executa
python3 gxc.py testes/01_valido_basico.gx --tokens --arvore --ast --simbolos --stdout
python3 run_testes.py                                       # roda a suíte inteira
```

| Opção        | Mostra                                                     |
|--------------|------------------------------------------------------------|
| `--tokens`   | tabela de tokens (linha:coluna, categoria, lexema)          |
| `--arvore`   | árvore de derivação (todas as produções aplicadas)         |
| `--ast`      | árvore sintática abstrata                                  |
| `--simbolos` | tabela de símbolos (nome, tipo, nível de escopo, linha)    |
| `--stdout`   | o código C gerado no terminal                              |
| `--executar` | compila com gcc e executa o programa                        |

Compilação manual: `gcc -Wall -o duelo gerados/02_valido_completo.c && ./duelo`

## Exemplo

```
HORA_DO_DUELO primeiro_duelo
    INVOCO ATK lp <- 4000!
    FASE_DE_BATALHA (lp > 0)
    TURNO
        lp <- lp - 1000 * 2!
        DECLARO "LP restante: ", lp!
    FIM_TURNO
    ARMADILHA (lp < 0)
    TURNO
        DECLARO "Overkill!"!
    FIM_TURNO
    NEGADA
    TURNO
        DECLARO "Exato!"!
    FIM_TURNO
GOTCHA
```

## Resumo da linguagem

| GX                                   | Significado            | C gerado                 |
|--------------------------------------|------------------------|--------------------------|
| `HORA_DO_DUELO nome ... GOTCHA`      | programa               | `int main(void) {...}`   |
| `INVOCO ATK x <- 1!`                 | declaração inteiro     | `int x = 1;`             |
| `INVOCO FUSAO y <- 1.5!`             | declaração real        | `double y = 1.5;`        |
| `INVOCO CARTA s <- "Neos"!`          | declaração texto       | `char s[256] = "Neos";`  |
| `x <- x + 1!`                        | atribuição             | `x = x + 1;`             |
| `COMPRO x, s!`                       | entrada                | `scanf(...)` por variável|
| `DECLARO "x = ", x!`                 | saída (com `\n`)       | `printf("x = %d\n", x);` |
| `ARMADILHA (c) TURNO...FIM_TURNO NEGADA TURNO...FIM_TURNO` | if/else | `if (c) {...} else {...}` |
| `FASE_DE_BATALHA (c) TURNO...FIM_TURNO` | while               | `while (c) {...}`        |
| `// ...`                             | comentário             | (descartado)             |

## Estrutura

```
gxc.py              ponto de entrada (linha de comando)
run_testes.py       executa a suíte de testes
gx/lexer.py         analisador léxico (AFD manual, maior casamento)
gx/parser.py        analisador sintático LL(1) por descida recursiva + árvore de derivação
gx/ast_nos.py       nós da AST e impressão da árvore
gx/semantico.py     tabela de símbolos com escopos e verificação de tipos
gx/gerador_c.py     geração de C a partir da AST
gx/erros.py         erros léxicos, sintáticos e semânticos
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
| `06_valido_escopo_texto`      | escopo de TURNO, sombreamento, textos, `%` na saída    |
| `07_erro_lexico_igual`        | `=` isolado (atribuição em GX é `<-`)                  |
| `08_erro_sintatico_bloco`     | TURNO sem FIM_TURNO                                    |
