"""List company names that appear on ARCHIVED studio portfolio pages but not on today's pages.
These are candidates for companies a studio later removed (often failures), the survivorship-bias check.

Usage: python3 -I wayback_names.py <wayback_html_dir> <studio_portfolios.csv> <output_csv>

Names are taken from image alt texts, image file names and short link/heading texts.
The output is a CANDIDATE list: every row must be checked by hand before it enters the sample.
"""
import html
import re
import sys
from pathlib import Path

import pandas as pd

FILE_TO_STUDIO = {"atomic": "Atomic", "psl": "Pioneer Square Labs", "idealab": "Idealab", "expa": "Expa",
                  "redesign": "Redesign Health", "flagship": "Flagship Pioneering", "alleycorp": "AlleyCorp",
                  "thirdrock": "Third Rock Ventures", "coplex": "Coplex", "kairos": "Kairos",
                  "human": "Human Ventures", "superset": "Super{set}"}
NOISE = re.compile(r"logo|icon|arrow|menu|close|glyph|banner|background|linkedin|twitter|facebook|instagram|"
                   r"^\W*$|^(health|ai|enterprise|marketplace|consumer|stealth.*|our companies|companies|portfolio|"
                   r"team|about|contact|home|news|jobs|careers|learn more|view|read more|website)$", re.I)


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def candidates(text: str) -> set[str]:
    out = set()
    for alt in re.findall(r'alt="([^"]{2,40})"', text):
        out.add(alt)
    for src in re.findall(r'src="[^"]*/([A-Za-z0-9_\-]{2,40})\.(?:png|jpe?g|svg|webp)"', text):
        out.add(src)
    for a in re.findall(r"<(?:a|h[1-6])[^>]*>\s*([^<]{2,30})\s*</(?:a|h[1-6])>", text):
        out.add(a)
    cleaned = set()
    for c in out:
        c = html.unescape(c).strip()
        c = re.sub(r"\.(png|jpe?g|svg|webp)$", "", c, flags=re.I)
        c = re.sub(r"[-_](exit|logo|white|black|color|colour)$", "", c, flags=re.I).strip()
        if c and not NOISE.search(c) and len(c) <= 30:
            cleaned.add(c)
    return cleaned


def main() -> None:
    wdir, port_csv, out_csv = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    port = pd.read_csv(port_csv, dtype=str)
    rows = []
    for f in sorted(wdir.glob("*.html")):
        key, year = f.stem.rsplit("_", 1)
        studio = FILE_TO_STUDIO.get(key, key)
        current = {norm(c) for c in port.loc[port.studio == studio, "company"]}
        text = f.read_text(encoding="utf-8", errors="replace")
        for c in sorted(candidates(text)):
            if norm(c) and norm(c) not in current and norm(c) != norm(studio):
                rows.append({"studio": studio, "snapshot_year": year, "candidate_name": c})
    df = pd.DataFrame(rows).drop_duplicates(["studio", "candidate_name"])
    df.to_csv(out_csv, index=False)
    print(df.groupby("studio").size().to_string())
    print("total candidate names not on today's pages:", len(df))


if __name__ == "__main__":
    main()
