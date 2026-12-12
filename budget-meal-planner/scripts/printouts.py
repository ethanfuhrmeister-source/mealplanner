#!/usr/bin/env python3
"""Make the two after-shopping printouts for a meal plan, both US letter size.

  Menu.pdf     one page, no dates, laid out like a restaurant menu
  Recipes.pdf  "Before you start" page (cook order, safe temperatures, tools),
               then every recipe on its own page

Usage:
  python3 printouts.py plan.json [--out DIR]

plan.json:
{
  "people": 2,
  "avoid": ["No seafood", "No tomatoes"],            # allergies and restrictions
  "order_note": "Chicken first: it keeps 1-2 days.",  # optional, shown above the cook order
  "appliances": ["Stovetop", "Oven"],                 # optional
  "cookware": ["Large skillet with lid"],             # optional
  "meals": [                                          # list them in the order to cook them
    {"name": "Lemon pepper chicken, roasted potatoes, broccoli",
     "leftover_night": false,                         # true for a meal made from leftovers
     "time": "15 min hands-on, 40 min total",
     "ingredients": ["1 lb chicken breast", "..."],
     "steps": [["Roast the potatoes.", "Heat the oven to 425F ..."], "or a plain string step"],
     "leftovers": "Keeps 3-4 days."}
  ]
}
Needs reportlab (pip install reportlab).
"""
import argparse, json, os, re, sys

