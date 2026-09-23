#!/usr/bin/env python3
"""Gerado pelo transpilador FUT a partir da partida 'final_do_campeonato'."""


def div_gol(a, b):
    """Divisão inteira de FUT: trunca em direção ao zero (-7 / 2 = -3)."""
    q = a // b
    return q + 1 if q < 0 and q * b != a else q


def main():
    tecnico = ""
    minutos_restantes = 90
    ritmo = 0
    minuto = 1
    fator_torcida = 1.5
    print("Nome do tecnico:")
    tecnico = input()
    print("Ritmo do ataque:")
    ritmo = int(input())
    if ritmo < 0:
        ritmo = -ritmo
    sem_parenteses = 2 + 3 * 4
    com_parenteses = (2 + 3) * 4
    print("2 + 3 * 4 = %d | (2 + 3) * 4 = %d" % (sem_parenteses, com_parenteses))
    while minutos_restantes > 0:
        avanco = ritmo + minuto * 10
        minutos_restantes = minutos_restantes - avanco
        print("Lance %d: avanco %d, restam %d" % (minuto, avanco, minutos_restantes))
        minuto = minuto + 1
    if minuto - 1 <= 2:
        print("Vitoria tranquila de %s! Que golaco!" % (tecnico,))
    else:
        print("%s sofreu ate o apito: %d lances." % (tecnico, minuto - 1))
    if tecnico == "Tite":
        print("Bonus da torcida: %g" % (ritmo * fator_torcida,))
    else:
        print("Avanco medio por lance: %d" % (div_gol(90 - minutos_restantes, minuto - 1),))


if __name__ == "__main__":
    main()
