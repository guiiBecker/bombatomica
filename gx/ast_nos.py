"""Nós da Árvore Sintática Abstrata (AST).

A AST guarda apenas o que importa para a semântica e a geração de código:
pontuação ('!', '(', ')', ',') e palavras-chave desaparecem; a precedência dos
operadores fica codificada na forma da árvore (quem está mais fundo é avaliado
primeiro).

O campo `tipo` dos nós de expressão é preenchido pela análise semântica.
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class No:
    linha: int = field(default=0, kw_only=True)


# ------------------------------------------------------------- estrutura
@dataclass
class Programa(No):
    nome: str
    corpo: List[No]


@dataclass
class Bloco(No):
    instrucoes: List[No]


# ------------------------------------------------------------ instruções
@dataclass
class Declaracao(No):
    tipo_var: str               # 'ATK' | 'FUSAO' | 'CARTA'
    nome: str
    valor: Optional[No] = None


@dataclass
class Atribuicao(No):
    nome: str
    valor: No


@dataclass
class Leitura(No):
    nomes: List[str]
    linhas: List[int] = field(default_factory=list)
    tipos: List[str] = field(default_factory=list)   # anotado pela semântica


@dataclass
class Escrita(No):
    itens: List[No]


@dataclass
class Se(No):
    condicao: No
    entao: Bloco
    senao: Optional[Bloco] = None


@dataclass
class Enquanto(No):
    condicao: No
    corpo: Bloco


# ------------------------------------------------------------ expressões
@dataclass
class Relacional(No):
    op: str
    esq: No
    dir: No
    tipo: Optional[str] = None


@dataclass
class Binaria(No):
    op: str
    esq: No
    dir: No
    tipo: Optional[str] = None


@dataclass
class Negativo(No):
    expr: No
    tipo: Optional[str] = None


@dataclass
class Variavel(No):
    nome: str
    tipo: Optional[str] = None


@dataclass
class NumInt(No):
    valor: str
    tipo: Optional[str] = "ATK"


@dataclass
class NumReal(No):
    valor: str
    tipo: Optional[str] = "FUSAO"


@dataclass
class Texto(No):
    valor: str                  # lexema com aspas e escapes, ex.: "Oi\n"
    tipo: Optional[str] = "CARTA"


# ------------------------------------------------------ impressão da AST
def formatar_ast(no, prefixo="", ultimo=True, raiz=True):
    """Desenha a AST em modo texto, no estilo do exemplo do enunciado."""
    linhas = []
    conector = "" if raiz else ("└─ " if ultimo else "├─ ")
    linhas.append(prefixo + conector + _rotulo(no))
    filhos = _filhos(no)
    novo_prefixo = prefixo + ("" if raiz else ("   " if ultimo else "│  "))
    for i, filho in enumerate(filhos):
        linhas.extend(formatar_ast(filho, novo_prefixo, i == len(filhos) - 1, False))
    return linhas


class _Rotulo:
    """Nó sintético usado só para desenhar rótulos como 'Então' e 'Senão'."""

    def __init__(self, texto, filhos):
        self.texto = texto
        self.filhos = filhos


def _expr(no):
    if isinstance(no, (Binaria, Relacional)):
        return f"({_expr(no.esq)} {no.op} {_expr(no.dir)})"
    if isinstance(no, Negativo):
        return f"(-{_expr(no.expr)})"
    if isinstance(no, Variavel):
        return no.nome
    if isinstance(no, (NumInt, NumReal, Texto)):
        return no.valor
    return "?"


def _rotulo(no):
    if isinstance(no, _Rotulo):
        return no.texto
    if isinstance(no, Programa):
        return f"Programa({no.nome})"
    if isinstance(no, Declaracao):
        valor = f", {_expr(no.valor)}" if no.valor else ""
        return f"Declaracao({no.tipo_var}, {no.nome}{valor})"
    if isinstance(no, Atribuicao):
        return f"Atrib({no.nome}, {_expr(no.valor)})"
    if isinstance(no, Leitura):
        return f"Leitura({', '.join(no.nomes)})"
    if isinstance(no, Escrita):
        return f"Escrita({', '.join(_expr(i) for i in no.itens)})"
    if isinstance(no, Se):
        return f"Se{_expr(no.condicao)}"
    if isinstance(no, Enquanto):
        return f"Enquanto{_expr(no.condicao)}"
    return type(no).__name__


def _filhos(no):
    if isinstance(no, _Rotulo):
        return no.filhos
    if isinstance(no, Programa):
        return no.corpo
    if isinstance(no, Se):
        filhos = [_Rotulo("Então", no.entao.instrucoes)]
        if no.senao is not None:
            filhos.append(_Rotulo("Senão", no.senao.instrucoes))
        return filhos
    if isinstance(no, Enquanto):
        return no.corpo.instrucoes
    return []
