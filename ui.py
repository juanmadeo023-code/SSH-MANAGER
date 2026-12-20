import os
import sys

GREEN = "\033[92m"
YELLOW = "\033[93m"
DIM = "\033[2m"
RESET = "\033[0m"

def colors_enabled():
    return sys.stdout.isatty() and os.environ.get("NO_COLOR") is None

def paint(text, color):
    return f"{color}{text}{RESET}" if colors_enabled() else text

def clear():
    if sys.stdout.isatty():
        os.system("clear")

def header():
    print(paint("╔══════════════════════════════════════════════════════╗", GREEN))
    print(paint("║              VPS MANAGER PRO  •  v3.0                 ║", GREEN))
    print(paint("║       MULTI-SERVER SSH  |  UBUNTU  |  DEBIAN          ║", YELLOW))
    print(paint("╚══════════════════════════════════════════════════════╝", GREEN))

def menu(title, items):
    print("\n" + paint(f"── {title} ──", YELLOW))
    for key, label in items:
        print(f"  {paint(f'[{key}]', GREEN)} {label}")
    print(f"  {paint('[0]', YELLOW)} Volver / salir")

def ask(prompt):
    return input(paint(prompt, YELLOW)).strip()

def show_result(result):
    if result.stdout:
        print(result.stdout.rstrip())
    if result.stderr:
        print(paint(result.stderr.rstrip(), YELLOW))
    if result.returncode == 0:
        print(paint("✓ Operación completada.", GREEN))
    else:
        print(paint(f"✗ Error (código {result.returncode}).", YELLOW))
