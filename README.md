# FUT — linguagem temática de futebol → Python

Transpilador da linguagem **FUT** (inspirada na narração de uma partida de futebol) para
**Python**, desenvolvido para o Trabalho Prático 1 de Linguagens Formais e Compiladores (UNIJUÍ).

```
fonte .fut → LÉXICO → tokens → PARSER → AST → SEMÂNTICA → código Python
```

## Pré-requisitos

- Python 3.10 ou superior (sem bibliotecas externas). Nada além disso: o alvo da
  tradução é Python, então não há compilador externo envolvido.

## Uso

```bash
python3 futc.py testes/02_valido_completo.fut                 # gera testes/02_valido_completo.py
python3 futc.py testes/02_valido_completo.fut -o saida.py     # escolhe a saída
python3 futc.py testes/01_valido_basico.fut --executar        # gera e executa
python3 futc.py testes/01_valido_basico.fut --tokens --arvore --ast --simbolos --stdout
python3 run_testes.py                                         # roda a suíte inteira
```

| Opção        | Mostra                                                     |
|--------------|------------------------------------------------------------|
| `--tokens`   | tabela de tokens (linha:coluna, categoria, lexema)          |
| `--arvore`   | árvore de derivação (todas as produções aplicadas)         |
| `--ast`      | árvore sintática abstrata                                  |
| `--simbolos` | tabela de símbolos (nome, tipo, nível de escopo, linha)    |
| `--stdout`   | o código Python gerado no terminal                          |
| `--executar` | executa o programa gerado                                   |

Execução manual: `python3 gerados/02_valido_completo.py`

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

| FUT                                   | Significado            | Python gerado                 |
|---------------------------------------|------------------------|-------------------------------|
| `APITO_INICIAL nome ... APITO_FINAL`  | programa               | `def main(): ...`             |
| `ESCALO GOL x <- 1!`                  | declaração inteiro     | `x = 1`                       |
| `ESCALO MEDIA y <- 1.5!`              | declaração real        | `y = 1.5`                     |
| `ESCALO NOME s <- "Pele"!`            | declaração texto       | `s = "Pele"`                  |
| `x <- x + 1!`                         | atribuição             | `x = x + 1`                   |
| `RECEBO x!`                           | entrada                | `x = int(input())` (por tipo) |
| `NARRO "x = ", x!`                    | saída (com quebra)     | `print("x = %d" % (x,))`      |
| `VAR (c) JOGADA...FIM_JOGADA IMPEDIDO JOGADA...FIM_JOGADA` | if/else | `if c: ... else: ...` |
| `PRESSAO (c) JOGADA...FIM_JOGADA`     | while                  | `while c: ...`                |
| `// ...`                              | comentário             | (descartado)                  |

Tipos: `GOL` → `int`, `MEDIA` → `float`, `NOME` → `str`.

## Notas sobre o alvo Python

Dois pontos em que FUT e Python não coincidem, resolvidos em `fut/gerador_python.py`:

**Escopo.** Cada `JOGADA` abre um escopo em FUT, mas `if` e `while` não abrem escopo em
Python — uma variável interna sobrescreveria a externa de mesmo nome. O gerador renomeia as
declarações sombreadas, usando o símbolo que a análise semântica resolveu para cada uso:

```
ESCALO GOL camisa <- 1!               camisa = 1
VAR (camisa <= 1)                     if camisa <= 1:
JOGADA                                    camisa__1 = "10 do Pele"
    ESCALO NOME camisa <- "10 do Pele"!
FIM_JOGADA                            print("externa: %d" % (camisa,))   # 1
NARRO "externa: ", camisa!
```

**Divisão.** `GOL / GOL` é divisão inteira em FUT, truncada em direção ao zero
(`-7 / 2` dá `-3`). O Python não tem esse operador: `/` é real e `//` arredonda para baixo
(`-7 // 2` dá `-4`). O gerador então emite uma chamada à função de apoio `div_gol`, escrita
no topo do arquivo apenas nos programas que dividem inteiros:

```python
def div_gol(a, b):
    """Divisão inteira de FUT: trunca em direção ao zero (-7 / 2 = -3)."""
    q = a // b
    return q + 1 if q < 0 and q * b != a else q
```

Ela trabalha só com inteiros, então o resultado continua exato para valores grandes — o que
um `int(a / b)`, que passa por ponto flutuante, não garantiria. Divisão que envolva `MEDIA`
continua sendo o `/` do Python, que já é real.

Promoção `MEDIA <- GOL` (regra R3) vira uma chamada explícita a `float(...)` no código gerado.

## Estrutura

```
futc.py                ponto de entrada (linha de comando)
run_testes.py          executa a suíte de testes
fut/lexer.py           analisador léxico (AFD manual, maior casamento)
fut/parser.py          analisador sintático LL(1) por descida recursiva + árvore de derivação
fut/ast_nos.py         nós da AST e impressão da árvore
fut/semantico.py       tabela de símbolos com escopos, verificação de tipos e resolução de nomes
fut/gerador_python.py  geração de Python a partir da AST
fut/erros.py           erros léxicos, sintáticos e semânticos
testes/                01–05 (obrigatórios) e 06–08 (extras)
gerados/               código Python gerado para os programas válidos
```

## Suíte de testes

| Arquivo                       | Objetivo                                              |
|-------------------------------|-------------------------------------------------------|
| `01_valido_basico`            | declaração, atribuição e saída                        |
| `02_valido_completo`          | entrada/saída, if/else, while, precedência, menos unário |
| `03_erro_lexico`              | símbolo `@` não reconhecido                            |
| `04_erro_sintatico`           | declaração sem expressão após `<-`                     |
| `05_erro_semantico`           | não declarada, redeclaração, tipos incompatíveis       |
| `06_valido_escopo_texto`      | escopo de JOGADA, sombreamento, textos, `%` e divisão inteira |
| `07_erro_lexico_igual`        | `=` isolado (atribuição em FUT é `<-`)                 |
| `08_erro_sintatico_bloco`     | JOGADA sem FIM_JOGADA                                  |

Para os programas válidos a suíte gera o Python em `gerados/` e confere que ele compila.
