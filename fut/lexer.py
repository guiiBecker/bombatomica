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

Recuperação de erros (modo pânico): um erro léxico não interrompe a varredura.
O erro é anotado em `erros`, com linha, coluna e o lexema problemático
inteiro, o lexema é descartado e a varredura segue a partir do caractere
seguinte. Assim todos os erros do arquivo são reportados de uma vez.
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


def _digito(c):
    return "0" <= c <= "9"      # só 0-9: '²'.isdigit() também seria verdadeiro


def _letra(c):
    # aceita letras acentuadas só para poder recusar o lexema inteiro depois
    return c.isalpha() or c == "_"


def _parte_de_palavra(c):
    return c.isalnum() or c == "_"


def _inicia_token(c):
    """O caractere pode começar um token, um espaço ou um comentário?

    Usado no modo pânico: uma sequência de caracteres para os quais isto é
    falso vira um único erro ('@#$' é um erro, não três).
    """
    return (c in ("", " ", "\t", "\r", "\n", '"', ".", "=")
            or _parte_de_palavra(c) or c in SIMBOLOS_SIMPLES)


def _motivo_numero(lexema):
    """Explica por que um lexema que começa como número é inválido."""
    if lexema.startswith("."):
        return "esperado dígito antes do ponto decimal"
    if lexema.count(".") > 1:
        return "mais de um ponto decimal"
    if "." in lexema:
        depois = lexema.split(".")[1]
        if not depois or not _digito(depois[0]):
            return "esperado dígito depois do ponto decimal"
        return "letra colada ao número"
    return None     # só dígitos e letras: é um identificador começando com dígito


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
        self.erros = []     # ErroLexico, na ordem em que aparecem no fonte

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

    def _erro(self, mensagem, linha, coluna):
        self.erros.append(ErroLexico(mensagem, linha, coluna))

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
                self._erro("comentário de bloco não fechado: falta '*/' para o '/*'",
                           linha, coluna)
                return
            self._avancar()
        self._avancar()
        self._avancar()  # consome '*/'

    # ------------------------------------------------------------- tokens
    def proximo_token(self):
        """Reconhece o próximo token.

        Devolve None quando encontrou um lexema inválido: o erro já foi
        anotado e o lexema descartado, e quem chama deve apenas continuar.
        """
        self._pular_ignorados()
        linha, coluna = self.linha, self.coluna
        c = self._atual()

        if c == "":
            return Token("EOF", "", linha, coluna)

        # identificador ou palavra reservada: [A-Za-z_][A-Za-z0-9_]*
        if _letra(c):
            inicio = self.pos
            while _parte_de_palavra(self._atual()):
                self._avancar()
            lexema = self.fonte[inicio:self.pos]
            if not lexema.isascii():
                self._erro(f"identificador inválido '{lexema}': use só letras sem acento, "
                           "dígitos e '_'", linha, coluna)
                return None
            # prioridade: o lexema inteiro é lido e só então consultado na
            # tabela de palavras reservadas ('VARIAVEL' é ID, não VAR + IAVEL)
            return Token(PALAVRAS_RESERVADAS.get(lexema, "ID"), lexema, linha, coluna)

        # número: [0-9]+ (inteiro) ou [0-9]+\.[0-9]+ (real)
        if _digito(c) or (c == "." and _digito(self._espiar())):
            return self._numero(linha, coluna)

        # texto: "([^"\\\n] | \\[nt"\\])*"
        if c == '"':
            return self._texto(linha, coluna)

        # operadores de dois caracteres (maior casamento)
        par = c + self._espiar()
        if par in OPERADORES_DUPLOS:
            self._avancar()
            self._avancar()
            return Token(OPERADORES_DUPLOS[par], par, linha, coluna)

        # '*/' fora de comentário: '*' seguido de '/' nunca é código válido
        if par == "*/":
            self._avancar()
            self._avancar()
            self._erro("'*/' sem '/*' correspondente (fim de comentário sem início)",
                       linha, coluna)
            return None

        # operadores e delimitadores de um caractere
        if c in SIMBOLOS_SIMPLES:
            self._avancar()
            return Token(SIMBOLOS_SIMPLES[c], c, linha, coluna)

        # '=' sozinho não pertence à linguagem
        if c == "=":
            self._avancar()
            self._erro("símbolo inválido '=': use '<-' para atribuição ou '==' para comparação",
                       linha, coluna)
            return None

        # qualquer outro caractere: descarta a sequência inteira de inválidos
        inicio = self.pos
        self._avancar()
        while not _inicia_token(self._atual()):
            self._avancar()
        lexema = self.fonte[inicio:self.pos]
        descricao = "símbolo inválido" if len(lexema) == 1 else "símbolos inválidos"
        self._erro(f"{descricao} '{lexema}'", linha, coluna)
        return None

    def _numero(self, linha, coluna):
        inicio = self.pos
        while _digito(self._atual()):
            self._avancar()
        tipo = "NUM_INT"
        if self._atual() == "." and _digito(self._espiar()) and self.pos > inicio:
            tipo = "NUM_REAL"
            self._avancar()  # consome '.'
            while _digito(self._atual()):
                self._avancar()
        if self.pos > inicio and not (_parte_de_palavra(self._atual()) or self._atual() == "."):
            return Token(tipo, self.fonte[inicio:self.pos], linha, coluna)

        # lexema mal formado: descarta tudo o que está colado a ele
        # ('9gols', '1.2.3', '12.', '.5', '3.5kg')
        while _parte_de_palavra(self._atual()) or self._atual() == ".":
            self._avancar()
        lexema = self.fonte[inicio:self.pos]
        motivo = _motivo_numero(lexema)
        if motivo is None:
            self._erro(f"identificador inválido '{lexema}': não pode começar com dígito",
                       linha, coluna)
        else:
            self._erro(f"número mal formado '{lexema}': {motivo}", linha, coluna)
        return None

    def _texto(self, linha, coluna):
        inicio = self.pos
        self._avancar()  # consome a aspa de abertura
        while True:
            ch = self._atual()
            if ch in ("", "\n"):
                lexema = self.fonte[inicio:self.pos]
                self._erro(f"texto não fechado '{lexema}': falta '\"' antes do fim da linha",
                           linha, coluna)
                return None
            if ch == "\\":
                esc = self._espiar()
                if esc in ("", "\n"):
                    self._avancar()     # o texto não fechado é reportado na volta
                    continue
                if esc not in ESCAPES_VALIDOS:
                    # o erro é anotado, mas o texto segue sendo lido até a
                    # aspa final: os tokens seguintes continuam corretos
                    self._erro(f"sequência de escape inválida '\\{esc}' "
                               "(válidas: \\n \\t \\\" \\\\)", self.linha, self.coluna)
                self._avancar()
                self._avancar()
                continue
            self._avancar()
            if ch == '"':
                return Token("TEXTO", self.fonte[inicio:self.pos], linha, coluna)

    def tokenizar(self):
        """Varre o fonte inteiro e devolve os tokens válidos, terminando em EOF.

        Os erros encontrados ficam em `self.erros`; a varredura nunca para
        antes do fim do arquivo.
        """
        tokens = []
        while True:
            tok = self.proximo_token()
            if tok is None:
                continue
            tokens.append(tok)
            if tok.tipo == "EOF":
                return tokens
