"""Análise semântica: tabela de símbolos com escopos e verificação de tipos.

Percorre a AST (sem olhar tokens) e verifica o que a gramática não consegue
expressar por ser livre de contexto:

  R1. Variável deve ser declarada antes do uso.
  R2. Não pode haver duas declarações do mesmo nome no mesmo escopo.
  R3. Atribuição/inicialização exige tipos compatíveis:
        GOL   <- GOL
        MEDIA <- GOL | MEDIA      (inteiro é promovido a real)
        NOME  <- NOME
  R4. + - * / e o '-' unário só aceitam operandos numéricos (GOL/MEDIA).
      GOL op GOL = GOL;  qualquer mistura com MEDIA = MEDIA.
  R5. Comparações: numérico com numérico (todos os operadores) ou
      NOME com NOME (apenas == e !=).
  R6. Divisão por zero literal (ex.: x / 0) é rejeitada.
  R7. Condições (comparações e suas combinações com E, OU e NAO) têm um tipo
      lógico próprio, LOGICO, que só existe dentro de VAR e PRESSAO:
        - VAR e PRESSAO exigem uma condição: 'VAR (x)' é erro;
        - E, OU e NAO só aceitam condições: 'x E y' é erro;
        - uma condição não pode ser guardada, narrada nem comparada.

Cada JOGADA abre um novo escopo; variáveis de escopos externos são visíveis
nos internos. Todos os erros encontrados são reportados de uma vez.

Além de validar, esta fase *resolve* nomes: cada nó que menciona uma variável
recebe o campo `simbolo` apontando para a declaração correspondente. É isso que
permite ao gerador distinguir duas variáveis homônimas de escopos diferentes.
"""

from . import ast_nos as A
from .erros import ErroSemantico, ErrosSemanticos

NUMERICOS = ("GOL", "MEDIA")
DESCRICAO_TIPO = {"GOL": "GOL (inteiro)", "MEDIA": "MEDIA (real)",
                  "NOME": "NOME (texto)", "LOGICO": "condição"}


class Simbolo:
    def __init__(self, nome, tipo, linha, nivel):
        self.nome = nome
        self.tipo = tipo
        self.linha = linha
        self.nivel = nivel


class TabelaSimbolos:
    """Pilha de escopos; cada escopo é um dicionário nome -> Simbolo."""

    def __init__(self):
        self.escopos = [{}]
        self.historico = []   # todos os símbolos já declarados (para --simbolos)

    def abrir(self):
        self.escopos.append({})

    def fechar(self):
        self.escopos.pop()

    def declarar(self, nome, tipo, linha):
        """Declara `nome` no escopo atual.

        Devolve o par (símbolo, conflito): em caso de redeclaração o símbolo
        novo é None e `conflito` é o que já ocupava o nome neste escopo.
        """
        atual = self.escopos[-1]
        if nome in atual:
            return None, atual[nome]
        s = Simbolo(nome, tipo, linha, len(self.escopos) - 1)
        atual[nome] = s
        self.historico.append(s)
        return s, None

    def buscar(self, nome):
        for escopo in reversed(self.escopos):
            if nome in escopo:
                return escopo[nome]
        return None


