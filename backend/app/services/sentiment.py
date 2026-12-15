"""'Vibe Check': dummy lexicon sentiment over recent headlines."""
import re

BULLISH = {"surge": 2, "rally": 2, "upgrade": 2, "outperform": 2, "outperforms": 2,
           "beat": 1, "beats": 1, "record": 1, "growth": 1, "gains": 1, "strong": 1, "profit": 1}
BEARISH = {"plunge": 2, "crash": 2, "downgrade": 2, "lawsuit": 2, "layoffs": 2, "recall": 2,
           "miss": 1, "missed": 1, "misses": 1, "slump": 1, "weak": 1, "loss": 1, "decline": 1}
NEGATORS = {"not", "no", "never", "fails", "despite"}
THRESHOLD = 0.15


def score_headline(text: str) -> int:
    tokens = re.findall(r"[a-z']+", text.lower())
    total = 0
    for i, tok in enumerate(tokens):
        w = BULLISH.get(tok, 0) - BEARISH.get(tok, 0)
        if w and i > 0 and tokens[i - 1] in NEGATORS:
            w = -w  # "not strong" flips polarity
        total += w
    return total


def analyze(headlines: list[str]) -> dict:
    scores = [score_headline(h) for h in headlines]
    hits = sum(abs(s) for s in scores)
    score = sum(scores) / hits if hits else 0.0  # normalised to [-1, 1]
    if score > THRESHOLD:
        label = "Bullish"
    elif score < -THRESHOLD:
        label = "Bearish"
    else:
        label = "Neutral"  # no news / no signal must not masquerade as Bullish
    ranked = sorted(zip(headlines, scores), key=lambda p: -abs(p[1]))[:3]
    return {"label": label, "score": round(score, 2), "border_variant": label.lower(),
            "headlines": [{"text": t, "score": s} for t, s in ranked]}


def sentiment_for(market, symbol: str) -> dict:
    headlines, _ = market.news(symbol)
    return analyze(headlines)
