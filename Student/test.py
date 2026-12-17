from pathlib import Path
from pyirbis import DirectIrbisClient

MST = Path("data/IBIS/ibis.mst")

with DirectIrbisClient(MST) as db:
    record = db.read_record(1)

    for field in record.fields:
        print(field)
        print ()