"""Analisador léxico da linguagem FUT.

Implementado à mão, caractere a caractere, como a simulação de um autômato
finito determinístico. Cada ramo de `proximo_token` corresponde a um estado
inicial do AFD que reconhece uma categoria de token (ver tabela no relatório).

Estratégia de maior casamento (longest match): antes de aceitar um operador de
um caractere, o lexer verifica se o próximo caractere forma um operador de dois
caracteres ('<-', '<=', '>=', '==', '!=').

Comentários são descartados aqui e nunca viram tokens:
    // até o fim da linha
    /* em bloco, podendo ocupar
       várias linhas */
Comentários de bloco não se aninham: o primeiro '*/' fecha o comentário.
"""

from dataclasses import dataclass

from .erros import ErroLexico

# Palavras reservadas: lexema -> tipo do token
PALAVRAS_RESERVADAS = {
    "APITO_INICIAL": "APITO_INICIAL",   # início do programa
    "APITO_FINAL": "APITO_FINAL",       # fim do programa
    "JOGADA": "JOGADA",                 # abre bloco
    "FIM_JOGADA": "FIM_JOGADA",         # fecha bloco
    "ESCALO": "ESCALO",                 # declaração de variável
    "GOL": "GOL",                       # tipo inteiro
    "MEDIA": "MEDIA",                   # tipo real
    "NOME": "NOME",                     # tipo texto
    "RECEBO": "RECEBO",                 # entrada (leitura)
    "NARRO": "NARRO",                   # saída (escrita)
    "VAR": "VAR",                       # condicional (if)
    "IMPEDIDO": "IMPEDIDO",             # alternativa (else)
    "PRESSAO": "PRESSAO",               # repetição (while)
    "E": "E",                           # e lógico (and)
    "OU": "OU",                         # ou lógico (or)
    "NAO": "NAO",                       # negação lógica (not)
}

# Operadores de dois caracteres (testados primeiro: longest match)
OPERADORES_DUPLOS = {
    "<-": "ATRIB",
    "<=": "MENOR_IGUAL",
    ">=": "MAIOR_IGUAL",
    "==": "IGUAL",
    "!=": "DIFERENTE",
}

# Operadores e delimitadores de um caractere
SIMBOLOS_SIMPLES = {
    "+": "MAIS",
    "-": "MENOS",
    "*": "VEZES",
    "/": "DIVIDE",
    "<": "MENOR",
    ">": "MAIOR",
    "(": "ABRE_PAR",
    ")": "FECHA_PAR",
    ",": "VIRGULA",
    "!": "EXCLAMACAO",   # terminador de instrução
}

ESCAPES_VALIDOS = {"n", "t", '"', "\\"}


@dataclass
class Token:
    tipo: str
    lexema: str
    linha: int
    coluna: int

    def __repr__(self):
        return f"Token({self.tipo}, {self.lexema!r}, {self.linha}:{self.coluna})"


