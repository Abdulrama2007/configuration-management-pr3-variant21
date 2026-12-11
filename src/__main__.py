"""Командная строка проекта."""
import argparse
import json
from pathlib import Path
from .assembler import parse


def main():
    """Прочитать программу и показать промежуточное представление."""
    parser = argparse.ArgumentParser(description="УВМ, вариант 21")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    program = parse(args.source.read_text(encoding="utf-8"))
    args.output.write_text(json.dumps(program), encoding="utf-8")
    if args.test:
        print(json.dumps(program, indent=2))


if __name__ == "__main__":
    main()
