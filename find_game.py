import random
import pandas as pd
import os
import time
import requests
import re

_games = {}  
_names = {}
_names_list = {}

def update_games(file_path, api_key):
    new_rows = []
    last_appid = 0 
    while True:
        req = requests.get(
            "https://api.steampowered.com/IStoreService/GetAppList/v1/",
            params={"key": api_key, "max_results": 50000, "last_appid": last_appid},
            timeout=30,)

        req.raise_for_status()
        data = req.json()["response"]

        for app in data.get("apps", []):
            name = remove_emojis(app["name"].lower())
            if name and name not in _games:
                _games[name] = app["appid"]
                _names[name] = name
                new_rows.append({"Name": name, "AppID": app["appid"]})

        if not data.get("have_more_results"):
            break
        last_appid = data ["last_appid"]

    if new_rows:
        cols = pd.read_csv(file_path, nrows=0).columns.tolist()
        pd.DataFrame(new_rows)[cols].to_csv(file_path, mode = "a", header =False, index=False)
    
    return len(new_rows)

def remove_emojis(text): #AI GENERATED
    if not isinstance(text, str):
        return text
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # emoticons
        "\U0001F300-\U0001F5FF"  # symbols & pictographs
        "\U0001F680-\U0001F6FF"  # transport & map symbols
        "\U0001F1E0-\U0001F1FF"  # flags
        "\U00002700-\U000027BF"  # dingbats
        "\U0001F900-\U0001F9FF"  # supplemental symbols
        "\U00002600-\U000026FF"  # misc symbols
        "\U0001FA70-\U0001FAFF"  # symbols extended-A
        "]+", flags=re.UNICODE
    )
    return emoji_pattern.sub('', text).strip()

def load_games(file_path):
    df = pd.read_csv(file_path, usecols=["Name", "AppID"]).dropna()
    df["Name"] = df["Name"].astype(str)
    df["key"] = df["Name"].str.lower()
    df = df.drop_duplicates("key")
    _games.update(zip(df["key"], df["AppID"]))
    _names.update(zip(df["key"], df["Name"]))

def search(query, limit=25):
    q = query.lower().strip()
    if not q:
        return []

    starts, contains = [], []
    for key, name in list(_names.items()):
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