"""Geração de código Python a partir da AST já validada semanticamente.

O gerador percorre a AST (padrão visitor) e emite Python para cada nó. Não há
substituição textual: expressões são reconstruídas a partir da forma da árvore,
e os parênteses são inseridos apenas onde a precedência do Python exige para
preservar a estrutura da AST.

Mapeamento de tipos:
    GOL   -> int
    MEDIA -> float
    NOME  -> str

Dois pontos em que o Python não acompanha FUT de graça, e que por isso são
tratados aqui usando o que a análise semântica anotou na AST:

  * Escopo. Cada JOGADA abre um escopo em FUT, mas `if` e `while` não abrem
    escopo em Python — uma variável interna que sombreia outra externa
    sobrescreveria a de fora. O gerador então renomeia as declarações
    sombreadas ('camisa' -> 'camisa__1'), guiando-se pelo campo `simbolo`,
    que diz a qual declaração cada uso se refere.
  * Divisão. GOL / GOL é divisão inteira em FUT, então vira '//'; qualquer
    divisão que envolva MEDIA vira '/', que em Python já é real.
"""

import keyword

from . import ast_nos as A

VALOR_PADRAO = {"GOL": "0", "MEDIA": "0.0", "NOME": '""'}
FORMATO = {"GOL": "%d", "MEDIA": "%g", "NOME": "%s"}
LEITURA = {"GOL": "int(input())", "MEDIA": "float(input())", "NOME": "input()"}
PRECEDENCIA = {"+": 1, "-": 1, "*": 2, "/": 2}

# Identificadores válidos em FUT mas proibidos (palavras reservadas) ou
# perigosos (nomes que o próprio código gerado chama) em Python
RESERVADAS_PY = set(keyword.kwlist) | {"print", "input", "int", "float", "str"}


class GeradorPython:
    def __init__(self):
        self.linhas = []
        self.nivel = 0
        self._nomes = {}      # Simbolo -> nome usado no código gerado
        self._usados = set()  # nomes já emitidos, para não colidirem

    # -------------------------------------------------------------- apoio
    def _emitir(self, texto):
        self.linhas.append("    " * self.nivel + texto)

    def _nome(self, simbolo):
        """Nome Python do símbolo, escolhido na primeira vez que ele aparece."""
        py = self._nomes.get(simbolo)
        if py is None:
            py = self._nomes[simbolo] = self._novo_nome(simbolo.nome)
        return py

    def _novo_nome(self, base):
        raiz = f"fut_{base}" if base in RESERVADAS_PY else base
        candidato, n = raiz, 1
        while candidato in self._usados:
            candidato = f"{raiz}__{n}"
            n += 1
        self._usados.add(candidato)
        return candidato

    def _corpo(self, instrucoes):
        """Emite um bloco indentado; um bloco vazio vira 'pass'."""
        self.nivel += 1
        inicio = len(self.linhas)
        for instr in instrucoes:
            self._instrucao(instr)
        if len(self.linhas) == inicio:
            self._emitir("pass")
        self.nivel -= 1

    # ---------------------------------------------------------- programa
    def gerar(self, prog: A.Programa) -> str:
        self.linhas = [
            "#!/usr/bin/env python3",
            f'"""Gerado pelo transpilador FUT a partir da partida \'{prog.nome}\'."""',
            "",
            "",
            "def main():",
        ]
        self._corpo(prog.corpo)
        self.linhas += ["", "", 'if __name__ == "__main__":', "    main()"]
        return "\n".join(self.linhas) + "\n"

    # -------------------------------------------------------- instruções
    def _instrucao(self, no):
        metodo = getattr(self, "_gerar_" + type(no).__name__)
        metodo(no)

    def _gerar_Declaracao(self, no: A.Declaracao):
        # o valor é traduzido antes do nome, como na semântica: em
        # 'ESCALO GOL x <- x + 1!' o 'x' da direita é o do escopo de fora
        valor = (VALOR_PADRAO[no.tipo_var] if no.valor is None
                 else self._valor(no.tipo_var, no.valor))
        self._emitir(f"{self._nome(no.simbolo)} = {valor}")

    def _gerar_Atribuicao(self, no: A.Atribuicao):
        valor = self._valor(no.simbolo.tipo, no.valor)
        self._emitir(f"{self._nome(no.simbolo)} = {valor}")

    def _valor(self, destino, no):
        """Expressão convertida ao tipo de destino (R3: GOL é promovido a MEDIA)."""
        texto = self._expr(no)
        return f"float({texto})" if destino == "MEDIA" and no.tipo == "GOL" else texto

    def _gerar_Leitura(self, no: A.Leitura):
        # o tipo de cada variável lida vem do símbolo resolvido pela semântica
        for simbolo in no.simbolos:
            self._emitir(f"{self._nome(simbolo)} = {LEITURA[simbolo.tipo]}")

    def _gerar_Escrita(self, no: A.Escrita):
        args = [self._expr(i) for i in no.itens if not isinstance(i, A.Texto)]
        partes = []
        for item in no.itens:
            if isinstance(item, A.Texto):
                # literal entra direto no texto; se houver '%' de formatação
                # em jogo, um '%' literal precisa ser dobrado
                literal = item.valor[1:-1]
                partes.append(literal.replace("%", "%%") if args else literal)
            else:
                partes.append(FORMATO[item.tipo])
        texto = '"' + "".join(partes) + '"'
        if args:
            tupla = ", ".join(args) + ("," if len(args) == 1 else "")
            texto += f" % ({tupla})"
        self._emitir(f"print({texto})")

    def _gerar_Se(self, no: A.Se):
        self._emitir(f"if {self._expr(no.condicao)}:")
        self._corpo(no.entao.instrucoes)
        if no.senao is not None:
            self._emitir("else:")
            self._corpo(no.senao.instrucoes)

    def _gerar_Enquanto(self, no: A.Enquanto):
        self._emitir(f"while {self._expr(no.condicao)}:")
        self._corpo(no.corpo.instrucoes)

    # -------------------------------------------------------- expressões
    def _expr(self, no):
        if isinstance(no, (A.NumInt, A.NumReal, A.Texto)):
            return no.valor
        if isinstance(no, A.Variavel):
            return self._nome(no.simbolo)
        if isinstance(no, A.Negativo):
            interno = self._expr(no.expr)
            simples = isinstance(no.expr, (A.NumInt, A.NumReal, A.Variavel))
            return f"-{interno}" if simples else f"-({interno})"
        if isinstance(no, A.Relacional):
            # em Python os operadores relacionais já servem para NOME (texto)
            return f"{self._expr(no.esq)} {no.op} {self._expr(no.dir)}"
        if isinstance(no, A.Binaria):
            # GOL / GOL é divisão inteira em FUT; o '/' do Python é sempre real
            op = "//" if no.op == "/" and no.tipo == "GOL" else no.op
            p = PRECEDENCIA[no.op]
            esq = self._expr(no.esq)
            dir_ = self._expr(no.dir)
            # filho com precedência menor precisa de parênteses;
            # à direita, precedência igual também (a - (b - c), a / (b * c))
            if isinstance(no.esq, A.Binaria) and PRECEDENCIA[no.esq.op] < p:
                esq = f"({esq})"
            if isinstance(no.dir, A.Binaria) and PRECEDENCIA[no.dir.op] <= p:
                dir_ = f"({dir_})"
            return f"{esq} {op} {dir_}"
        raise TypeError(f"nó inesperado: {no!r}")


def gerar_python(programa: A.Programa) -> str:
    return GeradorPython().gerar(programa)
