"""Writes the banner, about and open-source card SVGs (dark and light)."""
import base64
import json
import os
import subprocess
import urllib.request
from html import escape

FONT = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"
EMOJI = "Apple Color Emoji,Segoe UI Emoji,Noto Color Emoji,sans-serif"
LIGHT = {
    "#0d1117": "#ffffff", "#30363d": "#d1d9e0", "#f0f6fc": "#1f2328",
    "#9198a1": "#59636e", "#7d8590": "#59636e", "#58a6ff": "#0969da",
    "#c2410c\" stop-opacity=\"0.5": "#fed7aa\" stop-opacity=\"0.9",
    "#6d28d9\" stop-opacity=\"0.35": "#ddd6fe\" stop-opacity=\"0.9",
    "#fb923c": "#ea580c",
}
LANG_COLOR = {"JavaScript": "#f1e05a", "Dart": "#00B4AB", "Java": "#b07219", "TypeScript": "#3178c6", "Python": "#3572A5"}

NAME = "Clément Guyon-Buscher"
TAGLINE = "Lead AI Engineer at LINAGORA · founder of iciArtisan"
ABOUT = [
    ("🎓", "Education", ["Master's degree in computer science and software engineering"]),
    ("🤖", "AI", ["Anthropic", "OpenAI", "LangGraph", "MCP", "RAG", "MLX"]),
    ("🛠️", "Stack", ["TypeScript", "React", "Flutter", "Dart", "Python", "Rust"]),
    ("💬", "Also", ["Matrix", "LiveKit", "WebRTC", "JMAP"]),
    ("🌍", "Languages", ["🇫🇷 French", "🇬🇧 English"]),
]
# (file, repo, description, big, caption)
CARDS = [
    ("oss-twake", "linagora/twake-on-matrix", "Twake Chat, LINAGORA's open-source messenger on Matrix.",
     "merged", "merged pull requests"),
    ("oss-james", "apache/james-project", "Apache James, the mail server (SMTP, IMAP, JMAP).",
     "#3249", "JMAP Web Push: VAPID and browser support"),
    ("oss-matrix", "matrix-org/matrix-js-sdk", "Matrix Client-Server SDK for JavaScript.",
     "#5613", "Add CryptoApi.setDeviceBlocked"),
    ("oss-space", "linagora/twake-space-chat", "Twake Chat for the web, in React and TypeScript.",
     "merged", "merged pull requests"),
]


def gh(path, query=None):
    if query:
        cmd = ["gh", "api", "-X", "GET", path, "-f", f"q={query}"]
    else:
        cmd = ["gh", "api", path]
    return json.loads(subprocess.check_output(cmd))


def stars(n):
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def svg(w, h, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f"<style>text{{font-family:{FONT}}} {style}</style>{body}</svg>\n")


def banner():
    defs = ('<defs><radialGradient id="r1" cx="66%" cy="52%" r="30%"><stop offset="0" stop-color="#c2410c" stop-opacity="0.5"/>'
            '<stop offset="1" stop-color="#c2410c" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="r2" cx="80%" cy="40%" r="22%"><stop offset="0" stop-color="#6d28d9" stop-opacity="0.35"/>'
            '<stop offset="1" stop-color="#6d28d9" stop-opacity="0"/></radialGradient></defs>')
    body = (defs + '<rect width="1280" height="180" fill="url(#r1)"/><rect width="1280" height="180" fill="url(#r2)"/>'
            f'<text x="-3" y="92" font-size="64" font-weight="700" fill="#f0f6fc" letter-spacing="-1.5">{escape(NAME)}</text>'
            f'<text x="0" y="138" font-size="24" fill="#9198a1">{escape(TAGLINE)}</text>')
    return svg(1280, 180, body)


def about():
    rows = []
    for i, (icon, label, items) in enumerate(ABOUT):
        y = 33 + 40 * i
        parts = [f'<text x="12" y="{y}" font-size="16" font-family="{EMOJI}">{icon}</text>',
                 f'<text x="40" y="{y}" font-size="14" font-weight="600" fill="#f0f6fc">{label}</text>']
        spans = []
        for j, item in enumerate(items):
            if j:
                spans.append('<tspan fill="#30363d" dx="8">·</tspan>')
            font = f' font-family="{EMOJI},{FONT}"' if item[0] > "\u2fff" else ""
            spans.append(f'<tspan dx="{8 if j else 0}"{font}>{escape(item)}</tspan>')
        # ponytail: tspans let the renderer place each word, no text measuring needed.
        parts.append(f'<text x="140" y="{y}" font-size="14" fill="#9198a1">{"".join(spans)}</text>')
        rows.append(f'<g style="animation:in .45s ease-out {0.1 * i:.2f}s both">{"".join(parts)}</g>')
    style = "@keyframes in{from{opacity:0;transform:translateX(-6px)}to{opacity:1;transform:none}}"
    return svg(880, 40 * len(ABOUT) + 16, "".join(rows), style)


def card(i, repo, description, big, caption):
    info = gh(f"repos/{repo}")
    if big == "merged":
        big = str(gh("search/issues", f"repo:{repo} is:pr author:9clg6 is:merged")["total_count"])
    with urllib.request.urlopen(info["owner"]["avatar_url"] + "&s=72", timeout=30) as r:
        avatar = base64.b64encode(r.read()).decode()
    owner, name = repo.split("/")
    lang = info["language"] or "Python"
    star = f'<text x="414" y="155" font-size="12" fill="#9198a1" text-anchor="end">★ {stars(info["stargazers_count"])}</text>' \
        if info["stargazers_count"] else ""
    delay = 0.15 * i
    style = (f".card{{animation:in .6s ease-out {delay:.2f}s both}} "
             "@keyframes in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}\n"
             f".big{{animation:glow 3s ease-in-out {delay + 0.6:.2f}s infinite}} "
             "@keyframes glow{0%,100%{fill:#f0f6fc}50%{fill:#fb923c}}")
    body = (
        '<defs><clipPath id="c"><rect x="22" y="22" width="36" height="36" rx="8"/></clipPath></defs><g class="card">'
        '<rect x=".5" y=".5" width="435" height="167" rx="10" fill="#0d1117" stroke="#30363d"/>'
        f'<image href="data:image/png;base64,{avatar}" x="22" y="22" width="36" height="36" clip-path="url(#c)"/>'
        f'<text x="70" y="36" font-size="13" fill="#7d8590">{owner} /</text>'
        f'<text x="70" y="56" font-size="17" font-weight="600" fill="#58a6ff">{name}</text>'
        f'<text x="22" y="86" font-size="13" fill="#9198a1">{escape(description)}</text>'
        f'<text x="22" y="128" font-size="13" fill="#9198a1"><tspan class="big" font-size="26" font-weight="700" fill="#f0f6fc">{big}</tspan>'
        f'<tspan dx="10" dy="-1">{escape(caption)}</tspan></text>'
        f'<circle cx="28" cy="150" r="6" fill="{LANG_COLOR.get(lang, "#8b949e")}"/>'
        f'<text x="40" y="155" font-size="12" fill="#9198a1">{lang}</text>{star}</g>'
    )
    return svg(436, 168, body, style)


def write(name, dark):
    light = dark
    for old, new in LIGHT.items():
        light = light.replace(old, new)
    for theme, content in (("dark", dark), ("light", light)):
        with open(f"{name}-{theme}.svg", "w") as f:
            f.write(content)


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
    write("banner", banner())
    write("about", about())
    for i, (name, *args) in enumerate(CARDS):
        write(name, card(i, *args))