from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (KeepTogether, ListFlowable, ListItem, PageBreak,
                                Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

# ---- fonts: DejaVu covers fractions like ⅓; fall back to Helvetica/Times ----
SANS, SANS_B, SERIF, SERIF_I, SERIF_B = "Helvetica", "Helvetica-Bold", "Times-Roman", "Times-Italic", "Times-Bold"
UNICODE = False
for d in ("/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu", "/Library/Fonts", os.path.expanduser("~/Library/Fonts")):
    try:
        pdfmetrics.registerFont(TTFont("DV", os.path.join(d, "DejaVuSans.ttf")))
        pdfmetrics.registerFont(TTFont("DV-B", os.path.join(d, "DejaVuSans-Bold.ttf")))
        pdfmetrics.registerFont(TTFont("DVS", os.path.join(d, "DejaVuSerif.ttf")))
        pdfmetrics.registerFont(TTFont("DVS-I", os.path.join(d, "DejaVuSerif-Italic.ttf")))
        pdfmetrics.registerFont(TTFont("DVS-B", os.path.join(d, "DejaVuSerif-Bold.ttf")))
        SANS, SANS_B, SERIF, SERIF_I, SERIF_B = "DV", "DV-B", "DVS", "DVS-I", "DVS-B"
        UNICODE = True
        break
    except Exception:
        continue

FRACTIONS = {"⅓": "1/3", "⅔": "2/3", "⅛": "1/8", "⅜": "3/8", "⅝": "5/8", "⅞": "7/8", "⅕": "1/5"}


def t(s):
    """Escape for Paragraph markup; spell out fractions the built-in fonts lack."""
    s = str(s or "")
    if not UNICODE:
        for k, v in FRACTIONS.items():
            s = s.replace(k, v)
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---- the same rules as the planner page (index.html) ----
def is_leftover(m):
    return bool(m.get("leftover_night")) or "leftover" in (m.get("name", "") + " " + str(m.get("kind", ""))).lower()


def split_dish(name):
    """'Pork tenderloin, roasted potatoes, green beans' -> ('Pork tenderloin', 'with roasted potatoes and green beans')."""
    s = str(name or "").strip()
    c = s.find(",")
    if c > 0 and len(s[:c].split()) > 2 and not re.search(r"\b(with|over)\b", s, re.I):
        rest = [re.sub(r"^(and|with)\s+", "", x.strip(), flags=re.I) for x in s[c + 1:].split(",") if x.strip()]
        sides = ", ".join(rest[:-1]) + " and " + rest[-1] if len(rest) > 1 else (rest[0] if rest else "")
        return s[:c].strip(), ("with " + sides) if sides else ""
    m = re.match(r"^(.+?)\s+((?:with|over)\s+.+)$", s, re.I)
    return (m.group(1), m.group(2)) if m else (s, "")


def safe_temps(meals):
    """USDA safe minimum internal temperatures, only for what the plan uses."""
    txt = " ".join(m.get("name", "") + " " + " ".join(ings(m)) for m in meals).lower()
    rows = []
    if re.search(r"chicken|turkey|duck", txt):
        rows.append(("Chicken and turkey, whole cuts or ground", "165°F", "No pink inside, juices run clear"))
    if re.search(r"ground (beef|pork|lamb|chuck)|beef burger|hamburger|meatball|meatloaf|italian sausage|breakfast sausage|fresh sausage", txt):
        rows.append(("Ground beef, pork or lamb", "160°F", "No pink inside"))
    if re.search(r"pork|beef|steak|lamb|chop|tenderloin|roast", txt):
        rows.append(("Pork, beef or lamb steaks, chops and roasts", "145°F, then rest 3 min",
                     "Faint pink in the center is fine for pork; a braised roast is done when a fork twists in easily"))
    if re.search(r"\b(fish|salmon|cod|tilapia|shrimp|tuna|scallops?|crab)\b", txt):
        rows.append(("Fish and shellfish", "145°F", "Flesh is opaque and flakes with a fork"))
    if re.search(r"\beggs?\b", txt):
        rows.append(("Eggs and egg dishes", "160°F", "Whites and yolks are firm"))
    if re.search(r"smoked sausage|\bham\b|hot dog", txt):
        rows.append(("Precooked sausage, ham or hot dogs", "165°F", "Hot all the way through"))
    rows.append(("Leftovers, reheated", "165°F", "Steaming hot all the way through"))
    return rows


def ings(m):
    return m.get("ingredients") or m.get("ing") or []


def steps(m):
    out = []
    for s in m.get("steps") or []:
        out.append((str(s[0]), str(s[1])) if isinstance(s, (list, tuple)) and len(s) > 1 else ("", str(s)))
    return out


# ---- styles ----
ST = {
    "menu_h": ParagraphStyle("mh", fontName=SANS_B, fontSize=30, leading=36, alignment=TA_CENTER),
    "menu_sec": ParagraphStyle("ms", fontName=SANS, fontSize=11, leading=14, alignment=TA_CENTER, spaceBefore=22, spaceAfter=12),
    "menu_dish": ParagraphStyle("md", fontName=SANS_B, fontSize=14.5, leading=18, alignment=TA_CENTER),
    "menu_side": ParagraphStyle("mside", fontName=SERIF_I, fontSize=11.5, leading=15, alignment=TA_CENTER, spaceAfter=15, textColor=colors.HexColor("#333333")),
    "menu_foot": ParagraphStyle("mf", fontName=SANS, fontSize=9, leading=12, alignment=TA_CENTER, spaceBefore=26, textColor=colors.HexColor("#333333")),
    "h1": ParagraphStyle("h1", fontName=SANS_B, fontSize=24, leading=28, spaceAfter=4),
    "sub": ParagraphStyle("sub", fontName=SERIF, fontSize=11, leading=15, spaceAfter=14, textColor=colors.HexColor("#333333")),
    "h2": ParagraphStyle("h2", fontName=SANS_B, fontSize=16, leading=20, spaceAfter=4),
    "h3": ParagraphStyle("h3", fontName=SANS_B, fontSize=10, leading=13, spaceBefore=12, spaceAfter=4),
    "time": ParagraphStyle("time", fontName=SERIF_I, fontSize=11, leading=15, spaceAfter=6, textColor=colors.HexColor("#333333")),
    "body": ParagraphStyle("body", fontName=SERIF, fontSize=11, leading=15),
    "cell": ParagraphStyle("cell", fontName=SERIF, fontSize=10, leading=13),
    "cellh": ParagraphStyle("cellh", fontName=SANS_B, fontSize=9.5, leading=12),
    "note": ParagraphStyle("note", fontName=SERIF, fontSize=11, leading=15, leftIndent=8, borderPadding=(2, 0, 2, 6),
                           borderColor=colors.black, borderWidth=0, spaceAfter=6),
}


def spaced(s):
    return t(str(s).upper())


def bullets(items, ordered=False):
    return ListFlowable([ListItem(Paragraph(x, ST["body"]), leftIndent=16) for x in items],
                        bulletType="1" if ordered else "bullet", start=1 if ordered else None, bulletFormat="%s." if ordered else None,
                        leftIndent=16, bulletFontName=SERIF, bulletFontSize=10 if ordered else 7)


def doc(path, title):
    return SimpleDocTemplate(path, pagesize=letter, leftMargin=0.6 * inch, rightMargin=0.6 * inch,
                             topMargin=0.6 * inch, bottomMargin=0.6 * inch, title=title)


def make_menu(plan, path):
    meals = plan["meals"]
    mains = [m for m in meals if not is_leftover(m)]
    lefts = [m for m in meals if is_leftover(m)]
    story = [Spacer(1, 0.3 * inch), Paragraph(spaced("Menu"), ST["menu_h"]), Spacer(1, 10)]
    rule = Table([[""]], colWidths=[1.2 * inch], rowHeights=[1])
    rule.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, -1), 1.5, colors.black)]))
    story += [rule, Spacer(1, 10)]

    def dish(m):
        a, b = split_dish(m.get("name"))
        out = [Paragraph(t(a), ST["menu_dish"])]
        out.append(Paragraph(t(b), ST["menu_side"]) if b else Spacer(1, 15))
        return KeepTogether(out)

    story.append(Paragraph(spaced("Mains"), ST["menu_sec"]))
    story += [dish(m) for m in mains]
    if lefts:
        story.append(Paragraph(spaced("Leftover night"), ST["menu_sec"]))
        story += [dish(m) for m in lefts]
    avoid = [a for a in plan.get("avoid") or [] if a]
    if avoid:
        story.append(Paragraph(t("  ·  ".join(a.upper() for a in avoid)), ST["menu_foot"]))
    doc(path, "Menu").build(story)


