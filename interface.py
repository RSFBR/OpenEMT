"""
interface.py
Interface de terminal: logo, saudação, informações, menus de seleção com
Voltar / Ajuda, confirmação de ações e barra de progresso.
"""
import datetime as _dt
import getpass
import os
import platform
import shutil
import sys
import time

BACK = "__voltar__"
EXIT = "__sair__"


class ExitProgram(SystemExit):
    """Levantada pela opção 's) Sair' de qualquer menu."""
_W = min(shutil.get_terminal_size((90, 20)).columns, 90)


def _line(ch="─"):
    print(ch * _W)


def print_logo():
    try:
        import pyfiglet
        print(pyfiglet.figlet_format("OpenEMT", font="slant"))
    except Exception:
        print("\n  O p e n E M T\n")


def print_greeting():
    agora = _dt.datetime.now()
    try:
        usuario = getpass.getuser()
    except Exception:
        usuario = os.environ.get("USERNAME") or os.environ.get("USER") or "usuário"
    h = agora.hour
    saud = "Bom dia" if 5 <= h < 12 else "Boa tarde" if 12 <= h < 18 else "Boa noite"
    fuso = time.tzname[time.localtime().tm_isdst > 0] if time.tzname else ""
    local = platform.node() or "este computador"
    print(f"{saud}, {usuario}!")
    print(f"{agora:%d/%m/%Y %H:%M} ({fuso}) · {local}")
    _line()


def print_info():
    _line("═")
    print("OpenEMT · simulação de transitórios eletromagnéticos de manobra")
    _line("═")
    print("Desenvolvido por Renan da Silva Freitas, em 2026.")
    print("Projeto final da disciplina Transitórios Eletromagnéticos de Potência (2026.2),")
    print("ministrada pelo professor Sergio Gomes Junior, no Programa de Pós-Graduação em")
    print("Engenharia Elétrica e de Telecomunicações (PPGEET) da Universidade Federal")
    print("Fluminense (UFF).")
    print()
    print("O programa lê um caso no formato .atp, monta os modelos de acompanhamento de")
    print("cada elemento (método de Dommel, regra trapezoidal) e simula transitórios de")
    print("manobra trifásicos: energização e religamento de linhas, faltas, disjuntores")
    print("com abertura no zero de corrente e para-raios ZnO.")
    _line()


def menu_select(options, title, stage=None, allow_back=True, allow_help=True, allow_exit=True):
    """Mostra um menu numerado. Devolve o índice escolhido ou BACK.
    A opção '?' mostra a ajuda da etapa e volta ao mesmo menu; 's' sai do
    programa (com confirmação) levantando ExitProgram."""
    from help import show_help
    while True:
        print()
        _line()
        print(title)
        _line()
        for i, op in enumerate(options, 1):
            print(f"  {i}) {op}")
        if allow_back:
            print("  v) Voltar ao menu anterior")
        if allow_help:
            print("  ?) Ajuda")
        if allow_exit:
            print("  s) Sair")
        try:
            r = input("> ").strip().lower()
        except EOFError:
            raise ExitProgram(0)
        if r == "?" and allow_help:
            show_help(stage or "main")
            continue
        if r == "v" and allow_back:
            return BACK
        if r == "s" and allow_exit:
            if confirm_action("Sair do OpenEMT?"):
                raise ExitProgram(0)
            continue
        if r.isdigit() and 1 <= int(r) <= len(options):
            return int(r) - 1
        print("Opção inválida. Digite o número de uma opção.")


def confirm_action(msg):
    while True:
        try:
            r = input(f"{msg} [s/n] ").strip().lower()
        except EOFError:
            return False
        if r in ("s", "sim", "y"):
            return True
        if r in ("n", "nao", "não"):
            return False
        print("Responda s ou n.")


def ask_float(prompt, default, allow_zero=False):
    while True:
        r = input(f"{prompt} [{default:g}]: ").strip().replace(",", ".")
        if r == "":
            return default
        try:
            x = float(r)
            if x > 0 or (allow_zero and x == 0):
                return x
        except ValueError:
            pass
        print("Digite um número " + ("maior ou igual a zero." if allow_zero else "positivo."))


def print_process_bar(i, total, prefix="Simulando", width=40):
    frac = i / total if total else 1.0
    fill = int(width * frac)
    bar = "█" * fill + "·" * (width - fill)
    sys.stdout.write(f"\r{prefix} |{bar}| {100 * frac:5.1f}%")
    sys.stdout.flush()
    if i >= total:
        sys.stdout.write("\n")


def print_table(df, max_rows=40):
    if df is None or len(df) == 0:
        print("  (vazio)")
        return
    import pandas as pd
    with pd.option_context("display.max_rows", max_rows, "display.width", _W,
                           "display.float_format", lambda x: f"{x:.4g}"):
        print(df.to_string(index=False, max_rows=max_rows))
