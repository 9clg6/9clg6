"""Renders the profile SVGs (identity card and project rows), dark and light, from live GitHub data."""
import json
import os
import re
import urllib.request
from html import escape

USER = "9clg6"
MONO = "ui-monospace,SFMono-Regular,SF Mono,Menlo,Consolas,monospace"
SANS = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"
WIDTH = 880

# Dark palette; LIGHT maps each colour to its light twin.
BG, LINE, TEXT, MUTED, FAINT, ACCENT, LINK = "#0b0d12", "#262b36", "#e6e9ef", "#9aa3b2", "#4a5160", "#ff8a4c", "#8ab4ff"
LIGHT = {BG: "#ffffff", LINE: "#e3e6ec", TEXT: "#1b1f27", MUTED: "#5b6472", FAINT: "#b8bfcb", ACCENT: "#e2571c", LINK: "#2f5fd0"}
LANG = {"TypeScript": "#3178c6", "Python": "#3572A5", "Dart": "#00B4AB", "Swift": "#F05138",
        "PowerShell": "#012456", "Rust": "#dea584", "Java": "#b07219"}

IDENTITY = [
    ("name", "Clément Guyon-Buscher"),
    ("role", "Lead AI Engineer · LINAGORA, Paris"),
    ("founder", "iciArtisan · Unveel · Pinkall"),
    ("builds", "agentic tools, AI workflows, RAG, MCP servers"),
    ("stack", "TypeScript · Python · LangGraph · React · Flutter · Rust"),
    ("speaks", "French · English"),
]
# (file, repo, blurb, metric): metric is "stars" or "merged"
AI = [
    ("ai-harness", "linagora/twake-harness", "One personal AI agent per user across Mail, Calendar, Drive and Chat", "merged"),
    ("ai-oats", f"{USER}/oats", "Meeting notes for macOS: on-device transcription, speakers, summaries", "stars"),
    ("ai-nemotron", f"{USER}/nemotron-diar-mlx", "NVIDIA Nemotron diarization on Apple Silicon, ~140× real time", "stars"),
    ("ai-defluance", f"{USER}/defluance", "Specs and decisions as a graph for teams and agents: RAG + MCP", "stars"),
    ("ai-token", f"{USER}/sync-claude-code-token-in-open-code", "Reuse your Claude Code login in OpenCode", "stars"),
]
# iciArtisan is closed source and its database is private, so these are read by hand (date below).
ICIARTISAN = {
    "as_of": "Dec 2026",
    "numbers": [(442_654, "artisans listed"), (665, "user accounts"), (120, "missions posted"), (6_376, "TikTok followers")],
}
OSS = [
    ("oss-space", "linagora/twake-space-chat", "Twake Chat for the web, React and Matrix", "merged"),
    ("oss-tom", "linagora/twake-on-matrix", "Twake Chat mobile, Flutter and Matrix", "merged"),
]


def graphql(query):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"bearer {os.environ['GH_TOKEN']}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    if "errors" in body:
        raise SystemExit(body["errors"])
    return body["data"]


def fetch():
    parts = ["viewer { contributionsCollection { contributionCalendar { totalContributions } "
             "totalCommitContributions totalPullRequestContributions totalPullRequestReviewContributions } }"]
    for i, (_, repo, _, _) in enumerate(AI + OSS):
        owner, name = repo.split("/")
        parts.append(f'r{i}: repository(owner: "{owner}", name: "{name}") {{ stargazerCount primaryLanguage {{ name }} }}')
        parts.append(f'm{i}: search(type: ISSUE, query: "repo:{repo} is:pr is:merged author:{USER}") {{ issueCount }}')
    return graphql("{" + " ".join(parts) + "}")


def svg(height, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}">'
            f"<style>text{{font-family:{MONO}}} {style}</style>{body}</svg>\n")


