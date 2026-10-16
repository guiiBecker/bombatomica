#!/usr/bin/env python3
"""Gerado pelo transpilador FUT a partir da partida 'escopos'."""


def div_gol(a, b):
    """Divisão inteira de FUT: trunca em direção ao zero (-7 / 2 = -3)."""
    q = a // b
    return q + 1 if q < 0 and q * b != a else q


def main():
    camisa = 1
    estadio = "Maracana"
    media = float(div_gol(7, 2))
    recuo = div_gol(-7, 2)
    if camisa <= 1:
        camisa__1 = "10 do Pele"
        print("camisa interna: %s" % (camisa__1,))
    if estadio != "Morumbi":
        estadio = "Mineirao"
    media = media + 0.5
    print("camisa externa: %d | estadio: %s | media: %g" % (camisa, estadio, media))
    print("recuo: %d" % (recuo,))
    print("Voce disse \"golaco\"? 100% sim!")


if __name__ == "__main__":
    main()
