import re
from collections import Counter

from symspellpy import SymSpell, Verbosity

WORD_RE = re.compile(r"[a-z]{3,}")

_corrector = None


class SpellCorrector:
    def __init__(self, texts, min_freq=3, trusted_freq=50, ratio=20):
        counts = Counter()
        for text in texts:
            counts.update(WORD_RE.findall(text.lower()))

        self.vocab = counts
        self.trusted_freq = trusted_freq
        self.ratio = ratio
        self.sym = SymSpell(max_dictionary_edit_distance=2, prefix_length=7)
        for word, freq in counts.items():
            if freq >= min_freq:
                self.sym.create_dictionary_entry(word, freq)

    def correct(self, query):
        fixed = []
        for token in query.split():
            low = token.lower()
            own = self.vocab.get(low, 0)

            if len(low) < 4 or own >= self.trusted_freq:
                fixed.append(token)
                continue

            hits = self.sym.lookup(low, Verbosity.ALL, max_edit_distance=2)
            candidates = [h for h in hits if h.term != low]
            if not candidates:
                fixed.append(token)
                continue

            best = min(candidates, key=lambda h: (h.distance, -h.count))
            if own == 0 or best.count >= own * self.ratio:
                fixed.append(best.term)
            else:
                fixed.append(token)
        return " ".join(fixed)


def get_corrector(texts):
    global _corrector
    if _corrector is None:
        _corrector = SpellCorrector(texts)
    return _corrector


def dedupe(results):
    seen = set()
    unique = []
    for r in results:
        key = " ".join(r["text"].lower().split())[:200]
        if key in seen:
            continue
        seen.add(key)
        unique.append(r)
    return unique
