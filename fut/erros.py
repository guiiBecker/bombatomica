"""Exceções das três fases de análise. Cada uma carrega linha e coluna."""


class ErroFUT(Exception):
    categoria = "ERRO"

    def __init__(self, mensagem, linha=None, coluna=None):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.linha = linha
        self.coluna = coluna

    def __str__(self):
        pos = ""
        if self.linha is not None:
            pos = f" linha {self.linha}"
            if self.coluna is not None:
                pos += f", coluna {self.coluna}"
            pos += ":"
        return f"[{self.categoria}]{pos} {self.mensagem}"


class ErroLexico(ErroFUT):
    categoria = "ERRO LÉXICO"


class ErroSintatico(ErroFUT):
    categoria = "ERRO SINTÁTICO"


class ErroSemantico(ErroFUT):
    categoria = "ERRO SEMÂNTICO"


class ErrosSemanticos(Exception):
    """Agrupa todos os erros semânticos encontrados numa única passada."""

    def __init__(self, erros):
        super().__init__("\n".join(str(e) for e in erros))
        self.erros = erros
