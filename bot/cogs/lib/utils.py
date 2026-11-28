import datetime
import json
import random
import re
import string
import traceback
import typing

import requests


def dict_get(dictionary, key, default_value=None) -> typing.Any:
    if key in dictionary:
        return dictionary[key] or default_value
    else:
        return default_value


def get_scalar_result(conn, sql, default_value=None, *args) -> typing.Any:
    cursor = conn.cursor()
    try:
        cursor.execute(sql, args)
        return cursor.fetchone()[0]
    except Exception as ex:
        print(ex)
        traceback.print_exc()
        return default_value


def clean_channel_name(channel: str | None) -> str:
    if channel is None:
        return ""

    return channel.lower().strip().replace("#", "").replace("@", "")


def str2bool(v) -> bool:
    return v.lower() in ("yes", "true", "yup", "1", "t", "y", "on")


def chunk_list(lst, size) -> typing.Generator[list[typing.Any], None, None]:
    # looping till length l
    for i in range(0, len(lst), size):
        yield lst[i : i + size]


def get_random_string(length: int = 10) -> str:
    return "".join(random.choice(string.ascii_letters + string.digits) for _ in range(length))


def get_random_name(noun_count=1, adjective_count=1) -> str:
    try:
        adjectives = load_from_gist("adjectives", adjective_count)
        nouns = load_from_gist("nouns", noun_count)
        results = adjectives + nouns
        return " ".join(w.title() for w in results)
    except Exception as ex:
        print(ex)
        traceback.print_exc()
        try:
            nouns = requests.get(f"https://random-word-form.herokuapp.com/random/noun?count={noun_count!s}").json()
            adjectives = requests.get(
                f"https://random-word-form.herokuapp.com/random/adjective?count={adjective_count!s}"
            ).json()
            results = adjectives + nouns
            print("FROM random-word-form")
            return " ".join(w.title() for w in results)
        except Exception as ex:
            print(ex)
            traceback.print_exc()
            try:
                print("FROM random-word-api")
                results = requests.get(
                    f"https://random-word-api.herokuapp.com/word?number={noun_count + adjective_count!s}&swear=0"
                ).json()
                return " ".join(w.title() for w in results)
            except Exception as ex:
                print(ex)
                traceback.print_exc()
                return "New Voice Channel"


def to_timestamp(date: datetime.datetime, tz: datetime.timezone | None = None) -> float:
     # 1. Decide which timezone to use (default to UTC if none is provided)
    target_tz = tz or date.tzinfo or datetime.UTC

    # 2. Make sure `date` is timezone-aware
    if date.tzinfo is None:
        date = date.replace(tzinfo=target_tz)
    else:
        date = date.astimezone(target_tz)

    # 3. Subtract using the exact same timezone
    return (
        date - datetime.datetime(1970, 1, 1, tzinfo=target_tz)
    ).total_seconds()


def from_timestamp(timestamp: float, tz: datetime.timezone | None = datetime.UTC) -> datetime.datetime:
    return datetime.datetime.fromtimestamp(timestamp, tz=tz)


def get_timestamp(tz: datetime.timezone | None = datetime.UTC) -> float:
    return to_timestamp(datetime.datetime.now(tz=datetime.UTC), tz=tz)


def load_from_gist(type, count) -> list[str]:
    types = ["adjectives", "nouns", "verbs"]
    if type not in types:
        type = "nouns"
    if count <= 0:
        count = 1
    elif count > 10:
        count = 10
    data = requests.get(
        f"https://gist.githubusercontent.com/camalot/8d2af3796ac86083e873995eab98190d/raw/b39de3a6ba03205380caf5d58e0cae8a869ac36d/{type}.js"
    ).text
    data = re.sub(r"(var\s(adjectives|nouns|verbs)\s=\s)|;$", "", data)
    jdata = json.loads(data)
    return random.sample(jdata, count)


def get_args_dict(func, args, kwargs) -> dict[str, typing.Any]:
    args_names = func.__code__.co_varnames[: func.__code__.co_argcount]
    return {**dict(zip(args_names, args)), **kwargs}


def str_replace(input_string: str, *args, **kwargs) -> str:
    xargs = get_args_dict(str_replace, args, kwargs)
    result = input_string
    for a in xargs:
        result = result.replace(f"{{{{{a}}}}}", str(kwargs[a]))
    return result


def get_last_section_in_url(name) -> str:
    if "/" in name:
        # if the name has a slash in it, then it is a url. Remove everything before and including the slash
        name_split = name.rsplit("/", 1)
        if len(name_split) > 1:
            name = name_split[1]
    return name
