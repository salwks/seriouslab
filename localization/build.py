"""Generate GitHub Pages homepage routes. Run with python3 localization/build.py."""

import json
from html import escape
from pathlib import Path
from string import Template

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parent
ORIGIN = "https://serious-lab.com"
PRODUCT = "https://imgmach.com"
GAMES = "https://games.serious-lab.com/"
# Game Field speaks Korean, English, Japanese and Simplified Chinese; other pages link to English
GAME_LANG = {"ko": "ko", "ja": "ja", "zh-Hans": "zh", "zh-Hant": "zh"}
LANGUAGES = json.loads((DIRECTORY / "homepage.json").read_text(encoding="utf-8"))
SOURCE = Template((DIRECTORY / "homepage.html").read_text(encoding="utf-8"))
HERO_FONTS = {
    "ar": "Noto+Sans+Arabic",
    "hi": "Noto+Sans+Devanagari",
    "ja": "Noto+Sans+JP",
    "ko": "Noto+Sans+KR",
    "zh-Hans": "Noto+Sans+SC",
    "zh-Hant": "Noto+Sans+TC",
}


def alternate_links():
    links = [
        f'  <link rel="alternate" hreflang="{item["code"]}" href="{ORIGIN}{item["path"]}">'
        for item in LANGUAGES
    ]
    links.append(f'  <link rel="alternate" hreflang="x-default" href="{ORIGIN}/">')
    return "\n".join(links)


def language_menu(current):
    links = []
    for item in LANGUAGES:
        code, path = item["code"], item["path"]
        active = ' aria-current="page"' if item == current else ""
        direction = item.get("direction", "ltr")
        links.append(
            f'            <li><a href="{path}" hreflang="{code}" lang="{code}" dir="{direction}"{active}>'
            f'{escape(item["label"])}</a></li>'
        )
    label = escape(current["copy"]["language"], quote=True)
    entries = "\n".join(links)
    short = current["code"].split("-")[0].upper()
    if current["code"] == "zh-Hant":
        short = "繁中"
    elif current["code"] == "zh-Hans":
        short = "简中"
    return (
        '        <details class="language-menu">\n'
        f'          <summary class="language" aria-label="{label}">{short}</summary>\n'
        f'          <ul class="language-options">\n{entries}\n          </ul>\n'
        '        </details>'
    )


for language in LANGUAGES:
    code, path = language["code"], language["path"]
    hero_font = HERO_FONTS.get(code)
    values = {key: escape(value, quote=True) for key, value in language["copy"].items()}
    values.update(
        code=code,
        locale_path=path,
        direction=language.get("direction", "ltr"),
        site_url=ORIGIN + path,
        product_url=PRODUCT + path,
        game_url=f"{GAMES}?lang={GAME_LANG.get(code, 'en')}",
        og_locale=language["og_locale"],
        alternates=alternate_links(),
        language_menu=language_menu(language),
        extra_font=f"&amp;family={hero_font}:wght@900" if hero_font else "",
    )
    output = ROOT / path.strip("/") / "index.html"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(SOURCE.substitute(values), encoding="utf-8")
