#!/usr/bin/env python3
"""Executa a suíte de testes.

Cada .fut em testes/ declara na 1ª linha o resultado esperado:
    // ESPERADO: OK | ERRO LÉXICO | ERRO SINTÁTICO | ERRO SEMÂNTICO
Para os válidos, o Python gerado vai para gerados/ e tem a sintaxe verificada.
"""

import glob
import os
import subprocess
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))


def main():
    os.makedirs(os.path.join(RAIZ, "gerados"), exist_ok=True)
    fontes = sorted(glob.glob(os.path.join(RAIZ, "testes", "*.fut")))
    falhas = 0
    for fonte in fontes:
        nome = os.path.splitext(os.path.basename(fonte))[0]
        with open(fonte, encoding="utf-8") as f:
            esperado = f.readline().split("ESPERADO:")[1].strip()
        saida_py = os.path.join(RAIZ, "gerados", nome + ".py")
        r = subprocess.run([sys.executable, os.path.join(RAIZ, "futc.py"), fonte, "-o", saida_py],
                           capture_output=True, text=True, encoding="utf-8")
        mensagem = (r.stderr or r.stdout).strip().splitlines()
        if esperado == "OK":
            ok = r.returncode == 0
            if ok:
                ok, detalhe = verificar_sintaxe(saida_py)
                mensagem = [f"Python gerado em gerados/{nome}.py (sintaxe: {detalhe})"]
        else:
            ok = r.returncode != 0 and bool(mensagem) and mensagem[0].startswith(f"[{esperado}]")
        falhas += not ok
        print(f"[{'PASSOU' if ok else 'FALHOU'}] {nome}  (esperado: {esperado})")
        for linha in mensagem:
            if linha:
                print("         " + linha)
    print(f"\n{len(fontes) - falhas}/{len(fontes)} testes passaram.")
    return 1 if falhas else 0


def verificar_sintaxe(arquivo_py):
    """Confere que o Python gerado ao menos compila. Devolve (ok, detalhe)."""
    with open(arquivo_py, encoding="utf-8") as f:
        codigo = f.read()
    try:
        compile(codigo, arquivo_py, "exec")
    except SyntaxError as e:
        return False, f"{e.msg} (linha {e.lineno})"
    return True, "ok"


if __name__ == "__main__":
    sys.exit(main())
