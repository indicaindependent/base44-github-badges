#!/usr/bin/env python3
"""base44-github-badges: turn a public Base44 profile into a GitHub profile badge card.

    python3 b44badges.py https://app.base44.com/@yourname

Writes base44-badges.svg (the card) and README-snippet.md (paste it into your profile README).
Standard library only. Reads only the public profile data that the profile page itself shows. MIT.
"""
import argparse, json, re, sys, urllib.request, urllib.parse
from datetime import datetime, timezone
from xml.sax.saxutils import escape

API = "https://app.base44.com/api/reputation/profile/{slug}?track_view=false"
UA = "Mozilla/5.0 (compatible; base44-github-badges/1.0; +https://github.com/indicaindependent/base44-github-badges)"

THEMES = {
    "dark":  dict(bg="#121212", panel="#1A1A1A", line="#3A3A3A", text="#F2F2F2", sub="#A3A3A3", accent="#FF6A00", tierbg="#1F3A28", tierline="#568F63", tiertext="#CDE8D3", ltd="#C084FC"),
    "light": dict(bg="#FFFFFF", panel="#F6F6F4", line="#D6D3CE", text="#1A1A1A", sub="#5C5C5C", accent="#E05A00", tierbg="#E6F2E9", tierline="#3F7A4E", tiertext="#1F4A2B", ltd="#7E22CE"),
}

# Line icons on a 24x24 grid, drawn with the accent colour. Unknown badges get the hexagon.
ICONS = {
    "maker_dna": '<path d="M7 3c0 6 10 6 10 12M17 3c0 6-10 6-10 12M7 21c0-2 2-3 5-4M17 21c0-2-2-3-5-4M8 7h8M8 11h8"/>',
    "ai_native": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4M10 10h4v4h-4z"/>',
    "automation_architect": '<circle cx="12" cy="12" r="3"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4M4.9 4.9l2.8 2.8M16.3 16.3l2.8 2.8M4.9 19.1l2.8-2.8M16.3 7.7l2.8-2.8"/>',
    "unstoppable": '<path d="M5 15l7-7 7 7M5 20l7-7 7 7M5 10l7-7 7 7"/>',
    "spooky_builder": '<path d="M5 21V11a7 7 0 0 1 14 0v10l-2.5-2-2.3 2-2.2-2-2.2 2-2.3-2z"/><circle cx="9.5" cy="11" r="1"/><circle cx="14.5" cy="11" r="1"/>',
    "_default": '<path d="M12 2l8.7 5v10L12 22l-8.7-5V7z"/><path d="M8 12l3 3 5-6"/>',
}
FONT = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"

def slug_from(arg):
    m = re.search(r"@([A-Za-z0-9_.-]+)", arg) or re.fullmatch(r"([A-Za-z0-9_.-]+)", arg.strip())
    if not m: sys.exit("Give a Base44 profile URL like https://app.base44.com/@yourname")
    return m.group(1)

