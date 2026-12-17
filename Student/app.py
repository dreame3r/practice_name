"""Стартовая страница. Поиск и отображение результатов предстоит добавить."""
from pathlib import Path

from examples.search import search_book
from examples.read_record import read_db

from flask import Flask, render_template, request

app = Flask(__name__)
MST = Path(__file__).resolve().parent / "data" / "IBIS" / "ibis.mst"


@app.get("/")
def index():
    word = request.args.get("q", "").strip()
    sort = request.args.get("sort", "")
    message = ""
    books = []
    ten_books = []
    count = 0
    
    if "q" in request.args:

        if not word:
            message = "Введите, пожалуйста, слово. Поле поиска не должно быть пустым."
            return render_template("index.html", message=message)
        
        count, index_list = search_book(word)
        records = read_db(index_list)

        if not records:
            return render_template("index.html", message="Совпадений не найдено")

        for record in records:
            book = {}

            title = (
                record.fm(200, "a")
                or record.fm(461, "c")
                or record.fm(933)
                or f"Запись № {record.mfn}"
            )

            surname = record.fm(700, "a") or ""
            name = record.fm(700, "g") or ""
            author = (surname + " " + name).strip() or record.fm(200, "f") or ""

            book["mfn"] = record.mfn 
            book["title"] = title
            book["author"] = author
            book["year"] = record.fm(210, "d") or ""

            books.append(book)

        if sort == "author":
            books.sort(key=lambda b: b["author"].lower())
        elif sort == "year":
            books.sort(key=lambda b: b["year"].lower())
        elif sort == "title":
            books.sort(key=lambda b: b["title"].lower())

        ten_books = books[:10]

    return render_template("index.html", word=word, books=ten_books, count=count, sort=sort)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
