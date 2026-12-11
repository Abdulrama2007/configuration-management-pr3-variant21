"""CLI: ассемблирование программы и исполнение машинного кода."""
import argparse
import json
from pathlib import Path
from .assembler import parse
from .codec import encode
from .vm import VirtualMachine


def assemble_command(args):
    """Собрать файл и показать число команд, поля и тестовые байты."""
    instructions = parse(args.source.read_text(encoding="utf-8-sig"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(b"".join(encode(i) for i in instructions))
    print(f"Число ассемблированных команд: {len(instructions)}")
    if args.test:
        for item in instructions:
            print(", ".join(f"{k}={v}" for k, v in item.items()))
            print(", ".join(f"0x{byte:02X}" for byte in encode(item)))


def run_command(args):
    """Исполнить бинарный файл и сохранить выбранные ячейки в JSON."""
    vm = VirtualMachine(args.source.read_bytes()).run()
    dump = vm.dump(args.start, args.end)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(dump, indent=2), encoding="utf-8")
    print(f"Дамп памяти [{args.start}, {args.end}]: {args.output}")


def build_parser():
    """Описать подкоманды assemble и run с обязательными путями."""
    parser = argparse.ArgumentParser(description="УВМ, вариант 21")
    commands = parser.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser("assemble", help="Собрать программу")
    assembler.add_argument("source", type=Path)
    assembler.add_argument("output", type=Path)
    assembler.add_argument("--test", action="store_true")
    assembler.set_defaults(action=assemble_command)
    runner = commands.add_parser("run", help="Исполнить программу")
    runner.add_argument("source", type=Path)
    runner.add_argument("output", type=Path)
    runner.add_argument("--start", type=int, required=True)
    runner.add_argument("--end", type=int, required=True)
    runner.set_defaults(action=run_command)
    return parser


def main():
    """Запустить выбранную операцию; ошибки вывести без traceback."""
    parser = build_parser()
    args = parser.parse_args()
    try:
        args.action(args)
    except (ValueError, OSError) as error:
        parser.exit(2, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