class Lexer:
    def __init__(self, fonte: str):
        self.fonte = fonte
        self.pos = 0
        self.linha = 1
        self.coluna = 1

    # ---------------------------------------------------------------- util
    def _atual(self):
        return self.fonte[self.pos] if self.pos < len(self.fonte) else ""

    def _espiar(self, desloc=1):
        i = self.pos + desloc
        return self.fonte[i] if i < len(self.fonte) else ""

    def _avancar(self):
        c = self._atual()
        self.pos += 1
        if c == "\n":
            self.linha += 1
            self.coluna = 1
        else:
            self.coluna += 1
        return c

    # ------------------------------------------------ espaços e comentários
    def _pular_ignorados(self):
        """Descarta espaços, tabulações, quebras de linha e comentários."""
        while True:
            c = self._atual()
            if c in (" ", "\t", "\r", "\n"):
                self._avancar()
            elif c == "/" and self._espiar() == "/":
                while self._atual() not in ("\n", ""):
                    self._avancar()
            elif c == "/" and self._espiar() == "*":
                self._pular_comentario_bloco()
            else:
                return

    def _pular_comentario_bloco(self):
        """Descarta um comentário /* ... */, que pode ocupar várias linhas.

        As quebras de linha passam por `_avancar`, então a contagem de linhas
        continua certa para os tokens e erros que vêm depois do comentário.
        """
        linha, coluna = self.linha, self.coluna
        self._avancar()
        self._avancar()  # consome '/*'
        while not (self._atual() == "*" and self._espiar() == "/"):
            if self._atual() == "":
                raise ErroLexico("comentário de bloco não fechado (falta '*/')", linha, coluna)
            self._avancar()
        self._avancar()
        self._avancar()  # consome '*/'

    # ------------------------------------------------------------- tokens
    def proximo_token(self) -> Token:
        self._pular_ignorados()
        linha, coluna = self.linha, self.coluna
        c = self._atual()

        if c == "":
            return Token("EOF", "", linha, coluna)

        # identificador ou palavra reservada: [A-Za-z_][A-Za-z0-9_]*
        if c.isascii() and (c.isalpha() or c == "_"):
            inicio = self.pos
            while self._atual().isascii() and (self._atual().isalnum() or self._atual() == "_"):
                self._avancar()
            lexema = self.fonte[inicio:self.pos]
            return Token(PALAVRAS_RESERVADAS.get(lexema, "ID"), lexema, linha, coluna)

        # número: [0-9]+ (inteiro) ou [0-9]+\.[0-9]+ (real)
        if c.isascii() and c.isdigit():
            inicio = self.pos
            while self._atual().isascii() and self._atual().isdigit():
                self._avancar()
            tipo = "NUM_INT"
            if self._atual() == "." and self._espiar().isascii() and self._espiar().isdigit():
                tipo = "NUM_REAL"
                self._avancar()  # consome '.'
                while self._atual().isascii() and self._atual().isdigit():
                    self._avancar()
            elif self._atual() == ".":
                raise ErroLexico(
                    f"literal numérico mal formado '{self.fonte[inicio:self.pos]}.': "
                    "esperado dígito após o ponto", linha, coluna)
            if self._atual().isascii() and (self._atual().isalpha() or self._atual() == "_"):
                raise ErroLexico(
                    f"lexema inválido '{self.fonte[inicio:self.pos]}{self._atual()}': "
                    "identificador não pode começar com dígito", linha, coluna)
            return Token(tipo, self.fonte[inicio:self.pos], linha, coluna)

        # texto: "([^"\\\n] | \\[nt"\\])*"
        if c == '"':
            inicio = self.pos
            self._avancar()
            while True:
                ch = self._atual()
                if ch == "" or ch == "\n":
                    raise ErroLexico("literal de texto não fechado (falta \")", linha, coluna)
                if ch == "\\":
                    esc = self._espiar()
                    if esc not in ESCAPES_VALIDOS:
                        raise ErroLexico(
                            f"sequência de escape inválida '\\{esc}' "
                            "(válidas: \\n \\t \\\" \\\\)", self.linha, self.coluna)
                    self._avancar()
                    self._avancar()
                    continue
                self._avancar()
                if ch == '"':
                    break
            return Token("TEXTO", self.fonte[inicio:self.pos], linha, coluna)

        # operadores de dois caracteres (maior casamento)
        par = c + self._espiar()
        if par in OPERADORES_DUPLOS:
            self._avancar()
            self._avancar()
            return Token(OPERADORES_DUPLOS[par], par, linha, coluna)

        # '*/' fora de comentário: '*' seguido de '/' nunca é código válido
        if c == "*" and self._espiar() == "/":
            raise ErroLexico("'*/' sem '/*' correspondente (fim de comentário sem início)",
                             linha, coluna)

        # operadores e delimitadores de um caractere
        if c in SIMBOLOS_SIMPLES:
            self._avancar()
            return Token(SIMBOLOS_SIMPLES[c], c, linha, coluna)

        # '=' sozinho não pertence à linguagem
        if c == "=":
            raise ErroLexico(
                "símbolo '=' inválido: use '<-' para atribuição ou '==' para comparação",
                linha, coluna)

        raise ErroLexico(f"símbolo inválido '{c}'", linha, coluna)

    def tokenizar(self):
        tokens = []
        while True:
            tok = self.proximo_token()
            tokens.append(tok)
            if tok.tipo == "EOF":
                return tokens
