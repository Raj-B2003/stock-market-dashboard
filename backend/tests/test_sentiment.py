from app.services.sentiment import analyze


def test_bullish():
    assert analyze(["Stock surge after earnings beat"])["label"] == "Bullish"


def test_bearish():
    assert analyze(["Analysts downgrade stock", "Lawsuit filed"])["label"] == "Bearish"


def test_no_news_is_neutral_not_bullish():
    r = analyze([])
    assert r["label"] == "Neutral" and r["border_variant"] == "neutral"


def test_negation_flips():
    assert analyze(["Results not strong"])["label"] == "Bearish"
