"""Командная строка ассемблера."""
import argparse
from pathlib import Path
from .assembler import parse
from .codec import encode


def main():
    """Собрать исходный файл и вывести число команд и тестовые байты."""
    parser = argparse.ArgumentParser(description="УВМ, вариант 21")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    instructions = parse(args.source.read_text(encoding="utf-8"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(b"".join(encode(i) for i in instructions))
    print(f"Число ассемблированных команд: {len(instructions)}")
    if args.test:
        for item in instructions:
            print(", ".join(f"{k}={v}" for k, v in item.items()))
            print(", ".join(f"0x{byte:02X}" for byte in encode(item)))


if __name__ == "__main__":
    main()
