#!/usr/bin/env python3
"""Gerado pelo transpilador FUT a partir da partida 'escopos'."""


def main():
    camisa = 1
    estadio = "Maracana"
    media = float(7 // 2)
    if camisa <= 1:
        camisa__1 = "10 do Pele"
        print("camisa interna: %s" % (camisa__1,))
    if estadio != "Morumbi":
        estadio = "Mineirao"
    media = media + 0.5
    print("camisa externa: %d | estadio: %s | media: %g" % (camisa, estadio, media))
    print("Voce disse \"golaco\"? 100% sim!")


if __name__ == "__main__":
    main()
