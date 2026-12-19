from pathlib import Path

from pyirbis import DirectIrbisClient, Term

MST = Path(__file__).resolve().parent / "data" / "IBIS" / "ibis.mst"

def read_db(ids: list):
    with DirectIrbisClient(MST) as db:
        records = [db.read_record(mfn) for mfn in ids]
    return records

def search_book(word: str):
    word = word.strip().upper()
    with DirectIrbisClient(MST) as db:
        q = Term("K=", word, truncate=True)
        total_count = db.search_count(q)
        indexes = db.search(q)
    return total_count, indexes

def get_title(record) -> str:
    title = record.fm(200, "a")
    if isinstance(title, list):
        return title[0] if title else ""
    return title or ""

def get_authors(record) -> list[str]:
    raw = record.fm(700, "a")
    if not raw:
        return []
    if isinstance(raw, list):
        return [a for a in raw if a]
    return [raw]

def same_author_books(mfn: int) -> list[dict]:
    records = read_db([mfn])
    if not records or not records[0]:
        return []
    one_book = records[0]

    authors = get_authors(one_book)
    if not authors:
        return []

    found_mfns: set[int] = set()
    for author in authors:
        word = author.strip().upper()
        with DirectIrbisClient(MST) as db:
            q = Term("A=", word, truncate=False)
            related = db.search(q) or []
        found_mfns.update(related)

    found_mfns.discard(mfn)
    if not found_mfns:
        return []

    records_found = read_db(list(found_mfns))

    book_list = []
    for book_item in records_found:
        if not book_item:
            continue
        book_authors = [a.strip().upper() for a in get_authors(book_item)]
        if not set(a.strip().upper() for a in authors) & set(book_authors):
            continue
        book_list.append({
            "mfn": book_item.mfn if hasattr(book_item, "mfn") else None,
            "title": get_title(book_item),
        })
    return book_list

def get_book_page_data(mfn: int):
    records = read_db([mfn])
    if not records or not records[0]:
        return None, []

    one_book = {
        "mfn": mfn,
        "title": get_title(records[0]),
        "authors": get_authors(records[0]),
    }
    book_list = same_author_books(mfn)
    return one_book, book_list

#from podborka import get_book_page_data
#@app.get("/book_one/<int:mfn>")
#def book_one(mfn: int):
    one_book, book_list = get_book_page_data(mfn)
    if one_book is None:
        return "", 200
    return render_template("podborka.html", one_book=one_book, book_list=book_list)