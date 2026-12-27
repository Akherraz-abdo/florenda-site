#!/usr/bin/env python3
"""Builds the public Florenda pages (privacy and support, six languages). Run: python3 build.py
Keep the facts in step with Analytics.swift, PurchaseStore.swift and PrivacyView.swift."""
import html, os, re
ISSUES = "https://github.com/Akherraz-abdo/florenda-site/issues/new"
EMAIL = ""  # Shown as the contact when filled in. Left empty until the owner says which address to publish.
NAMES = dict(en="English", es="Español", pt="Português", fr="Français", de="Deutsch", it="Italiano")
from texts import T
def rich(s):
    s = html.escape(s, quote=False)
    return re.sub(r"\[([^\]]+)\]\((https://[^)]+)\)", r'<a href="\2">\1</a>', s)
def blocks(items):
    out = []
    for i in items:
        out.append("<ul>" + "".join(f"<li>{rich(x)}</li>" for x in i) + "</ul>" if isinstance(i, list) else f"<p>{rich(i)}</p>")
    return "\n".join(out)
def contact(t):
    if EMAIL: return f'<p><a class="button" href="mailto:{EMAIL}">{t["write"]}</a></p>\n<p class="subtle">{EMAIL}</p>'
    return f'<p><a class="button" href="{ISSUES}">{t["write"]}</a></p>\n<p class="subtle">{rich(t["public"])}</p>'
def page(lang, kind, body, title, desc):
    t = T[lang]; path = lambda l, k: f"../../{l}/{k}/"
    langs = "".join(f'<a href="{path(l, kind)}" lang="{l}"' + (' aria-current="page"' if l == lang else "") + f">{n}</a>" for l, n in NAMES.items())
    doc = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Florenda</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="icon" href="../../icon.png">
<link rel="stylesheet" href="../../style.css">
</head>
<body><main>
<header><img src="../../icon.png" alt="">Florenda</header>
<h1>{title}</h1>
{body}
<footer><nav><a href="{path(lang, 'support')}">{t['support']}</a><a href="{path(lang, 'privacy')}">{t['privacy']}</a></nav><nav>{langs}</nav><p>© 2026 Blembo</p></footer>
</main></body>
</html>
"""
    os.makedirs(f"{lang}/{kind}", exist_ok=True); open(f"{lang}/{kind}/index.html", "w").write(doc)
shape = None
for lang, t in T.items():
    s = [len(t["policy"]), [[len(x) if isinstance(x, list) else 0 for x in b] for _, b in t["policy"]], [len(q) for _, q in t["help"]]]
    shape = shape or s; assert s == shape, f"{lang} is missing something"
    body = f'<p class="subtle">{t["date"]}</p>\n' + "\n".join((f"<h2>{html.escape(h)}</h2>\n" if h else "") + blocks(b) for h, b in t["policy"]) + "\n" + contact(t)
    page(lang, "privacy", body, t["privacy"], t["intro"])
    faq = "\n".join(f'<h2>{html.escape(h)}</h2>\n<div class="card">\n' + "\n".join(f"<section><h3>{html.escape(q)}</h3><p>{rich(a)}</p></section>" for q, a in qs) + "\n</div>" for h, qs in t["help"])
    page(lang, "support", f"<p>{t['lead']}</p>\n{contact(t)}\n{faq}", t["support"], t["lead"])
# Short addresses open the visitor's language, English otherwise.
for kind, up in (("privacy", "../"), ("support", "../"), ("", "")):
    k = kind or "support"
    links = "".join(f'<li><a href="{up}{l}/{k}/">{n}</a></li>' for l, n in NAMES.items())
    doc = f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Florenda</title><link rel="icon" href="{up}icon.png"><link rel="stylesheet" href="{up}style.css"><script>var l=(navigator.language||"en").slice(0,2);location.replace("{up}"+({list(NAMES)}.indexOf(l)<0?"en":l)+"/{k}/")</script></head><body><main><h1>Florenda</h1><ul>{links}</ul></main></body></html>\n'
    if kind: os.makedirs(kind, exist_ok=True)
    open(os.path.join(kind, "index.html"), "w").write(doc)
print("built", len(T), "languages")