class AnalisadorSemantico:
    def __init__(self):
        self.tabela = TabelaSimbolos()
        self.erros = []

    def _erro(self, msg, linha):
        self.erros.append(ErroSemantico(msg, linha))

    def analisar(self, programa: A.Programa):
        for instr in programa.corpo:
            self._instrucao(instr)
        if self.erros:
            raise ErrosSemanticos(self.erros)
        return self.tabela

    # ----------------------------------------------------------- instruções
    def _bloco(self, bloco: A.Bloco):
        self.tabela.abrir()
        for instr in bloco.instrucoes:
            self._instrucao(instr)
        self.tabela.fechar()

    def _instrucao(self, no):
        if isinstance(no, A.Declaracao):
            # o valor é avaliado ANTES de declarar: "ESCALO GOL x <- x!" é erro
            if no.valor is not None:
                t = self._expr(no.valor)
                self._compativel(no.tipo_var, t, f"inicialização de '{no.nome}'", no.linha)
            simbolo, conflito = self.tabela.declarar(no.nome, no.tipo_var, no.linha)
            if conflito:
                self._erro(f"variável '{no.nome}' já declarada neste escopo "
                           f"(linha {conflito.linha}) — regra R2: declaração duplicada",
                           no.linha)
            no.simbolo = simbolo or conflito
        elif isinstance(no, A.Atribuicao):
            t = self._expr(no.valor)
            s = self._usar(no.nome, no.linha)
            no.simbolo = s
            if s:
                self._compativel(s.tipo, t, f"atribuição a '{no.nome}'", no.linha)
        elif isinstance(no, A.Leitura):
            no.simbolos = []
            for nome, linha in zip(no.nomes, no.linhas or [no.linha] * len(no.nomes)):
                no.simbolos.append(self._usar(nome, linha))
        elif isinstance(no, A.Escrita):
            for item in no.itens:
                if self._expr(item) == "LOGICO":
                    self._erro("NARRO não aceita condições, só valores GOL, MEDIA ou NOME "
                               "— regra R7", no.linha)
        elif isinstance(no, A.Se):
            self._condicao(no.condicao, "VAR")
            self._bloco(no.entao)
            if no.senao is not None:
                self._bloco(no.senao)
        elif isinstance(no, A.Enquanto):
            self._condicao(no.condicao, "PRESSAO")
            self._bloco(no.corpo)

    def _condicao(self, no, comando):
        t = self._expr(no)
        if t is not None and t != "LOGICO":
            self._erro(f"a condição de {comando} deve ser uma comparação (ex.: x > 0), "
                       f"obtido {DESCRICAO_TIPO[t]} — regra R7", no.linha)

    def _usar(self, nome, linha):
        s = self.tabela.buscar(nome)
        if s is None:
            self._erro(f"variável '{nome}' usada sem declaração — regra R1: "
                       f"declare com 'ESCALO <tipo> {nome}!' antes de usar", linha)
        return s

    def _compativel(self, destino, origem, contexto, linha):
        if origem is None:           # erro já reportado na expressão
            return
        if origem == "LOGICO":
            self._erro(f"uma condição não pode ser usada na {contexto}: FUT não tem "
                       "variáveis lógicas — regra R7", linha)
            return
        ok =(destino == origem) or (destino == "MEDIA" and origem == "GOL")
        if not ok:
            extra = " (perda da parte fracionária)" if destino == "GOL" and origem == "MEDIA" else ""
            self._erro(f"tipos incompatíveis na {contexto}: esperado {DESCRICAO_TIPO[destino]}, "
                       f"obtido {DESCRICAO_TIPO[origem]}{extra} — regra R3", linha)

    # ----------------------------------------------------------- expressões
    def _expr(self, no):
        """Devolve o tipo da expressão (ou None se houve erro) e anota no nó."""
        t = self._tipo_expr(no)
        if hasattr(no, "tipo"):
            no.tipo = t
        return t

    def _tipo_expr(self, no):
        if isinstance(no, (A.NumInt, A.NumReal, A.Texto)):
            return no.tipo
        if isinstance(no, A.Variavel):
            s = self._usar(no.nome, no.linha)
            no.simbolo = s
            return s.tipo if s else None
        if isinstance(no, A.Negativo):
            t = self._expr(no.expr)
            if t is not None and t not in NUMERICOS:
                self._erro(f"operador '-' unário não se aplica a {DESCRICAO_TIPO[t]} — regra R4",
                           no.linha)
                return None
            return t
        if isinstance(no, A.Binaria):
            te, td = self._expr(no.esq), self._expr(no.dir)
            if no.op == "/" and isinstance(no.dir, (A.NumInt, A.NumReal)) and float(no.dir.valor) == 0:
                self._erro("divisão por zero constante — regra R6", no.linha)
            if te is None or td is None:
                return None
            if te not in NUMERICOS or td not in NUMERICOS:
                ruim = te if te not in NUMERICOS else td
                self._erro(f"operador '{no.op}' não se aplica a {DESCRICAO_TIPO[ruim]}: "
                           f"{DESCRICAO_TIPO[te]} {no.op} {DESCRICAO_TIPO[td]} — regra R4", no.linha)
                return None
            return "MEDIA" if "MEDIA" in (te, td) else "GOL"
        if isinstance(no, A.Logica):
            # o resultado é sempre LOGICO: um operando errado já foi reportado
            # aqui e não deve gerar outro erro no VAR/PRESSAO que contém o nó
            for lado, t in (("esquerda", self._expr(no.esq)), ("direita", self._expr(no.dir))):
                if t is not None and t != "LOGICO":
                    self._erro(f"operador '{no.op}' exige uma condição à {lado}, "
                               f"obtido {DESCRICAO_TIPO[t]} — regra R7", no.linha)
            return "LOGICO"
        if isinstance(no, A.Nao):
            t = self._expr(no.expr)
            if t is not None and t != "LOGICO":
                self._erro(f"operador 'NAO' exige uma condição, obtido {DESCRICAO_TIPO[t]} "
                           "— regra R7", no.linha)
            return "LOGICO"
        if isinstance(no, A.Relacional):
            te, td = self._expr(no.esq), self._expr(no.dir)
            if te is None or td is None:
                return None
            if "LOGICO" in (te, td):
                self._erro(f"o operador '{no.op}' compara valores, não condições: "
                           "use E, OU ou NAO para combinar condições — regra R7", no.linha)
                return None
            if te in NUMERICOS and td in NUMERICOS:
                return "LOGICO"
            if te == "NOME" and td == "NOME":
                if no.op in ("==", "!="):
                    return "LOGICO"
                self._erro(f"textos só podem ser comparados com == ou !=, não com '{no.op}' "
                           "— regra R5", no.linha)
                return None
            self._erro(f"comparação entre tipos incompatíveis: {DESCRICAO_TIPO[te]} {no.op} "
                       f"{DESCRICAO_TIPO[td]} — regra R5", no.linha)
            return None
        raise TypeError(f"nó inesperado: {no!r}")
