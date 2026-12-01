"""Plu Ultra monthly member newsletter generator (HQ-free).

One template for every studio. Each studio/month is a small JSON file;
sections with no data are dropped automatically (e.g. no events -> no events block).

Usage: python3 newsletter_gen.py studios/chandler-north_2026-12.json out/
"""
import html
import json
import sys
from pathlib import Path

NAVY = "#211551"
RED = "#d6001c"
INK = "#1a1a2e"
MUTED = "#5b5b72"
RULE = "#d9d8e6"
FONT = "'Gotham Narrow','Helvetica Neue',Helvetica,Arial,sans-serif"
LOGO_NAVY = "https://raw.githubusercontent.com/heathbowen-blip/f45-social-assets/d132f340698393811988440c87fbce1a8c6d1a20/email/f45-logo-navy.png"
LOGO = "https://raw.githubusercontent.com/heathbowen-blip/partners/main/ig-shared/f45-logo-white.png"


def e(s):
    return html.escape(s or "", quote=True)


def button(label, url, bg=RED, fg="#ffffff"):
    return f"""
<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
<td bgcolor="{bg}" style="border-radius:2px;">
<a href="{e(url)}" target="_blank" style="display:inline-block;padding:15px 28px;font-family:{FONT};font-size:15px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:{fg};text-decoration:none;">{e(label)}</a>
</td></tr></table>"""


def kicker(text, color=RED):
    return (f'<div style="font-family:{FONT};font-size:12px;font-weight:700;letter-spacing:2px;'
            f'text-transform:uppercase;color:{color};margin:0 0 10px;">{e(text)}</div>')


def label(num, text, color=RED):
    return (f'<div style="font-family:{FONT};font-size:12px;font-weight:700;letter-spacing:2px;'
            f'text-transform:uppercase;color:{color};margin:0 0 10px;">'
            f'<span style="display:inline-block;min-width:26px;">{num:02d}</span>{e(text)}</div>')


def h2(text, color=INK):
    return (f'<h2 style="font-family:{FONT};font-size:28px;line-height:1.1;font-weight:900;'
            f'text-transform:uppercase;color:{color};margin:0 0 14px;">{e(text)}</h2>')


def p(text, color=INK, size=16, extra=""):
    return (f'<p style="font-family:{FONT};font-size:{size}px;line-height:1.55;color:{color};'
            f'margin:0 0 14px;{extra}">{e(text)}</p>')


def section(inner, bg="#ffffff", pad="36px 40px"):
    return f'<tr><td bgcolor="{bg}" style="padding:{pad};">{inner}</td></tr>'


def rule():
    return f'<tr><td style="padding:0 40px;"><div style="height:1px;background:{RULE};line-height:1px;">&nbsp;</div></td></tr>'


