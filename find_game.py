import random
import pandas as pd

_games = {}  
_names = {}
_names_list = {}

def load_games(file_path):
    df = pd.read_csv(file_path, usecols=["Name", "AppID"]).dropna()
    df["Name"] = df["Name"].astype(str)
    df["key"] = df["Name"].str.lower()
    df = df.drop_duplicates("key")
    df = df.drop_duplicates("Name")
    _games.update(zip(df["Name"], df["AppID"]))
    _names.update(zip(df["key"], df["Name"]))

def search(query, limit=25):
    q = query.lower().strip()
    if not q:
        return []

    starts, contains = [], []
    for key, name in _names.items():
        if key.startswith(q):
            starts.append(name)
        elif q in key:
            contains.append(name)

    return (starts + contains)[:limit]

class FindGame:
    def __init__(self, name):
        self.name = name.lower()

    def retrieve_data(self, file_path=None):
        appid = _games.get(self.name)
        return int(appid) if appid is not None else None