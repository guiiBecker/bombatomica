#!/usr/bin/env python3
"""futc — transpilador da linguagem FUT (tema futebol) para Python.

Pipeline:  fonte .fut -> LÉXICO -> tokens -> PARSER -> AST -> SEMÂNTICA -> Python

Uso:
    python3 futc.py programa.fut                 gera programa.py ao lado do fonte
    python3 futc.py programa.fut -o saida.py     escolhe o arquivo de saída
    python3 futc.py programa.fut --tokens        mostra a tabela de tokens
    python3 futc.py programa.fut --arvore        mostra a árvore de derivação
    python3 futc.py programa.fut --ast           mostra a AST
    python3 futc.py programa.fut --simbolos      mostra a tabela de símbolos
    python3 futc.py programa.fut --executar      gera e executa o programa
"""

import argparse
import os
import subprocess
import sys

from fut.ast_nos import formatar_ast
from fut.erros import ErroFUT, ErrosSemanticos
from fut.gerador_python import gerar_python
from fut.lexer import Lexer
from fut.parser import Parser
from fut.semantico import AnalisadorSemantico


def secao(titulo):
    print(f"\n=== {titulo} " + "=" * max(0, 60 - len(titulo)))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Transpilador FUT -> Python")
    ap.add_argument("fonte", help="arquivo .fut de entrada")
    ap.add_argument("-o", "--saida", help="arquivo .py de saída")
    ap.add_argument("--tokens", action="store_true", help="exibe os tokens reconhecidos")
    ap.add_argument("--arvore", action="store_true", help="exibe a árvore de derivação")
    ap.add_argument("--ast", action="store_true", help="exibe a AST")
    ap.add_argument("--simbolos", action="store_true", help="exibe a tabela de símbolos")
    ap.add_argument("--executar", action="store_true", help="executa o programa gerado")
    ap.add_argument("--stdout", action="store_true",
                    help="imprime o Python gerado no terminal")
    args = ap.parse_args(argv)

    with open(args.fonte, encoding="utf-8") as f:
        fonte = f.read()

    try:
        # 1. Análise léxica
        tokens = Lexer(fonte).tokenizar()
        if args.tokens:
            secao("TOKENS")
            print(f"{'LINHA:COL':<10} {'TOKEN':<16} LEXEMA")
            for t in tokens:
                print(f"{f'{t.linha}:{t.coluna}':<10} {t.tipo:<16} {t.lexema}")

        # 2. Análise sintática (constrói AST e árvore de derivação)
        parser = Parser(tokens)
        ast = parser.analisar()
        if args.arvore:
            secao("ÁRVORE DE DERIVAÇÃO")
            print("\n".join(parser.raiz_derivacao.formatar()))
        if args.ast:
            secao("AST")
            print("\n".join(formatar_ast(ast)))

        # 3. Análise semântica
        tabela = AnalisadorSemantico().analisar(ast)
        if args.simbolos:
            secao("TABELA DE SÍMBOLOS")
            print(f"{'NOME':<16} {'TIPO':<8} {'ESCOPO':<7} DECLARADA NA LINHA")
            for s in tabela.historico:
                print(f"{s.nome:<16} {s.tipo:<8} {s.nivel:<7} {s.linha}")

        # 4. Geração de código
        codigo = gerar_python(ast)
    except ErrosSemanticos as e:
        for erro in e.erros:
            print(erro, file=sys.stderr)
        print(f"\n{len(e.erros)} erro(s) semântico(s). Nenhum código foi gerado.", file=sys.stderr)
        return 1
    except ErroFUT as e:
        print(e, file=sys.stderr)
        print("\nCompilação interrompida. Nenhum código foi gerado.", file=sys.stderr)
        return 1

    saida = args.saida or os.path.splitext(args.fonte)[0] + ".py"
    with open(saida, "w", encoding="utf-8") as f:
        f.write(codigo)
    if args.stdout:
        secao("CÓDIGO PYTHON GERADO")
        print(codigo, end="")
    print(f"\nOK: {args.fonte} -> {saida}")

    if args.executar:
        return executar(saida)
    return 0


def executar(arquivo_py):
    secao("EXECUÇÃO")
    sys.stdout.flush()
    return subprocess.run([sys.executable, os.path.abspath(arquivo_py)]).returncode


if __name__ == "__main__":
    sys.exit(main())
