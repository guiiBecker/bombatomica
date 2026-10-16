"""Analisador sintático preditivo por descida recursiva.

Cada método `_nome()` implementa exatamente a produção <Nome> da gramática
EBNF do relatório. As repetições { ... } viram laços `while` e as partes
opcionais [ ... ] viram `if`. A gramática não tem recursão à esquerda, então
um único token de lookahead (LL(1)) basta para escolher a produção.

Além da AST, o parser pode registrar a árvore de derivação (árvore
sintática concreta), com todos os não terminais e terminais, para
demonstração (`--arvore`).
"""

from contextlib import contextmanager

from . import ast_nos as A
from .erros import ErroSintatico

TIPOS = ("GOL", "MEDIA", "NOME")
OP_REL = ("IGUAL", "DIFERENTE", "MAIOR", "MAIOR_IGUAL", "MENOR", "MENOR_IGUAL")
INICIO_INSTRUCAO = ("ESCALO", "ID", "RECEBO", "NARRO", "VAR", "PRESSAO")

# Nomes legíveis para mensagens de erro
DESCRICAO = {
    "ID": "identificador", "NUM_INT": "número inteiro", "NUM_REAL": "número real",
    "TEXTO": "texto", "EOF": "fim do arquivo", "ATRIB": "'<-'",
    "EXCLAMACAO": "'!'", "ABRE_PAR": "'('", "FECHA_PAR": "')'", "VIRGULA": "','",
}


def _desc(tipo):
    return DESCRICAO.get(tipo, tipo)


