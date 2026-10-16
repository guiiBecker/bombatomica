"""Nós da Árvore Sintática Abstrata (AST).

A AST guarda apenas o que importa para a semântica e a geração de código:
pontuação ('!', '(', ')', ',') e palavras-chave desaparecem; a precedência dos
operadores fica codificada na forma da árvore (quem está mais fundo é avaliado
primeiro).

Os campos `tipo` (nós de expressão) e `simbolo` (nós que mencionam variáveis)
são preenchidos pela análise semântica.
"""

from dataclasses import dataclass, field
from typing import List, Optional


class No:
    """Base de todos os nós.

    `linha` não é campo desta classe: cada subclasse a declara por último, com
    default, para que campos obrigatórios possam vir antes (a alternativa,
    `kw_only=True`, só existe a partir do Python 3.10).
    """

    linha: int = 0


# ------------------------------------------------------------- estrutura
@dataclass
class Programa(No):
    nome: str
    corpo: List[No]
    linha: int = 0


@dataclass
class Bloco(No):
    instrucoes: List[No]
    linha: int = 0


# ------------------------------------------------------------ instruções
@dataclass
class Declaracao(No):
    tipo_var: str               # 'GOL' | 'MEDIA' | 'NOME'
    nome: str
    valor: Optional[No] = None
    simbolo: Optional[object] = None    # Simbolo, anotado pela semântica
    linha: int = 0


@dataclass
class Atribuicao(No):
    nome: str
    valor: No
    simbolo: Optional[object] = None    # Simbolo, anotado pela semântica
    linha: int = 0


@dataclass
class Leitura(No):
    nomes: List[str]
    linhas: List[int] = field(default_factory=list)
    simbolos: List[object] = field(default_factory=list)   # anotado pela semântica
    linha: int = 0


@dataclass
class Escrita(No):
    itens: List[No]
    linha: int = 0


@dataclass
class Se(No):
    condicao: No
    entao: Bloco
    senao: Optional[Bloco] = None
    linha: int = 0


@dataclass
class Enquanto(No):
    condicao: No
    corpo: Bloco
    linha: int = 0


# ------------------------------------------------------------ expressões
@dataclass
class Relacional(No):
    op: str
    esq: No
    dir: No
    tipo: Optional[str] = None
    linha: int = 0


@dataclass
class Logica(No):
    op: str                     # 'E' | 'OU'
    esq: No
    dir: No
    tipo: Optional[str] = None
    linha: int = 0


@dataclass
class Nao(No):
    expr: No
    tipo: Optional[str] = None
    linha: int = 0


@dataclass
class Binaria(No):
    op: str
    esq: No
    dir: No
    tipo: Optional[str] = None
    linha: int = 0


@dataclass
class Negativo(No):
    expr: No
    tipo: Optional[str] = None
    linha: int = 0


@dataclass
class Variavel(No):
    nome: str
    tipo: Optional[str] = None
    simbolo: Optional[object] = None    # Simbolo, anotado pela semântica
    linha: int = 0


@dataclass
class NumInt(No):
    valor: str
    tipo: Optional[str] = "GOL"
    linha: int = 0


@dataclass
class NumReal(No):
    valor: str
    tipo: Optional[str] = "MEDIA"
    linha: int = 0


@dataclass
class Texto(No):
    valor: str                  # lexema com aspas e escapes, ex.: "Oi\n"
    tipo: Optional[str] = "NOME"
    linha: int = 0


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
    if isinstance(no, (Binaria, Relacional, Logica)):
        return f"({_expr(no.esq)} {no.op} {_expr(no.dir)})"
    if isinstance(no, Negativo):
        return f"(-{_expr(no.expr)})"
    if isinstance(no, Nao):
        return f"(NAO {_expr(no.expr)})"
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
        return f"Se{_cond(no.condicao)}"
    if isinstance(no, Enquanto):
        return f"Enquanto{_cond(no.condicao)}"
    return type(no).__name__


def _cond(no):
    """Condição sempre entre parênteses, mesmo quando é um átomo (ex.: 'x')."""
    texto = _expr(no)
    return texto if texto.startswith("(") else f"({texto})"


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
