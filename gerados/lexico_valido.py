#!/usr/bin/env python3
"""Gerado pelo transpilador FUT a partir da partida 'teste_lexico_valido'."""


def div_gol(a, b):
    """Divisão inteira de FUT: trunca em direção ao zero (-7 / 2 = -3)."""
    q = a // b
    return q + 1 if q < 0 and q * b != a else q


def main():
    gols = 10
    _reserva2 = 0
    nota = 7.25
    jogador = "Pele"
    aviso = "aspas \"dentro\", barra \\, tab\te quebra\n"
    VARIAVEL = 1
    gols = int(input())
    _reserva2 = int(input())
    gols = (gols + 2) * 3 - div_gol(4, 2)
    _reserva2 = -_reserva2 + VARIAVEL
    nota = nota * 2.0
    if gols == 10 and jogador != "Zico":
        print("gols: %d | nota: %g" % (gols, nota))
    else:
        print("%s" % (aviso,))
    while gols > 0 and not nota <= 5.0:
        gols = gols - 1
    if gols < 3 or _reserva2 >= 1:
        print("fim do teste")


if __name__ == "__main__":
    main()