def identity(data):
    c = data["viewer"]["contributionsCollection"]
    numbers = [
        (c["contributionCalendar"]["totalContributions"], "contributions"),
        (c["totalCommitContributions"], "commits"),
        (c["totalPullRequestContributions"], "pull requests"),
        (c["totalPullRequestReviewContributions"], "reviews"),
    ]
    rows = [f'<text x="32" y="44" font-size="13" fill="{FAINT}"><tspan fill="{ACCENT}">❯</tspan> whoami</text>']
    for i, (key, value) in enumerate(IDENTITY):
        y = 82 + 28 * i
        # ponytail: fixed-width font, so a dotted leader is just characters.
        rows.append(
            f'<g class="row" style="animation-delay:{0.06 * i:.2f}s"><text x="32" y="{y}" font-size="14" xml:space="preserve">'
            f'<tspan fill="{MUTED}">{key}</tspan><tspan fill="{FAINT}"> {"·" * (12 - len(key))} </tspan>'
            f'<tspan fill="{TEXT}">{escape(value)}</tspan></text></g>'
        )
    top = 82 + 28 * len(IDENTITY) + 4
    rows.append(f'<line x1="32" y1="{top}" x2="{WIDTH - 32}" y2="{top}" stroke="{LINE}"/>')
    col = (WIDTH - 64) / len(numbers)
    for i, (value, label) in enumerate(numbers):
        x = 32 + col * i
        rows.append(f'<text x="{x}" y="{top + 44}" font-size="24" font-weight="700" fill="{TEXT}">{value:,}</text>'
                    f'<text x="{x}" y="{top + 66}" font-size="12" fill="{MUTED}">{label}</text>')
    rows.append(f'<text x="{WIDTH - 32}" y="{top + 66}" font-size="11" fill="{FAINT}" text-anchor="end">last 12 months</text>')
    height = top + 92
    frame = f'<rect x=".5" y=".5" width="{WIDTH - 1}" height="{height - 1}" rx="12" fill="{BG}" stroke="{LINE}"/>'
    style = (".row{animation:in .4s ease-out both} "
             "@keyframes in{from{opacity:0;transform:translateX(-4px)}to{opacity:1;transform:none}}")
    return svg(height, frame + "".join(rows), style)


def startup():
    numbers = ICIARTISAN["numbers"]
    parts = [
        f'<text x="24" y="34" font-size="15"><tspan fill="{LINK}" font-weight="600">iciArtisan</tspan>'
        f'<tspan fill="{MUTED}" dx="10">ici-artisan.fr</tspan></text>',
        f'<text x="24" y="56" font-size="12.5" fill="{MUTED}" style="font-family:{SANS}">'
        "Find a handyman like you book a doctor. Subcontracting and missions for artisans, free.</text>",
        f'<line x1="24" y1="74" x2="{WIDTH - 24}" y2="74" stroke="{LINE}"/>',
    ]
    col = (WIDTH - 48) / len(numbers)
    for i, (value, label) in enumerate(numbers):
        x = 24 + col * i
        parts.append(f'<text x="{x}" y="110" font-size="22" font-weight="700" fill="{ACCENT}">{value:,}</text>'
                     f'<text x="{x}" y="130" font-size="12" fill="{MUTED}">{label}</text>')
    parts.append(f'<text x="{WIDTH - 24}" y="34" font-size="11" fill="{FAINT}" text-anchor="end">{ICIARTISAN["as_of"]}</text>')
    frame = f'<rect x=".5" y=".5" width="{WIDTH - 1}" height="151" rx="10" fill="{BG}" stroke="{LINE}"/>'
    return svg(152, frame + "".join(parts))


