#!/usr/bin/env python3
"""Gerado pelo transpilador FUT a partir da partida 'primeira_partida'."""


def main():
    gols_casa = 3
    gols_fora = 0
    saldo = 0
    posse_de_bola = 62.5
    artilheiro = "Ronaldo Fenomeno"
    gols_fora = 1
    saldo = gols_casa - gols_fora
    print("Golaco de %s!" % (artilheiro,))
    print("Saldo da partida: %d" % (saldo,))
    print("Gols ponderados pela posse: %g" % (gols_casa * posse_de_bola,))


if __name__ == "__main__":
    main()