class NoDerivacao:
    """Nó da árvore de derivação: não terminal (com filhos) ou terminal (folha)."""

    def __init__(self, rotulo, terminal=False):
        self.rotulo = rotulo
        self.terminal = terminal
        self.filhos = []

    def formatar(self, prefixo="", ultimo=True, raiz=True):
        conector = "" if raiz else ("└─ " if ultimo else "├─ ")
        rot = self.rotulo if self.terminal else f"<{self.rotulo}>"
        linhas = [prefixo + conector + rot]
        novo = prefixo + ("" if raiz else ("   " if ultimo else "│  "))
        for i, f in enumerate(self.filhos):
            linhas.extend(f.formatar(novo, i == len(self.filhos) - 1, False))
        return linhas


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0
        self.raiz_derivacao = None
        self._pilha = []

    # ------------------------------------------------------------ apoio
    @property
    def atual(self):
        return self.tokens[self.i]

    def _ver(self, *tipos):
        return self.atual.tipo in tipos

    def _consumir(self, tipo, esperado=None):
        tok = self.atual
        if tok.tipo != tipo:
            encontrado = f"'{tok.lexema}'" if tok.lexema else _desc(tok.tipo)
            raise ErroSintatico(
                f"esperado {esperado or _desc(tipo)}, encontrado {encontrado}",
                tok.linha, tok.coluna)
        self.i += 1
        if self._pilha:
            self._pilha[-1].filhos.append(NoDerivacao(f"{tok.tipo} '{tok.lexema}'", True))
        return tok

    @contextmanager
    def _producao(self, nome):
        """Registra a aplicação de uma produção na árvore de derivação."""
        no = NoDerivacao(nome)
        if self._pilha:
            self._pilha[-1].filhos.append(no)
        else:
            self.raiz_derivacao = no
        self._pilha.append(no)
        try:
            yield
        finally:
            self._pilha.pop()

    def _erro(self, esperado):
        tok = self.atual
        encontrado = f"'{tok.lexema}'" if tok.lexema else _desc(tok.tipo)
        raise ErroSintatico(f"esperado {esperado}, encontrado {encontrado}",
                            tok.linha, tok.coluna)

    # ------------------------------------------------------- produções
    def analisar(self):
        prog = self._programa()
        self._consumir("EOF", "fim do arquivo após APITO_FINAL")
        return prog

    # <Programa> ::= "APITO_INICIAL" id { <Instrucao> } "APITO_FINAL"
    def _programa(self):
        with self._producao("Programa"):
            t = self._consumir("APITO_INICIAL", "'APITO_INICIAL' no início do programa")
            nome = self._consumir("ID", "nome da partida (identificador) após APITO_INICIAL").lexema
            corpo = []
            while self._ver(*INICIO_INSTRUCAO):
                corpo.append(self._instrucao())
            self._consumir("APITO_FINAL", "instrução ou 'APITO_FINAL' (fim do programa)")
            return A.Programa(nome, corpo, linha=t.linha)

    # <Bloco> ::= "JOGADA" { <Instrucao> } "FIM_JOGADA"
    def _bloco(self):
        with self._producao("Bloco"):
            t = self._consumir("JOGADA", "'JOGADA' (abertura de bloco)")
            instrucoes = []
            while self._ver(*INICIO_INSTRUCAO):
                instrucoes.append(self._instrucao())
            self._consumir("FIM_JOGADA", "instrução ou 'FIM_JOGADA' (fechamento de bloco)")
            return A.Bloco(instrucoes, linha=t.linha)

    # <Instrucao> ::= <Declaracao> | <Atribuicao> | <Leitura> | <Escrita>
    #               | <Condicional> | <Repeticao>
    def _instrucao(self):
        with self._producao("Instrucao"):
            tipo = self.atual.tipo
            if tipo == "ESCALO":
                return self._declaracao()
            if tipo == "ID":
                return self._atribuicao()
            if tipo == "RECEBO":
                return self._leitura()
            if tipo == "NARRO":
                return self._escrita()
            if tipo == "VAR":
                return self._condicional()
            if tipo == "PRESSAO":
                return self._repeticao()
            self._erro("início de instrução")

    # <Declaracao> ::= "ESCALO" <Tipo> id [ "<-" <Expressao> ] "!"
    def _declaracao(self):
        with self._producao("Declaracao"):
            t = self._consumir("ESCALO")
            tipo_var = self._tipo()
            nome = self._consumir("ID", "nome da variável (identificador)").lexema
            valor = None
            if self._ver("ATRIB"):
                self._consumir("ATRIB")
                valor = self._expressao()
            self._consumir("EXCLAMACAO", "'<-' ou '!' ao fim da declaração")
            return A.Declaracao(tipo_var, nome, valor, linha=t.linha)

    # <Tipo> ::= "GOL" | "MEDIA" | "NOME"
    def _tipo(self):
        with self._producao("Tipo"):
            if self._ver(*TIPOS):
                return self._consumir(self.atual.tipo).tipo
            self._erro("tipo (GOL, MEDIA ou NOME)")

    # <Atribuicao> ::= id "<-" <Expressao> "!"
    def _atribuicao(self):
        with self._producao("Atribuicao"):
            t = self._consumir("ID")
            self._consumir("ATRIB", "'<-' na atribuição")
            valor = self._expressao()
            self._consumir("EXCLAMACAO", "'!' ao fim da atribuição")
            return A.Atribuicao(t.lexema, valor, linha=t.linha)

    # <Leitura> ::= "RECEBO" id { "," id } "!"
    def _leitura(self):
        with self._producao("Leitura"):
            t = self._consumir("RECEBO")
            primeiro = self._consumir("ID", "variável a ser lida")
            nomes, linhas = [primeiro.lexema], [primeiro.linha]
            while self._ver("VIRGULA"):
                self._consumir("VIRGULA")
                tok = self._consumir("ID", "variável a ser lida após ','")
                nomes.append(tok.lexema)
                linhas.append(tok.linha)
            self._consumir("EXCLAMACAO", "',' ou '!' ao fim da leitura")
            return A.Leitura(nomes, linhas, linha=t.linha)

    # <Escrita> ::= "NARRO" <Expressao> { "," <Expressao> } "!"
    def _escrita(self):
        with self._producao("Escrita"):
            t = self._consumir("NARRO")
            itens = [self._expressao()]
            while self._ver("VIRGULA"):
                self._consumir("VIRGULA")
                itens.append(self._expressao())
            self._consumir("EXCLAMACAO", "',' ou '!' ao fim da escrita")
            return A.Escrita(itens, linha=t.linha)

    # <Condicional> ::= "VAR" "(" <Condicao> ")" <Bloco> [ "IMPEDIDO" <Bloco> ]
    def _condicional(self):
        with self._producao("Condicional"):
            t = self._consumir("VAR")
            self._consumir("ABRE_PAR", "'(' após VAR")
            cond = self._condicao()
            self._consumir("FECHA_PAR", "')' após a condição")
            entao = self._bloco()
            senao = None
            if self._ver("IMPEDIDO"):
                self._consumir("IMPEDIDO")
                senao = self._bloco()
            return A.Se(cond, entao, senao, linha=t.linha)

    # <Repeticao> ::= "PRESSAO" "(" <Condicao> ")" <Bloco>
    def _repeticao(self):
        with self._producao("Repeticao"):
            t = self._consumir("PRESSAO")
            self._consumir("ABRE_PAR", "'(' após PRESSAO")
            cond = self._condicao()
            self._consumir("FECHA_PAR", "')' após a condição")
            corpo = self._bloco()
            return A.Enquanto(cond, corpo, linha=t.linha)

    # <Condicao> ::= <TermoLogico> { "OU" <TermoLogico> }
    def _condicao(self):
        with self._producao("Condicao"):
            no = self._termo_logico()
            while self._ver("OU"):
                op = self._consumir("OU")
                no = A.Logica(op.lexema, no, self._termo_logico(), linha=op.linha)
            return no

    # <TermoLogico> ::= <FatorLogico> { "E" <FatorLogico> }
    def _termo_logico(self):
        with self._producao("TermoLogico"):
            no = self._fator_logico()
            while self._ver("E"):
                op = self._consumir("E")
                no = A.Logica(op.lexema, no, self._fator_logico(), linha=op.linha)
            return no

    # <FatorLogico> ::= "NAO" <FatorLogico> | <Relacao>
    def _fator_logico(self):
        with self._producao("FatorLogico"):
            if self._ver("NAO"):
                t = self._consumir("NAO")
                return A.Nao(self._fator_logico(), linha=t.linha)
            return self._relacao()

    # <Relacao> ::= <Expressao> [ <OpRel> <Expressao> ]
    # Sem operador relacional, é só a expressão: pode ser a parte de dentro de
    # um parêntese, como em '(a + b) > 3'; a semântica (R7) recusa condições
    # que não sejam comparações.
    def _relacao(self):
        with self._producao("Relacao"):
            esq = self._expressao()
            if not self._ver(*OP_REL):
                return esq
            op = self._op_rel()
            dir_ = self._expressao()
            return A.Relacional(op.lexema, esq, dir_, linha=op.linha)

    # <OpRel> ::= "==" | "!=" | ">" | ">=" | "<" | "<="
    def _op_rel(self):
        with self._producao("OpRel"):
            if self._ver(*OP_REL):
                return self._consumir(self.atual.tipo)
            self._erro("operador relacional (== != > >= < <=)")

    # <Expressao> ::= <Termo> { ( "+" | "-" ) <Termo> }
    def _expressao(self):
        with self._producao("Expressao"):
            no = self._termo()
            while self._ver("MAIS", "MENOS"):
                op = self._consumir(self.atual.tipo)
                no = A.Binaria(op.lexema, no, self._termo(), linha=op.linha)
            return no

    # <Termo> ::= <Fator> { ( "*" | "/" ) <Fator> }
    def _termo(self):
        with self._producao("Termo"):
            no = self._fator()
            while self._ver("VEZES", "DIVIDE"):
                op = self._consumir(self.atual.tipo)
                no = A.Binaria(op.lexema, no, self._fator(), linha=op.linha)
            return no

    # <Fator> ::= "-" <Fator> | id | num_int | num_real | texto | "(" <Condicao> ")"
    # O parêntese abriga uma <Condicao> para que '(' sirva tanto a contas,
    # '(a + b) * 2', quanto a condições, '(a > 1 OU b > 1) E c > 1', sem
    # precisar de mais de um token de lookahead para decidir entre os dois.
    def _fator(self):
        with self._producao("Fator"):
            tok = self.atual
            if tok.tipo == "MENOS":
                self._consumir("MENOS")
                return A.Negativo(self._fator(), linha=tok.linha)
            if tok.tipo == "ID":
                self._consumir("ID")
                return A.Variavel(tok.lexema, linha=tok.linha)
            if tok.tipo == "NUM_INT":
                self._consumir("NUM_INT")
                return A.NumInt(tok.lexema, linha=tok.linha)
            if tok.tipo == "NUM_REAL":
                self._consumir("NUM_REAL")
                return A.NumReal(tok.lexema, linha=tok.linha)
            if tok.tipo == "TEXTO":
                self._consumir("TEXTO")
                return A.Texto(tok.lexema, linha=tok.linha)
            if tok.tipo == "ABRE_PAR":
                self._consumir("ABRE_PAR")
                no = self._condicao()
                self._consumir("FECHA_PAR", "')' para fechar a expressão")
                return no
            self._erro("expressão (identificador, número, texto, '-' ou '(')")
