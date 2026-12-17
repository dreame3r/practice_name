from flask import session


def get_rating(mfn):

    user_vals = session.get("ratings", {}).get(str(mfn), [])
    if isinstance(user_vals, (int, float, str)):
        user_vals = [user_vals]
    elif not isinstance(user_vals, list):
        user_vals = []

    if not user_vals:
        return None
    return round(sum(user_vals) / len(user_vals), 1)