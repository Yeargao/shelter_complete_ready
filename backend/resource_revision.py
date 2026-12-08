"""Stream the exact legacy json.dumps(list_of_dicts) bytes into the CAS digest."""
import json


def update_rows_digest(digest, rows):
    digest.update(b'[')
    for index,row in enumerate(rows):
        if index:digest.update(b', ')
        digest.update(json.dumps(dict(row),sort_keys=True,default=str).encode())
    digest.update(b']')
