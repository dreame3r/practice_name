from pathlib import Path

from pyirbis import DirectIrbisClient

MST = Path(__file__).resolve().parents[1] / "data" / "IBIS" / "ibis.mst"

# Для другого документа измените номер.
def read_db(ids: list):
    with DirectIrbisClient(MST) as db:
        records = [db.read_record(mfn) for mfn in ids]    #сбор всех подходящих записей в единый список 
    return records
