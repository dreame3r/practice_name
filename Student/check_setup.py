"""Проверка комплекта без сетевых обращений. Не проверяет работу студента."""
import hashlib
import sys
from pathlib import Path
from importlib.metadata import version

root = Path(__file__).resolve().parent


def check():
    from flask import Flask
    from pyirbis import DirectIrbisClient, Term

    print("Python", sys.version.split()[0], "Flask", version("flask"), "PyIrbis", version("pyirbis"))
    if version("pyirbis") != "1.0.0+lab.1":
        raise RuntimeError("Установите учебную сборку PyIrbis из packages")
    for row in (root / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        checksum, name = row.split("  ", 1)
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != checksum:
            raise RuntimeError(f"Файл изменён. Восстановите {name} из исходного архива")
    with DirectIrbisClient(root / "data" / "IBIS" / "ibis.mst") as db:
        title = db.read_record(1).fm(200, "a")
        if title != "Android для пользователя" or db.search_count(Term("G=", "2013")) != 13:
            raise RuntimeError("Проверьте содержимое data/IBIS")
        print("MFN 1 —", title)
    print("Проверка пройдена. Файлы целы, Flask и PyIrbis доступны.")


if __name__ == "__main__":
    try:
        check()
    except Exception as error:
        sys.exit(f"Проверка не пройдена. {error}. См. README.md")
