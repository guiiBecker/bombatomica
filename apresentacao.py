#!/usr/bin/env python3
"""Gerado pelo transpilador FUT a partir da partida 'resumo_da_partida'."""


def main():
    time = ""
    gols = 0
    sofridos = 0
    gol_atual = 1
    aproveitamento = 0.0
    print("Qual time jogou?")
    time = input()
    print("Quantos gols o %s marcou?" % (time,))
    gols = int(input())
    print("Quantos gols o %s sofreu?" % (time,))
    sofridos = int(input())
    print("")
    print("Placar final: %s %d x %d adversário" % (time, gols, sofridos))
    while gol_atual <= gols:
        print("GOOOL número %d do %s!" % (gol_atual, time))
        gol_atual = gol_atual + 1
    if gols + sofridos > 0:
        aproveitamento = gols * 100.0 / (gols + sofridos)
        print("O %s fez %g%% dos gols do jogo." % (time, aproveitamento))
    if gols > sofridos and sofridos == 0:
        print("Vitória sem sofrer gol!")
    if gols - sofridos >= 3 or sofridos - gols >= 3:
        print("Foi goleada!")
    if not gols < sofridos:
        print("O %s não perdeu!" % (time,))
    else:
        print("Derrota do %s..." % (time,))


if __name__ == "__main__":
    main()
