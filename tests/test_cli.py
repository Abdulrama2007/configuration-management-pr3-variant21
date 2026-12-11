"""Проверки реальных CLI-процессов и файлов JSON."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    """Запуск из командной строки без внешних зависимостей."""

    def invoke(self, *args):
        """Выполнить команду УВМ с перехватом вывода."""
        return subprocess.run([sys.executable, "-m", "src", *map(str, args)],
                              cwd=ROOT, capture_output=True, text=True)

    def test_assemble_and_run(self):
        """Собрать файл, запустить его и прочитать настоящий дамп."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "program.bin"
            dump = Path(directory) / "dump.json"
            result = self.invoke("assemble", "examples/bitreverse.asm",
                                 binary, "--test")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("A=70", result.stdout)
            result = self.invoke("run", binary, dump,
                                 "--start", 200, "--end", 200)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(dump.read_text()),
                             {"200": 2952790016})

    def test_bad_binary(self):
        """Повреждённый бинарный файл приводит к коду завершения 2."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "bad.bin"
            binary.write_bytes(b"\0")
            result = self.invoke("run", binary, Path(directory) / "out.json",
                                 "--start", 0, "--end", 0)
            self.assertEqual(result.returncode, 2)
            self.assertNotIn("Traceback", result.stderr)
