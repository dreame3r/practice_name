from pathlib import Path

from pyirbis import DirectIrbisClient, Term

MST = Path(__file__).resolve().parents[1] / "data" / "IBIS" / "ibis.mst"

# Разница между точным термином и усечением.
def search_book(word: str):
    word = word.strip().upper()

    with DirectIrbisClient(MST) as db:
        q = Term("K=", word, truncate=True)
        total_count = db.search_count(q) 
        indexes = db.search(q)   
    return total_count, indexes   
    
