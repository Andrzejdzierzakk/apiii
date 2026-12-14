"""EdgarTools (SEC) z cache JSON. Każda funkcja zwraca None przy błędzie → wywołujący używa starego parsera (fallback)."""
import json
from pathlib import Path

from edgar import find, set_identity

set_identity("semi-screener@example.com")


def _cached(cache: Path, key: str, fn):
    f = cache / f"edgar_{key.replace('-', '')}.json"
    if f.exists():
        return json.loads(f.read_text())
    try:
        v = fn()
    except Exception:  # noqa: BLE001  (fallback u wywołującego)
        return None
    f.write_text(json.dumps(v, ensure_ascii=False))
    return v


def form4_purchases(acc, cache):
    """Zakupy na otwartym rynku (kod P) z Form 4: [{data, osoba, rola, wartosc_usd}]."""
    def run():
        x = find(acc).obj()
        df = x.to_dataframe()
        df = df[df["Code"] == "P"]
        return [{"data": str(r["Date"])[:10], "osoba": r["Insider"], "rola": r["Position"] or "inny", "wartosc_usd": float(r["Value"]) if r["Value"] == r["Value"] else None}
                for _, r in df.iterrows()]
    return _cached(cache, f"f4P_{acc}", run)


def form144(acc, cache):
    """Form 144: {osoba, wartosc_usd}."""
    def run():
        x = find(acc).obj()
        return {"osoba": x.person_selling, "wartosc_usd": float(x.market_value) if x.market_value is not None else None}
    return _cached(cache, f"f144_{acc}", run)


def risk_factors(acc, cache):
    """Tekst Item 1A (Risk Factors) z 10-K/10-Q/20-F; None gdy brak lub < 2 000 znaków."""
    def run():
        o = find(acc).obj()
        key = next((k for k in getattr(o, "items", []) if k.endswith("Item 1A") or k == "Item 3.D"), None)
        t = o[key] if key else None
        return t if t and len(t) >= 2000 else ""
    t = _cached(cache, f"1A_{acc}", run)
    return t or None
