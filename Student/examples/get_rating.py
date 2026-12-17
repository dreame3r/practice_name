from flask import session


def get_rating(record, mfn):
    values = []

    raw = record.fm(913, "a") or record.fm(913)
    if raw:
        if isinstance(raw, str):
            raw = [raw]
        for v in raw:
            try:
                values.append(float(str(v).replace(",", ".")))
            except ValueError:
                pass

    user_vals = session.get("ratings", {}).get(str(mfn), [])
    if isinstance(user_vals, (int, float, str)):
        user_vals = [user_vals]
    elif not isinstance(user_vals, list):
        user_vals = []

    for uv in user_vals:
        try:
            values.append(float(uv))
        except ValueError:
            pass

    if not values:
        return None
    return round(sum(values) / len(values), 1)