def render(d):
    s = d["studio"]
    rows = []

    # Plan the issue: numbered sections in order
    plan = [("lead", d["lead"]["section"])]
    if d.get("motm"):
        plan.append(("motm", "Member of the Month"))
    if d.get("events"):
        plan.append(("events", "On the calendar"))
    if d.get("blocks"):
        plan.append(("blocks", "Good to know"))
    num = {k: i + 1 for i, (k, _) in enumerate(plan)}

    # Masthead (white, open; rendered image with the title in alt text)
    rows.append(f'<tr><td bgcolor="#ffffff"><img src="{e(d["masthead_image"])}" width="600" '
                f'alt="F45 Training {e(s["name"])}: The Monthly, {e(d["month_label"])}. {e(d["masthead_teaser"])}" '
                f'style="display:block;border:0;width:100%;max-width:600px;height:auto;"></td></tr>')

    # Leader's note + in this issue
    note = d["note"]
    toc = "".join(
        f'<tr><td style="padding:9px 0;border-top:1px solid {RULE};font-family:{FONT};font-size:15px;color:{INK};">'
        f'<span style="color:{RED};font-weight:700;display:inline-block;min-width:30px;">{i + 1:02d}</span>{e(t)}</td></tr>'
        for i, (_, t) in enumerate(plan))
    note_html = p(note["greeting"], INK, 17, "font-weight:700;")
    for line in note["lines"]:
        note_html += p(line)
    note_html += p(note["signoff"], INK, 16, "margin:18px 0 2px;")
    note_html += p(note["signature"], MUTED, 14, "margin:0 0 26px;font-weight:700;")
    note_html += (f'<div style="font-family:{FONT};font-size:12px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:{MUTED};margin:0 0 4px;">In this issue</div>'
                  f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{toc}</table>')
    rows.append(section(note_html, pad="38px 40px 36px"))

    rows.append(rule())

    # 01 Feature: open white section, photo inset like the MOTM photo
    lead = d["lead"]
    inner = label(num["lead"], lead["section"]) + h2(lead["headline"])
    if lead.get("image"):
        inner += (f'<a href="{e(lead["url"])}" target="_blank"><img src="{e(lead["image"])}" width="520" '
                  f'alt="{e(lead.get("image_alt", ""))}" style="display:block;border:0;width:100%;max-width:520px;height:auto;"></a>'
                  f'<div style="height:4px;background:{RED};line-height:4px;font-size:0;margin:0 0 24px;">&nbsp;</div>')
    inner += p(lead["body"], INK, 17, "margin:0 0 22px;") + button(lead["button"], lead["url"])
    if lead.get("fine_print"):
        inner += p(lead["fine_print"], MUTED, 12, "margin:14px 0 0;")
    rows.append(section(inner, pad="40px 40px 42px"))
    rows.append(rule())

    # Member of the Month: uses most of the submission
    m = d.get("motm")
    if m:
        meta = " · ".join(x for x in [m.get("meta"), ("@" + m["instagram"]) if m.get("instagram") else ""] if x)
        inner = label(num["motm"], "Member of the Month") + h2(f'Meet {m["name"]}')
        if meta:
            inner += (f'<div style="font-family:{FONT};font-size:13px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;'
                      f'color:{MUTED};margin:-6px 0 20px;">{e(meta)}</div>')
        if m.get("image"):
            inner += (f'<img src="{e(m["image"])}" width="520" alt="{e(m.get("image_alt") or m["name"])}" '
                      f'style="display:block;border:0;width:100%;max-width:520px;height:auto;">'
                      f'<div style="height:4px;background:{RED};line-height:4px;font-size:0;margin:0 0 26px;">&nbsp;</div>')
        if m.get("quote"):
            inner += (f'<p style="font-family:{FONT};font-size:22px;line-height:1.3;font-weight:700;color:{NAVY};margin:0 0 12px;">'
                      f'&ldquo;{e(m["quote"])}&rdquo;</p>')
        if m.get("love"):
            inner += p(m["love"], INK, 16, "margin:0 0 26px;")
        if m.get("story"):
            inner += (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 26px;"><tr>'
                      f'<td bgcolor="#f4f3f9" style="padding:22px 24px;border-left:4px solid {NAVY};">'
                      f'<div style="font-family:{FONT};font-size:11px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:{RED};margin:0 0 8px;">{e(m.get("story_title", "In her words"))}</div>'
                      f'<p style="font-family:{FONT};font-size:16px;line-height:1.6;color:{INK};margin:0;font-style:italic;">&ldquo;{e(m["story"])}&rdquo;</p>'
                      f'</td></tr></table>')
        facts = m.get("facts", [])
        if facts:
            cells = []
            for k, v in facts:
                cells.append(f'<td width="50%" valign="top" style="padding:14px 12px 14px 0;border-top:1px solid {RULE};">'
                             f'<div style="font-family:{FONT};font-size:11px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;color:{MUTED};">{e(k)}</div>'
                             f'<div style="font-family:{FONT};font-size:16px;line-height:1.35;font-weight:700;color:{INK};padding-top:4px;">{e(v)}</div></td>')
            if len(cells) % 2:
                cells.append('<td width="50%"></td>')
            grid = "".join(f'<tr>{cells[i]}{cells[i + 1]}</tr>' for i in range(0, len(cells), 2))
            inner += f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{grid}</table>'
        if m.get("nominate_url"):
            inner += (f'<p style="font-family:{FONT};font-size:15px;line-height:1.5;color:{MUTED};margin:22px 0 0;">'
                      f'Know someone who should be next? <a href="{e(m["nominate_url"])}" target="_blank" '
                      f'style="color:{NAVY};font-weight:700;">Nominate a member &rarr;</a></p>')
        rows.append(section(inner, pad="42px 40px 40px"))

    # Events (dropped when the studio submitted none)
    ev = d.get("events") or []
    if ev:
        items = "".join(
            f'<tr><td style="padding:12px 0;border-top:1px solid {RULE};">'
            f'<div style="font-family:{FONT};font-size:12px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;color:{RED};">{e(x["when"])}</div>'
            f'<div style="font-family:{FONT};font-size:18px;font-weight:700;color:{INK};padding-top:2px;">{e(x["name"])}</div>'
            f'<div style="font-family:{FONT};font-size:15px;color:{MUTED};padding-top:2px;">{e(x.get("detail", ""))}</div>'
            + (f'<div style="padding-top:6px;"><a href="{e(x["link"])}" style="font-family:{FONT};font-size:14px;font-weight:700;color:{NAVY};">RSVP &rarr;</a></div>' if x.get("link") else "")
            + '</td></tr>' for x in ev)
        rows.append(rule())
        rows.append(section(label(num["events"], "On the calendar") + h2("Coming up")
                            + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{items}</table>'))

    # Good to know: small items grouped as one section on a tinted panel
    blocks = d.get("blocks") or []
    if blocks:
        cards = ""
        for b in blocks:
            cards += (f'<tr><td style="padding:18px 0;border-top:1px solid {RULE};">'
                      f'<div style="font-family:{FONT};font-size:17px;font-weight:700;color:{NAVY};margin:0 0 6px;">{e(b["title"])}</div>')
            for line in b.get("lines", []):
                cards += p(line, INK, 15, "margin:0 0 6px;")
            cards += '</td></tr>'
        rows.append(section(label(num["blocks"], "Good to know") + h2("Before you go")
                            + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{cards}</table>',
                            bg="#f4f3f9", pad="40px 40px 30px"))

    # Footer: light, centered, balanced
    rows.append(section(
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center">'
        f'<img src="{LOGO_NAVY}" width="84" alt="F45 Training" style="display:block;border:0;width:84px;height:auto;margin:0 auto 18px;">'
        f'<h2 style="font-family:{FONT};font-size:26px;line-height:1.1;font-weight:900;text-transform:uppercase;color:{NAVY};margin:0 0 20px;text-align:center;">See you in class</h2>'
        f'<table role="presentation" cellpadding="0" cellspacing="0" align="center" style="margin:0 auto;"><tr>'
        f'<td style="border:2px solid {NAVY};border-radius:2px;"><a href="{e(s["schedule_url"])}" target="_blank" '
        f'style="display:inline-block;padding:13px 28px;font-family:{FONT};font-size:15px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:{NAVY};text-decoration:none;">Book your next class</a></td></tr></table>'
        f'<div style="width:40px;height:3px;background:{RED};line-height:3px;font-size:0;margin:28px auto 18px;">&nbsp;</div>'
        f'<p style="font-family:{FONT};font-size:14px;line-height:1.7;color:{MUTED};margin:0;text-align:center;">'
        f'<a href="https://www.instagram.com/{e(s["instagram"])}/" style="color:{NAVY};font-weight:700;text-decoration:none;">@{e(s["instagram"])}</a><br>'
        f'{e(s["address"])}<br>{e(s["phone"])}</p>'
        f'</td></tr></table>', bg="#ffffff", pad="44px 40px 46px"))

    body = "\n".join(rows)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><title>{e(d["subject"])}</title></head>
<body style="margin:0;padding:0;background:#eeedf4;">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">{e(d["preheader"])}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="#eeedf4"><tr><td align="center" style="padding:24px 12px;">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:#ffffff;">
{body}
</table></td></tr></table></body></html>"""


if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    data = json.loads(src.read_text())
    out.mkdir(parents=True, exist_ok=True)
    target = out / (src.stem + ".html")
    target.write_text(render(data))
    print(target, "| subject:", data["subject"], "| preheader:", data["preheader"])
