#!/usr/bin/env python3
"""Beaconing avı: kaynak-hedef çiftlerinde periyodik iletişimi bulur."""
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path
import re

MAX_BYTES = 1_000_000
MAX_LINES = 20000
MIN_EVENTS = 6


def clean(s, n=80):
    return "".join(c if c.isprintable() else "?" for c in str(s))[:n]


def parse_ts(s):
    s = s.strip()
    try:
        if re.fullmatch(r"\d{9,13}(\.\d+)?", s):
            v = float(s)
            return datetime.fromtimestamp(v / 1000 if v > 1e11 else v, timezone.utc).timestamp()
        d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).timestamp()
    except (ValueError, OverflowError, OSError):
        return None


def groups(text):
    g = {}
    for line in text.splitlines()[:MAX_LINES]:
        p = [x.strip() for x in line.split(",")]
        if len(p) < 3:
            continue
        t = parse_ts(p[0])
        if t is None:
            continue
        key = (p[1][:60], p[2][:60])
        if key in g or len(g) < 2000:
            g.setdefault(key, []).append(t)
    return g


def stats(times):
    ts = sorted(times)
    iv = [b - a for a, b in zip(ts, ts[1:])]
    if len(iv) < 2:
        return None
    mean = statistics.fmean(iv)
    if mean < 1:
        return None
    cv = statistics.pstdev(iv) / mean
    return mean, cv


def audit(text: str) -> list[tuple[str, int, str]]:
    out = []
    for (s, d), times in sorted(groups(text).items()):
        if len(times) < MIN_EVENTS:
            continue
        r = stats(times)
        if r is None:
            continue
        mean, cv = r
        lbl = f"{clean(s, 30)} -> {clean(d, 30)}: {len(times)} olay, ortalama aralık {mean:.1f}s, sapma katsayısı {cv:.3f}"
        if cv < 0.10:
            out.append(("YÜKSEK", 0, "Çok düzenli iletişim (beacon şüphesi) " + lbl))
        elif cv < 0.25:
            out.append(("ORTA", 0, "Jitter'lı periyodik iletişim " + lbl))
    return out


def render(text: str) -> str:
    lines = ["kaynak\thedef\tolay\tort_aralik_s\tsapma_katsayisi"]
    for (s, d), times in sorted(groups(text).items()):
        r = stats(times) if len(times) >= MIN_EVENTS else None
        if r:
            lines.append(f"{clean(s, 30)}\t{clean(d, 30)}\t{len(times)}\t{r[0]:.1f}\t{r[1]:.3f}")
    return "\n".join(lines)


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dosya", type=Path)
    ap.add_argument("--rapor", action="store_true", help="asil ciktiyi (tablo/JSON/Markdown) yazdir")
    a = ap.parse_args(argv)
    try:
        if a.dosya.stat().st_size > MAX_BYTES:
            print("Hata: dosya çok büyük", file=sys.stderr)
            return 2
        text = a.dosya.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"Hata: {exc.strerror}", file=sys.stderr)
        return 2
    if a.rapor:
        print(render(text))
    f = audit(text)
    order = {"YÜKSEK": 0, "ORTA": 1, "DÜŞÜK": 2}
    for lvl, no, msg in sorted(f, key=lambda x: (order[x[0]], x[1])):
        print(f"[{lvl}] {'satır ' + str(no) if no else 'genel'}: {msg}")
    print(f"{len(f)} bulgu.")
    return 1 if any(l == "YÜKSEK" for l, _, _ in f) else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
