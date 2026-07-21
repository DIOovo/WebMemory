import math
import re
from collections import Counter

EN_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have",
    "in", "is", "it", "its", "of", "on", "or", "that", "the", "this", "to", "was",
    "were", "with", "you", "your", "we", "our", "can", "will", "into", "about",
    "using", "used", "use", "not", "more", "new", "all", "their", "they", "these",
}


class KeywordExtractor:
    def extract(self, text: str, limit: int = 12) -> list[str]:
        tokens = self._tokenize(text)
        if not tokens:
            return []

        counts = Counter(tokens)
        total = sum(counts.values())
        scored = []
        for token, count in counts.items():
            if len(token) < 2:
                continue
            # A lightweight TF-style score with log dampening. This keeps repeated
            # topic words high without letting boilerplate dominate.
            score = (count / total) * math.log(count + 1.0)
            scored.append((score, count, token))

        scored.sort(key=lambda item: (-item[0], -item[1], item[2]))
        return [token for _score, _count, token in scored[:limit]]

    def _tokenize(self, text: str) -> list[str]:
        lowered = (text or "").lower()
        english = [
            token
            for token in re.findall(r"[a-z][a-z0-9-]{2,}", lowered)
            if token not in EN_STOPWORDS and not token.isdigit()
        ]
        chinese = re.findall(r"[\u4e00-\u9fff]{2,4}", text or "")
        return english + chinese