def fetch(slug):
    req = urllib.request.Request(API.format(slug=urllib.parse.quote(slug)), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r: return json.load(r)
    except Exception as e:
        sys.exit(f"Could not read the public profile for @{slug}: {e}")

def wrap(text, width):
    out, line = [], ""
    for w in text.split():
        if len(line) + len(w) + 1 > width and line: out.append(line); line = w
        else: line = (line + " " + w).strip()
    if line: out.append(line)
    return out[:2]

def card(p, theme="dark", cols=3, show_dates=True, title=None, milestones=False):
    t = THEMES[theme]; badges = p.get("badges") or []
    name = title or p.get("display_name") or p.get("profile_slug")
    tier = (p.get("reputation_summary") or {}).get("current_tier_name")
    W, pad, gap, th = 840, 28, 16, 132
    cw = (W - 2 * pad - gap * (cols - 1)) / cols
    rows = max(1, -(-len(badges) // cols)); head = 92
    journey = [j for j in (p.get("journey") or []) if j.get("title")] if milestones else []
    mh = 58 if journey else 0
    H = head + rows * th + (rows - 1) * gap + mh + 56
    e = escape
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">',
         f'<title id="t">Base44 badges earned by {e(name)}</title>',
         f'<desc id="d">{e(", ".join(b["title"] for b in badges)) or "No badges yet"}.{(" Tier: " + e(tier) + ".") if tier else ""}</desc>',
         f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="{t["bg"]}" stroke="{t["line"]}"/>',
         f'<rect x="{pad}" y="30" width="4" height="34" rx="2" fill="{t["accent"]}"/>',
         f'<text x="{pad+16}" y="46" font-family="{FONT}" font-size="12" font-weight="700" letter-spacing="2" fill="{t["sub"]}">BASE44 BADGES</text>',
         f'<text x="{pad+16}" y="66" font-family="{FONT}" font-size="20" font-weight="700" fill="{t["text"]}">{e(name)}</text>']
    if tier:
        tw = 22 + 8.6 * len(tier)
        s.append(f'<g transform="translate({W-pad-tw} 36)"><rect x="0.5" y="0.5" width="{tw}" height="26" rx="13" fill="{t["tierbg"]}" stroke="{t["tierline"]}"/>'
                 f'<text x="{tw/2}" y="18" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" letter-spacing="1.5" fill="{t["tiertext"]}">{e(tier.upper())}</text></g>')
    for i, b in enumerate(badges):
        r, c = divmod(i, cols); x = pad + c * (cw + gap); y = head + r * (th + gap)
        icon = ICONS.get(b.get("key"), ICONS["_default"])
        s.append(f'<g transform="translate({x:.1f} {y})"><rect x="0.5" y="0.5" width="{cw-1:.1f}" height="{th-1}" rx="10" fill="{t["panel"]}" stroke="{t["line"]}"/>')
        s.append(f'<g transform="translate(18 18) scale(1.25)" fill="none" stroke="{t["accent"]}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{icon}</g>')
        fs = 16 if len(b["title"]) * 9.6 <= cw - 76 else max(12, int(16 * (cw - 76) / (len(b["title"]) * 9.6)))
        s.append(f'<text x="60" y="38" font-family="{FONT}" font-size="{fs}" font-weight="700" fill="{t["text"]}">{e(b["title"])}</text>')
        for k, ln in enumerate(wrap(b.get("identity") or "", int(cw / 7.4) - 2)):
            s.append(f'<text x="18" y="{74 + k*18}" font-family="{FONT}" font-size="13" fill="{t["sub"]}">{e(ln)}</text>')
        foot = []
        if show_dates and b.get("claimed_at"): foot.append("Earned " + datetime.fromisoformat(b["claimed_at"]).strftime("%b %Y"))
        if b.get("limited_edition_until"): foot.append("LIMITED EDITION")
        if foot:
            s.append(f'<text x="18" y="{th-16}" font-family="{FONT}" font-size="11" font-weight="600" letter-spacing="0.8" fill="{t["ltd"] if b.get("limited_edition_until") else t["sub"]}">{e("  ·  ".join(foot))}</text>')
        s.append('</g>')
    if journey:
        y0 = head + rows * th + (rows - 1) * gap + 20
        s.append(f'<text x="{pad}" y="{y0+4}" font-family="{FONT}" font-size="11" font-weight="700" letter-spacing="2" fill="{t["sub"]}">MILESTONES</text>')
        x = pad + 104
        for j in journey:
            label = j["title"]; w = 24 + 7.2 * len(label)
            if x + w > W - pad: break
            s.append(f'<g transform="translate({x:.1f} {y0-14})"><rect x="0.5" y="0.5" width="{w:.1f}" height="24" rx="12" fill="{t["panel"]}" stroke="{t["line"]}"/>'
                     f'<circle cx="12" cy="12.5" r="3" fill="{t["accent"]}"/><text x="21" y="17" font-family="{FONT}" font-size="12" fill="{t["text"]}">{e(label)}</text></g>')
            x += w + 8
    s.append(f'<text x="{W/2}" y="{H-22}" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{t["sub"]}">app.base44.com/@{e(p["profile_slug"])}</text></svg>')
    return "\n".join(s)

def main():
    ap = argparse.ArgumentParser(description="Make a GitHub profile badge card from a public Base44 profile.")
    ap.add_argument("profile", help="Base44 profile URL, e.g. https://app.base44.com/@yourname")
    ap.add_argument("--theme", choices=["dark", "light", "both"], help="card colours (asked if omitted)")
    ap.add_argument("--columns", type=int, choices=[2, 3, 4], help="badges per row (asked if omitted)")
    ap.add_argument("--milestones", action="store_true", help="add a row of profile milestones (Year One, streaks...)")
    ap.add_argument("--name", help="name shown on the card (default: your Base44 display name)")
    ap.add_argument("--no-dates", action="store_true", help="hide the 'Earned <month>' line")
    ap.add_argument("--out", default=".", help="output folder")
    a = ap.parse_args()
    ask = lambda q, opts, d: (input(f"{q} {opts} [{d}]: ").strip() or d) if sys.stdin.isatty() else d
    theme = a.theme or ask("Theme?", "dark/light/both", "both")
    cols = a.columns or int(ask("Badges per row?", "2/3/4", "3"))
    slug = slug_from(a.profile); p = fetch(slug)
    import os; os.makedirs(a.out, exist_ok=True)
    files = {}
    for th in (["dark", "light"] if theme == "both" else [theme]):
        fn = f"base44-badges-{th}.svg" if theme == "both" else "base44-badges.svg"
        open(os.path.join(a.out, fn), "w").write(card(p, th, cols, not a.no_dates, title=a.name, milestones=a.milestones)); files[th] = fn
    url = f"https://app.base44.com/@{slug}"; alt = f"Base44 badges earned by {a.name or p.get('display_name') or slug}"
    if theme == "both":
        img = (f'<a href="{url}"><picture><source media="(prefers-color-scheme: dark)" srcset="{files["dark"]}">'
               f'<source media="(prefers-color-scheme: light)" srcset="{files["light"]}"><img src="{files["dark"]}" alt="{alt}" width="720"></picture></a>')
    else:
        img = f'<a href="{url}"><img src="{files[theme]}" alt="{alt}" width="720"></a>'
    open(os.path.join(a.out, "README-snippet.md"), "w").write(f'<div align="center">\n\n{img}\n\n</div>\n')
    print(f"@{slug}: {len(p.get('badges') or [])} badges -> {', '.join(files.values())}, README-snippet.md")
    print("Copy the SVG file(s) into your profile repository next to README.md, then paste README-snippet.md where you want the card.")

if __name__ == "__main__":
    main()
