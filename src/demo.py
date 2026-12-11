"""Воспроизводимый запуск примеров через настоящий CLI."""
import subprocess
import sys
from pathlib import Path


def invoke(*arguments):
    """Выполнить команду проекта и проверить код завершения."""
    subprocess.run([sys.executable, "-m", "src", *arguments], check=True)


def main():
    """Собрать и исполнить все демонстрации, сохранив JSON-дампы."""
    Path("build").mkdir(exist_ok=True)
    invoke("assemble", "examples/spec.asm", "build/spec.bin", "--test")
    examples = [("copy", "100", "202"),
                ("bitreverse", "100", "200")]
    examples += [(f"vector{i}", "100", "207") for i in range(1, 4)]
    for name, start, end in examples:
        binary = f"build/{name}.bin"
        invoke("assemble", f"examples/{name}.asm", binary)
        invoke("run", binary, f"results/{name}.json",
               "--start", start, "--end", end)


if __name__ == "__main__":
    main()
