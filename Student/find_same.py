from pathlib import Path

from pyirbis import DirectIrbisClient, Term

BASE = Path(__file__).resolve().parent
MST = BASE / "data" / "IBIS" / "ibis.mst"
if not MST.exists():
    MST = BASE.parent / "data" / "IBIS" / "ibis.mst"


def get_title(record):
    t = record.fm(200, "a") or record.fm(461, "c") or record.fm(933)
    if isinstance(t, list):
        t = t[0] if t else None
    return t or f"Запись № {record.mfn}"


def get_authors(record):
    raw = record.fm(700, "a")
    if not raw:
        f = record.fm(200, "f")
        return [f] if f else []
    if isinstance(raw, list):
        return [a for a in raw if a]
    return [raw]


def get_author_full(record):
    res = []
    raw = record.fm(700, "a")
    if isinstance(raw, list):
        raw = raw[0] if raw else None
    g = record.fm(700, "g")
    if isinstance(g, list):
        g = g[0] if g else None
    if raw:
        res.append((raw + " " + (g or "")).strip())
    else:
        f = record.fm(200, "f")
        if f:
            res.append(f)
    return res


def read_records(ids):
    with DirectIrbisClient(MST) as db:
        out = []
        for mfn in ids:
            try:
                r = db.read_record(mfn)
                if r:
                    out.append(r)
            except Exception:
                pass
        return out


def same_author_books(mfn):
    records = read_records([mfn])
    if not records:
        return []
    book = records[0]
    authors = get_authors(book)
    if not authors:
        return []

    found = set()
    for a in authors:
        surname = a.strip().upper()
        with DirectIrbisClient(MST) as db:
            q = Term("A=", surname, truncate=True)
            ids = db.search(q) or []
        found.update(ids)

    found.discard(mfn)
    if not found:
        return []

    result = []
    for r in read_records(list(found)):
        result.append({
            "mfn": r.mfn,
            "title": get_title(r),
            "authors": get_author_full(r),
        })
    return result


def get_book_page_data(mfn):
    records = read_records([mfn])
    if not records:
        return None, []

    rec = records[0]
    one_book = {
        "mfn": mfn,
        "title": get_title(rec),
        "authors": get_author_full(rec),
    }
    return one_book, same_author_books(mfn)