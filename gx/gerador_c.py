"""Geração de código C a partir da AST já validada semanticamente.

O gerador percorre a AST (padrão visitor) e emite código C para cada nó.
Não há substituição textual: expressões são reconstruídas a partir da forma
da árvore, e os parênteses são inseridos apenas onde a precedência do C
exige para preservar a estrutura da AST.

Mapeamento de tipos:
    ATK   -> int
    FUSAO -> double
    CARTA -> char[256]   (atribuição via snprintf, comparação via strcmp)
"""

from . import ast_nos as A

TAM_TEXTO = 256
TIPO_C = {"ATK": "int", "FUSAO": "double"}
FORMATO = {"ATK": "%d", "FUSAO": "%g", "CARTA": "%s"}
FORMATO_LEITURA = {"ATK": "%d", "FUSAO": "%lf", "CARTA": f" %{TAM_TEXTO - 1}[^\\n]"}
PRECEDENCIA = {"+": 1, "-": 1, "*": 2, "/": 2}

# Identificadores válidos em GX mas proibidos/perigosos em C
RESERVADAS_C = {
    "auto", "break", "case", "char", "const", "continue", "default", "do", "double",
    "else", "enum", "extern", "float", "for", "goto", "if", "inline", "int", "long",
    "register", "restrict", "return", "short", "signed", "sizeof", "static", "struct",
    "switch", "typedef", "union", "unsigned", "void", "volatile", "while", "bool",
    "main", "printf", "scanf", "snprintf", "strcmp", "NULL", "true", "false",
}


class GeradorC:
    def __init__(self):
        self.linhas = []
        self.nivel = 0

    # -------------------------------------------------------------- apoio
    def _emitir(self, texto):
        self.linhas.append("    " * self.nivel + texto)

    @staticmethod
    def _id(nome):
        return f"gx_{nome}" if nome in RESERVADAS_C else nome

    # ---------------------------------------------------------- programa
    def gerar(self, prog: A.Programa) -> str:
        self.linhas = [
            f"/* Gerado pelo transpilador GX a partir do duelo '{prog.nome}' */",
            "#include <stdio.h>",
            "#include <string.h>",
            "",
            "int main(void) {",
        ]
        self.nivel = 1
        for instr in prog.corpo:
            self._instrucao(instr)
        self._emitir("return 0;")
        self.nivel = 0
        self.linhas.append("}")
        return "\n".join(self.linhas) + "\n"

    def _bloco(self, bloco: A.Bloco):
        self.nivel += 1
        for instr in bloco.instrucoes:
            self._instrucao(instr)
        self.nivel -= 1

    # -------------------------------------------------------- instruções
    def _instrucao(self, no):
        metodo = getattr(self, "_gerar_" + type(no).__name__)
        metodo(no)

    def _gerar_Declaracao(self, no: A.Declaracao):
        nome = self._id(no.nome)
        if no.tipo_var == "CARTA":
            if isinstance(no.valor, A.Texto):
                self._emitir(f"char {nome}[{TAM_TEXTO}] = {no.valor.valor};")
            else:
                self._emitir(f'char {nome}[{TAM_TEXTO}] = "";')
                if no.valor is not None:
                    self._copiar_texto(nome, no.valor)
        else:
            init = f" = {self._expr(no.valor)}" if no.valor is not None else " = 0"
            self._emitir(f"{TIPO_C[no.tipo_var]} {nome}{init};")

    def _gerar_Atribuicao(self, no: A.Atribuicao):
        nome = self._id(no.nome)
        if no.valor.tipo == "CARTA":
            self._copiar_texto(nome, no.valor)
        else:
            self._emitir(f"{nome} = {self._expr(no.valor)};")

    def _copiar_texto(self, destino, valor):
        self._emitir(f'snprintf({destino}, sizeof {destino}, "%s", {self._expr(valor)});')

    def _gerar_Leitura(self, no: A.Leitura):
        # os tipos de cada variável lida foram anotados pela análise semântica
        for nome, simbolo_tipo in zip(no.nomes, no.tipos):
            alvo = self._id(nome)
            ref = alvo if simbolo_tipo == "CARTA" else "&" + alvo
            self._emitir(f'scanf("{FORMATO_LEITURA[simbolo_tipo]}", {ref});')

    def _gerar_Escrita(self, no: A.Escrita):
        formato, args = "", []
        for item in no.itens:
            if isinstance(item, A.Texto):
                # literal entra direto no formato; '%' precisa virar '%%'
                formato += item.valor[1:-1].replace("%", "%%")
            else:
                formato += FORMATO[item.tipo]
                args.append(self._expr(item))
        formato += "\\n"
        extra = "".join(", " + a for a in args)
        self._emitir(f'printf("{formato}"{extra});')

    def _gerar_Se(self, no: A.Se):
        self._emitir(f"if ({self._expr(no.condicao)}) {{")
        self._bloco(no.entao)
        if no.senao is not None:
            self._emitir("} else {")
            self._bloco(no.senao)
        self._emitir("}")

    def _gerar_Enquanto(self, no: A.Enquanto):
        self._emitir(f"while ({self._expr(no.condicao)}) {{")
        self._bloco(no.corpo)
        self._emitir("}")

    # -------------------------------------------------------- expressões
    def _expr(self, no):
        if isinstance(no, (A.NumInt, A.NumReal, A.Texto)):
            return no.valor
        if isinstance(no, A.Variavel):
            return self._id(no.nome)
        if isinstance(no, A.Negativo):
            interno = self._expr(no.expr)
            simples = isinstance(no.expr, (A.NumInt, A.NumReal, A.Variavel))
            return f"-{interno}" if simples else f"-({interno})"
        if isinstance(no, A.Relacional):
            esq, dir_ = self._expr(no.esq), self._expr(no.dir)
            if no.esq.tipo == "CARTA":
                return f"strcmp({esq}, {dir_}) {no.op} 0"
            return f"{esq} {no.op} {dir_}"
        if isinstance(no, A.Binaria):
            p = PRECEDENCIA[no.op]
            esq = self._expr(no.esq)
            dir_ = self._expr(no.dir)
            # filho com precedência menor precisa de parênteses;
            # à direita, precedência igual também (a - (b - c), a / (b * c))
            if isinstance(no.esq, A.Binaria) and PRECEDENCIA[no.esq.op] < p:
                esq = f"({esq})"
            if isinstance(no.dir, A.Binaria) and PRECEDENCIA[no.dir.op] <= p:
                dir_ = f"({dir_})"
            return f"{esq} {no.op} {dir_}"
        raise TypeError(f"nó inesperado: {no!r}")


def gerar_c(programa: A.Programa) -> str:
    return GeradorC().gerar(programa)
