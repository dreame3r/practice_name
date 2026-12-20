from pathlib import Path

from pyirbis import DirectIrbisClient, Term

MST = Path(__file__).resolve().parent / "data" / "IBIS" / "ibis.mst"


def _surname(author: str) -> str:
    return author.strip().split()[0].upper() if author.strip() else ""


def get_title(record):
    t = record.fm(200, "a") or record.fm(461, "c") or record.fm(933)
    if isinstance(t, list):
        t = t[0] if t else None
    return t or f"Запись № {record.mfn}"


def get_authors(record):
    raw = record.fm(700, "a")
    gs = record.fm(700, "g")
    if not raw:
        f = record.fm(200, "f")
        return [f] if f else []
    if not isinstance(raw, list):
        raw = [raw]
    if not isinstance(gs, list):
        gs = [gs] if gs else []
    res = []
    for i, a in enumerate(raw):
        if not a:
            continue
        g = gs[i] if i < len(gs) else ""
        res.append((a + " " + (g or "")).strip())
    return res


def read_db(ids: list, db=None):
    if db is not None:
        out = []
        for mfn in ids:
            try:
                r = db.read_record(mfn)
                if r:
                    out.append(r)
            except Exception:
                pass
        return out
    with DirectIrbisClient(MST) as db:
        return read_db(ids, db)


def search_book(word: str):
    word = word.strip().upper()
    with DirectIrbisClient(MST) as db:
        q = Term("K=", word, truncate=True)
        total_count = db.search_count(q)
        indexes = db.search(q)
    return total_count, indexes


def same_author_books(mfn: int) -> list[dict]:
    with DirectIrbisClient(MST) as db:
        records = read_db([mfn], db)
        if not records or not records[0]:
            return []
        one_book = records[0]

        surnames = {_surname(a) for a in get_authors(one_book) if _surname(a)}
        if not surnames:
            return []

        found_mfns: set[int] = set()
        for surname in surnames:
            q = Term("A=", surname, truncate=True)
            found_mfns.update(db.search(q) or [])

        found_mfns.discard(mfn)
        if not found_mfns:
            return []

        records_found = read_db(list(found_mfns), db)

    book_list = []
    for book_item in records_found:
        if not book_item:
            continue
        book_surnames = {_surname(a) for a in get_authors(book_item) if _surname(a)}
        if not surnames & book_surnames:
            continue
        book_list.append({
            "mfn": book_item.mfn if hasattr(book_item, "mfn") else None,
            "title": get_title(book_item),
            "authors": get_authors(book_item),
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