def make_recipes(plan, path):
    meals = plan["meals"]
    avoid = [a for a in plan.get("avoid") or [] if a]
    people = plan.get("people") or 2
    n = len(meals)
    story = [Paragraph("Recipes", ST["h1"]),
             Paragraph(t(f"{n} recipe{'' if n == 1 else 's'}, each for {people}" + "".join(" · " + a for a in avoid)), ST["sub"]),
             Paragraph("Before you start", ST["h2"])]
    note = plan.get("order_note") or plan.get("order")
    if note:
        story.append(Paragraph(t(note), ST["body"]))
    story.append(Paragraph(spaced("Cook in this order"), ST["h3"]))
    if not note:
        story.append(Paragraph("What spoils first gets cooked first: fish, ground meat and raw poultry keep only 1–2 days "
                               "in the fridge; pork and beef keep 3–5 days.", ST["body"]))
    story.append(bullets([t(split_dish(m.get("name"))[0]) for m in meals], ordered=True))

    story.append(Paragraph(spaced("Safe temperatures"), ST["h3"]))
    rows = [[Paragraph("Food", ST["cellh"]), Paragraph("Done at", ST["cellh"]), Paragraph("No thermometer?", ST["cellh"])]]
    rows += [[Paragraph(t(a), ST["cell"]), Paragraph(t(b), ST["cell"]), Paragraph(t(c), ST["cell"])] for a, b, c in safe_temps(meals)]
    tbl = Table(rows, colWidths=[2.3 * inch, 1.4 * inch, 3.6 * inch], repeatRows=1)
    tbl.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.75, colors.HexColor("#777777")),
                             ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eeeeee")),
                             ("VALIGN", (0, 0), (-1, -1), "TOP"),
                             ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    story.append(tbl)
    tools = list(dict.fromkeys((plan.get("appliances") or []) + (plan.get("cookware") or [])))
    if tools:
        story.append(Paragraph(spaced("You'll need"), ST["h3"]))
        story.append(Paragraph(t(", ".join(tools) + ", plus knives, a cutting board, bowls, and measuring cups and spoons."), ST["body"]))

    for m in meals:
        story.append(PageBreak())
        story.append(Paragraph(t(m.get("name")), ST["h2"]))
        if m.get("time"):
            story.append(Paragraph(t(m["time"]), ST["time"]))
        story.append(Paragraph(spaced("Ingredients"), ST["h3"]))
        story.append(bullets([t(x) for x in ings(m)]))
        story.append(Paragraph(spaced("Steps"), ST["h3"]))
        st = steps(m)
        if st:
            story.append(bullets([(f"<b>{t(a)}</b> " if a else "") + t(b) for a, b in st], ordered=True))
        else:
            story.append(Paragraph("<i>No steps written for this recipe yet.</i>", ST["body"]))
        left = m.get("leftovers") or m.get("left")
        if left:
            story.append(Spacer(1, 8))
            story.append(Paragraph("<b>Leftovers:</b> " + t(left), ST["body"]))
    doc(path, "Recipes").build(story)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    with open(a.plan) as f:
        plan = json.load(f)
    if not plan.get("meals"):
        sys.exit("plan.json has no meals")
    os.makedirs(a.out, exist_ok=True)
    menu, book = os.path.join(a.out, "Menu.pdf"), os.path.join(a.out, "Recipes.pdf")
    make_menu(plan, menu)
    make_recipes(plan, book)
    print(menu)
    print(book)


if __name__ == "__main__":
    main()
