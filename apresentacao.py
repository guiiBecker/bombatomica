#!/usr/bin/env python3
"""Gerado pelo transpilador FUT a partir da partida 'final_da_copa'."""


def main():
    time = ""
    gols = 0
    sofridos = 0
    minuto = 0
    gols_por_tempo = 0.0
    print("Qual time entra em campo?")
    time = input()
    print("Quantos gols o %s marcou?" % (time,))
    gols = int(input())
    print("Quantos gols o %s sofreu?" % (time,))
    sofridos = int(input())
    while minuto < 90:
        minuto = minuto + 30
        print("Minuto %d: segue o jogo!" % (minuto,))
    gols_por_tempo = gols / 2.0
    print("Media de gols por tempo: %g" % (gols_por_tempo,))
    if gols >= 3 and sofridos == 0:
        print("GOLEADA sem sofrer gol!")
    if gols >= 3 or sofridos >= 3:
        print("Jogo cheio de gols!")
    if not gols < sofridos:
        print("O %s nao perdeu!" % (time,))
    else:
        print("Derrota do %s..." % (time,))


if __name__ == "__main__":
    main()
