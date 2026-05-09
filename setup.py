#!/usr/bin/env python3
"""
setup.py - Alien Invaders dependency installer and launcher

Creates an isolated virtual environment, installs requirements,
and optionally launches the game. Won't touch your system Python.

Usage:
    python setup.py              # install deps + launch game
    python setup.py --install-only   # just install, don't launch
"""

import subprocess
import sys
import os
import argparse
import venv

# Use abspath so paths with spaces (e.g. "Carlos Alvarez") don't get split
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
VENV_DIR = os.path.join(BASE_DIR, ".venv")
GAME_FILE = os.path.join(BASE_DIR, "alien_invaders.py")
REQ_FILE  = os.path.join(BASE_DIR, "requirements.txt")


def get_venv_python():
    if sys.platform == "win32":
        return os.path.join(VENV_DIR, "Scripts", "python.exe")
    return os.path.join(VENV_DIR, "bin", "python")


def get_venv_pip():
    if sys.platform == "win32":
        return os.path.join(VENV_DIR, "Scripts", "pip.exe")
    return os.path.join(VENV_DIR, "bin", "pip")


def create_venv():
    if os.path.isdir(VENV_DIR):
        print(f"[v] Virtual environment already exists at {VENV_DIR}")
        return
    print("[~] Creating virtual environment...")
    venv.create(VENV_DIR, with_pip=True)
    print(f"[v] Virtual environment created at {VENV_DIR}")


def install_requirements():
    python = get_venv_python()
    pip    = get_venv_pip()

    # Upgrade pip silently
    subprocess.run(
        [python, "-m", "pip", "install", "--upgrade", "pip"],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    print("[~] Installing dependencies from requirements.txt...")
    result = subprocess.run([pip, "install", "-r", REQ_FILE])
    if result.returncode != 0:
        print("[x] Dependency installation failed. See errors above.")
        sys.exit(1)
    print("[v] All dependencies installed.")


def verify_imports():
    python = get_venv_python()
    print("[~] Verifying imports...")
    result = subprocess.run(
        [python, "-c", "import pygame; print(f'    pygame {pygame.__version__}')"]
    )
    if result.returncode != 0:
        print("[x] Import check failed.")
        sys.exit(1)
    print("[v] All imports OK.")


def launch_game():
    python = get_venv_python()
    print("[~] Launching game...\n")
    # Pass as list so subprocess handles spaces in paths correctly
    # os.execv does NOT handle spaces on Windows -- this does
    result = subprocess.run([python, GAME_FILE])
    sys.exit(result.returncode)


def main():
    parser = argparse.ArgumentParser(description="Alien Invaders setup & launcher")
    parser.add_argument(
        "--install-only",
        action="store_true",
        help="Install dependencies without launching the game",
    )
    args = parser.parse_args()

    for f in [GAME_FILE, REQ_FILE]:
        if not os.path.isfile(f):
            print(f"[x] Missing file: {f}")
            sys.exit(1)

    create_venv()
    install_requirements()
    verify_imports()

    if args.install_only:
        print("\n[v] Setup complete. Run the game anytime with:")
        print("    python setup.py")
    else:
        launch_game()


if __name__ == "__main__":
    main()