def row(i, repo, blurb, metric, data):
    info = data[f"r{i}"]
    lang = (info["primaryLanguage"] or {}).get("name", "")
    if metric == "merged":
        value, unit = f'{data[f"m{i}"]["issueCount"]:,}', "merged PRs"
    elif info["stargazerCount"] >= 10:
        value, unit = f'★ {info["stargazerCount"]:,}', "stars"
    else:
        # ponytail: a handful of stars reads weaker than none; the row then shows its language only.
        value, unit = "", ""
    meta = " · ".join(filter(None, [unit, f'<tspan fill="{LANG.get(lang, MUTED)}">●</tspan> {lang}' if lang else ""]))
    owner, name = repo.split("/")
    body = (
        f'<rect x=".5" y=".5" width="{WIDTH - 1}" height="63" rx="10" fill="{BG}" stroke="{LINE}"/>'
        f'<text x="24" y="27" font-size="14"><tspan fill="{MUTED}">{owner}/</tspan><tspan fill="{LINK}" font-weight="600">{name}</tspan></text>'
        f'<text x="24" y="47" font-size="12.5" fill="{MUTED}" style="font-family:{SANS}">{escape(blurb)}</text>'
        + (f'<text x="{WIDTH - 24}" y="30" font-size="18" font-weight="700" fill="{ACCENT}" text-anchor="end">{value}</text>' if value else "")
        + f'<text x="{WIDTH - 24}" y="{48 if value else 37}" font-size="11" fill="{MUTED}" text-anchor="end">{meta}</text>'
    )
    return svg(64, body)


def alts(data):
    """Plain-text twin of every image, so people on screen readers and AI agents read the same facts."""
    c = data["viewer"]["contributionsCollection"]
    card = ". ".join(f"{key.capitalize()}: {value}" for key, value in IDENTITY) + (
        f'. Last 12 months on GitHub: {c["contributionCalendar"]["totalContributions"]:,} contributions, '
        f'{c["totalCommitContributions"]:,} commits, {c["totalPullRequestContributions"]:,} pull requests, '
        f'{c["totalPullRequestReviewContributions"]:,} code reviews.')
    out = {"card": card, "startup-iciartisan": "iciArtisan (ici-artisan.fr): find a handyman like you book a doctor. "
           + ", ".join(f"{v:,} {label}" for v, label in ICIARTISAN["numbers"]) + f' ({ICIARTISAN["as_of"]}).'}
    for i, (name, repo, blurb, metric) in enumerate(AI + OSS):
        info = data[f"r{i}"]
        facts = [f"{repo}: {blurb}."]
        if metric == "merged":
            facts.append(f'{data[f"m{i}"]["issueCount"]:,} merged pull requests by {USER}.')
        elif info["stargazerCount"] >= 10:
            facts.append(f'{info["stargazerCount"]:,} stars.')
        if info["primaryLanguage"]:
            facts.append(f'Language: {info["primaryLanguage"]["name"]}.')
        out[name] = " ".join(facts)
    # The streak card comes from scripts/streak.sh, which runs first; read its numbers back as text.
    s = [t.strip() for t in re.findall(r"<text[^>]*>\s*([^<]*?)\s*</text>", open("streak-light.svg").read())]
    out["streak"] = (f"GitHub streak: {s[0]} total contributions ({s[2]}). Current streak: {s[5]} days ({s[4]}). "
                     f"Longest streak: {s[6]} days ({s[8]}).")
    return out


def update_readme(texts):
    with open("README.md") as file:
        readme = file.read()
    for name, text in texts.items():
        readme, count = re.subn(rf'(<img src="{name}-light\.svg" alt=")[^"]*"', lambda m: m.group(1) + escape(text) + '"', readme)
        if count != 1:
            raise SystemExit(f"README has {count} images named {name}")
    with open("README.md", "w") as file:
        file.write(readme)


def write(name, dark):
    light = dark
    for old, new in LIGHT.items():
        light = light.replace(old, new)
    for theme, content in (("dark", dark), ("light", light)):
        with open(f"{name}-{theme}.svg", "w") as file:
            file.write(content)


if __name__ == "__main__":
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    data = fetch()
    write("card", identity(data))
    write("startup-iciartisan", startup())
    for i, (name, *args) in enumerate(AI + OSS):
        write(name, row(i, *args, data))
    update_readme(alts(data))
