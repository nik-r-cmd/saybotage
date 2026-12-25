import unicodedata


def normalize(s):
    s = unicodedata.normalize("NFD", s).replace("\u093c", "")  # ignore nukta
    s = "".join(ch.lower() if unicodedata.category(ch)[0] in "LMN" else " " for ch in s)
    return " ".join(s.split())


def _distance(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def cer(heard, accepted):
    """Lowest character error rate over the accepted spoken forms (spaces ignored)."""
    h = normalize(heard).replace(" ", "")
    refs = [normalize(a).replace(" ", "") for a in accepted.split("|")]
    return min(_distance(h, r) / max(len(r), 1) for r in refs)
