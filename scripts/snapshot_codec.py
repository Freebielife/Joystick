import json
import re
from collections import Counter
STRINGS = re.compile(r'"(?:\\.|[^"\\])*"')
TOKENS = re.compile(r'"(?:\\.|[^"\\])*"|~([0-9]+)~')
def encode(snapshot):
    raw = json.dumps(snapshot, ensure_ascii=False, separators=(",", ":"))
    counts = Counter(STRINGS.findall(raw))
    dictionary = []
    mapping = {}
    for token, count in counts.most_common():
        marker = f"~{len(dictionary)}~"
        if count * (len(token) - len(marker)) > len(token) + 12:
            mapping[token] = marker
            dictionary.append(token)
    packed = STRINGS.sub(lambda m: mapping.get(m[0], m[0]), raw)
    wrapper = json.dumps({"codec":"dict-v1","dictionary":dictionary,"packed":packed}, ensure_ascii=False, separators=(",", ":"))
    return min((raw, wrapper), key=lambda s: len(s.encode("utf-8")))
def decode(payload):
    obj = json.loads(payload)
    if obj.get("codec") != "dict-v1":
        return obj
    return json.loads(TOKENS.sub(lambda m: obj["dictionary"][int(m[1])] if m[1] is not None else m[0], obj["packed"]))
