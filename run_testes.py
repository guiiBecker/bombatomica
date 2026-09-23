#!/usr/bin/env python3
"""Executa a suíte de testes.

Cada .fut em testes/ declara na 1ª linha o resultado esperado:
    // ESPERADO: OK | ERRO LÉXICO | ERRO SINTÁTICO | ERRO SEMÂNTICO
Para os válidos, o C gerado vai para gerados/ e é verificado com gcc (se houver).
"""

import glob
import os
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))


def main():
    gcc = shutil.which("gcc") or shutil.which("cc") or shutil.which("clang")
    os.makedirs(os.path.join(RAIZ, "gerados"), exist_ok=True)
    fontes = sorted(glob.glob(os.path.join(RAIZ, "testes", "*.fut")))
    falhas = 0
    for fonte in fontes:
        nome = os.path.splitext(os.path.basename(fonte))[0]
        with open(fonte, encoding="utf-8") as f:
            esperado = f.readline().split("ESPERADO:")[1].strip()
        saida_c = os.path.join(RAIZ, "gerados", nome + ".c")
        r = subprocess.run([sys.executable, os.path.join(RAIZ, "futc.py"), fonte, "-o", saida_c],
                           capture_output=True, text=True, encoding="utf-8")
        mensagem = (r.stderr or r.stdout).strip().splitlines()
        if esperado == "OK":
            ok = r.returncode == 0
            if ok and gcc:
                c = subprocess.run([gcc, "-Wall", "-Werror", "-fsyntax-only", saida_c],
                                   capture_output=True, text=True)
                ok = c.returncode == 0
                mensagem = [f"C gerado em gerados/{nome}.c "
                            f"(gcc: {'ok' if ok else c.stderr.strip()})"]
        else:
            ok = r.returncode != 0 and bool(mensagem) and mensagem[0].startswith(f"[{esperado}]")
        falhas += not ok
        print(f"[{'PASSOU' if ok else 'FALHOU'}] {nome}  (esperado: {esperado})")
        for linha in mensagem:
            if linha:
                print("         " + linha)
    print(f"\n{len(fontes) - falhas}/{len(fontes)} testes passaram.")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
