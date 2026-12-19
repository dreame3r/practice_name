"""Стартовая страница. Поиск и отображение результатов предстоит добавить."""
from pathlib import Path

from examples.search import search_book
from examples.read_record import read_db
from examples.get_rating import get_rating
from podborka import get_book_page_data

from flask import Flask, render_template, request, session, redirect, url_for

app = Flask(__name__)
app.secret_key = "ibis-secret-key"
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
            rating = get_rating(record.mfn)

            book["mfn"] = record.mfn 
            book["title"] = title
            book["author"] = author
            book["year"] = record.fm(210, "d") or ""
            book["rating"] = rating

            books.append(book)

        if sort == "author":
            books.sort(key=lambda b: b["author"].lower())
        elif sort == "year":
            books.sort(key=lambda b: b["year"].lower())
        elif sort == "title":
            books.sort(key=lambda b: b["title"].lower())

        ten_books = books[:10]



    return render_template("index.html", word=word, books=ten_books, count=count, sort=sort)

@app.post("/rate")
def rate():
    mfn = request.form.get("mfn")
    value = request.form.get("value")
    q = request.form.get("q", "")
    sort = request.form.get("sort", "")

    if mfn and value:
        try:
            val = int(value)
            if 1 <= val <= 5:
                ratings = session.get("ratings", {})
                lst = ratings.get(str(mfn), [])
                if isinstance(lst, (int, float, str)):
                    lst = [lst]
                lst.append(val)
                ratings[str(mfn)] = lst
                session["ratings"] = ratings
        except ValueError:
            pass

    params = {}
    if q:
        params["q"] = q
    if sort:
        params["sort"] = sort
    return redirect(url_for("index", **params))

@app.get("/book_one/<int:mfn>")
def book_one(mfn: int):
    one_book, book_list = get_book_page_data(mfn)
    if one_book is None:
        return "", 200
    return render_template("podborka.html", one_book=one_book, book_list=book_list)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
