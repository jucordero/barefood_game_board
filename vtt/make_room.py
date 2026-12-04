"""Build a Virtualtabletop.io room for the Barefood game from the game's CSV files.

Usage (from the repo root):
    python vtt/make_room.py

Optional arguments: python vtt/make_room.py [library_folder] [output_folder]
By default it reads the CSVs in library/ and writes into vtt/.

Writes:
    barefood.vtt   upload this in VTT (Add game, then upload file)

The Google Sheet stays the master copy: re-export the CSVs with
library/load_shock_library.py, then run this script again.
"""

import html
import json
import math
import sys
import zipfile
from pathlib import Path

import pandas as pd

# Which "FSA status" values make it into the decks. Add "Reserve" here to include those.
INCLUDE_STATUS = {"Keep", "New", "Revise"}

# Starting (and maximum) tokens per stakeholder: (financial, political).
# Same values as gui/status.py in the Streamlit app.
STAKEHOLDERS = {
    "Finance": (4, 1),
    "Government": (0, 5),
    "Agri-tech & Bio-tech": (1, 1),
    "Food production": (2, 2),
    "Food distribution": (2, 2),
    "Retail": (2, 2),
    "Consumers + Third sector": (3, 0),
}
STAKEHOLDER_COLOURS = {"Finance": "#9ad47d", "Government": "#ebdb72"}

INDICATORS = [
    ("Food Affordability", "Food affordability", "aff"),
    ("Food Availability", "Food availability", "ava"),
    ("Self-Sufficiency", "Self-sufficiency", "suf"),
    ("Infrastructure Resilience", "Infrastructure resilience", "res"),
    ("Trust", "Trust", "tru"),
]

# (background, text colour) per effect symbol, from utils/cards.py
EFFECT_STYLE = {
    "–": ("#ffb4ba", "#842029"),
    "+": ("#93ffc2", "#0f5132"),
    "~": ("#ffecae", "#664d03"),
    "": ("#e2e3e5", "#41464b"),
}

CARD_W, CARD_H = 150, 240
HOLDER_PAD = 4  # VTT's default dropOffsetX / dropOffsetY

widgets = {}


def add(w):
    widgets[w["id"]] = w
    return w


def label(id, x, y, w, h, text=None, css="", html_=None, layer=None):
    d = {"id": id, "x": x, "y": y, "width": w, "height": h, "movable": False, "css": css}
    if html_ is not None:
        d["html"] = html_
    else:
        d["text"] = text
    if layer is not None:
        d["layer"] = layer
    return add(d)


def button(id, x, y, w, h, text, routine, css=""):
    return add({"type": "button", "id": id, "x": x, "y": y, "width": w, "height": h,
                "text": text, "css": css, "clickRoutine": routine})


def clean(v):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return ""
    return str(v).strip()


# ---------------------------------------------------------------- cards

def card_type_props(row, kind):
    p = {"title": clean(row["title"]), "desc": clean(row["effects summary"])}
    for col, name, key in INDICATORS:
        sym = clean(row.get(col))
        if sym not in EFFECT_STYLE:
            sym = ""
        bg, fg = EFFECT_STYLE[sym]
        p[key + "Text"] = f"{sym or ' '} {name}"
        p[key + "Css"] = (f"background:{bg};color:{fg};border-radius:3px;padding-left:4px;"
                          "box-sizing:border-box;line-height:13px;font-weight:500")
    if kind == "intervention":
        p["fin"] = clean(row["financial support"]).replace(" ", "")
        p["pol"] = clean(row["political support"]).replace(" ", "")
    return p


def face_template(kind):
    head_bg = "#d40000" if kind == "crisis" else "#00a136"
    objs = [{
        "type": "text", "x": 5, "y": 5, "width": CARD_W - 10, "height": 34,
        "fontSize": 11, "textAlign": "left", "color": "white",
        "css": (f"background:{head_bg};border-radius:3px;padding:2px 4px;box-sizing:border-box;"
                "font-weight:bold;line-height:1.15;overflow:hidden"),
        "dynamicProperties": {"value": "title"},
    }]
    y = 43
    if kind == "intervention":
        for i, (prop, cap) in enumerate((("fin", "Financial"), ("pol", "Political"))):
            x = 5 + i * 70
            objs.append({"type": "text", "x": x, "y": y, "width": 68, "height": 9,
                         "fontSize": 7, "textAlign": "left", "color": "#333", "value": cap})
            objs.append({"type": "text", "x": x, "y": y + 9, "width": 68, "height": 11,
                         "fontSize": 8, "textAlign": "left", "color": "black",
                         "dynamicProperties": {"value": prop}})
        y += 23
    for _, _, key in INDICATORS:
        objs.append({"type": "text", "x": 5, "y": y, "width": CARD_W - 10, "height": 13,
                     "fontSize": 8, "textAlign": "left", "color": "black",
                     "dynamicProperties": {"value": key + "Text", "css": key + "Css"}})
        y += 15
    objs.append({"type": "text", "x": 5, "y": y + 2, "width": CARD_W - 10, "height": CARD_H - y - 6,
                 "fontSize": 6.3, "textAlign": "left", "color": "black",
                 "css": "line-height:1.2;white-space:pre-line;overflow:hidden",
                 "dynamicProperties": {"value": "desc"}})
    return [{"objects": objs, "border": False, "radius": 8,
             "css": "background:#f6f6f6;border:2px solid black;box-sizing:border-box"}]


def build_deck(kind, df, deck_id, deck_x, index_holders):
    df = df[df["FSA status"].isin(INCLUDE_STATUS)].reset_index(drop=True)
    prefix = "cr" if kind == "crisis" else "in"
    card_types = {}
    for _, row in df.iterrows():
        card_types[f"{prefix}{int(row['id']):03d}"] = card_type_props(row, kind)
    add({"type": "deck", "id": deck_id, "x": deck_x, "y": 1100,
         "cardDefaults": {"width": CARD_W, "height": CARD_H, "enlarge": 2.2},
         "faceTemplates": face_template(kind), "cardTypes": card_types})

    # Lay the cards face up in the index holders, sorted by title
    names = sorted(card_types, key=lambda k: card_types[k]["title"].lower())
    per = math.ceil(len(names) / len(index_holders))
    for h, holder_id in enumerate(index_holders):
        chunk = names[h * per:(h + 1) * per]
        step = widgets[holder_id]["stackOffsetY"]
        for i, ct in enumerate(chunk):
            add({"type": "card", "id": f"{ct}", "deck": deck_id, "cardType": ct,
                 "parent": holder_id, "x": HOLDER_PAD, "y": HOLDER_PAD + i * step, "z": i + 1})
    return len(names), per


def index_holder(id, x, y, n_cards, step):
    return add({"type": "holder", "id": id, "x": x, "y": y,
                "width": CARD_W + 2 * HOLDER_PAD,
                "height": CARD_H + 2 * HOLDER_PAD + (n_cards - 1) * step,
                "stackOffsetY": step, "alignChildren": True, "dropTarget": {"type": "card"}})


# ---------------------------------------------------------------- layout

def build(lib: Path):
    crises = pd.read_csv(lib / "crises_FSA.csv")
    interventions = pd.read_csv(lib / "interventions_FSA.csv")
    scenarios = pd.read_csv(lib / "scenarios_FSA.csv")

    n_cr = int(crises["FSA status"].isin(INCLUDE_STATUS).sum())
    n_in = int(interventions["FSA status"].isin(INCLUDE_STATUS).sum())
    step = 17
    hw = CARD_W + 2 * HOLDER_PAD

    # Title
    label("title", 335, 2, 930, 38, "Barefood",
          "font-size:26px;font-weight:bold;text-align:center;line-height:38px")

    # Crisis index (left)
    label("cr_head", 5, 8, 320, 40, html_=(
        "<div style='background:#ff5d5d;border:1px solid black;border-radius:6px;"
        "text-align:center;font-weight:bold;font-size:18px;line-height:38px'>Crises</div>"))
    per_cr = math.ceil(n_cr / 2)
    index_holder("cr_index_1", 5, 55, per_cr, step)
    index_holder("cr_index_2", 5 + hw + 4, 55, per_cr, step)
    build_deck("crisis", crises, "deck_crisis", 1700, ["cr_index_1", "cr_index_2"])

    # Intervention index (right)
    label("in_head", 1275, 8, 320, 40, html_=(
        "<div style='background:#5dff7b;border:1px solid black;border-radius:6px;"
        "text-align:center;font-weight:bold;font-size:18px;line-height:38px'>Interventions</div>"))
    per_in = math.ceil(n_in / 2)
    index_holder("in_index_1", 1275, 55, per_in, step)
    index_holder("in_index_2", 1275 + hw + 4, 55, per_in, step)
    build_deck("intervention", interventions, "deck_intervention", 1900, ["in_index_1", "in_index_2"])

    # Scenario: one shared panel, four buttons that switch it
    sx, sy, sw = 335, 44, 930
    label("scenario_panel", sx, sy + 32, sw, 222, html_=(
        "<div style='padding:8px;font-size:14px'>Choose a scenario above.</div>"),
        css="background:#efe7f3;border:1px solid black;border-radius:6px;overflow:hidden")
    widgets["scenario_panel"]["enlarge"] = 1.6
    bw = sw / len(scenarios)
    for i, (_, row) in enumerate(scenarios.iterrows()):
        cols = []
        for j in range(1, 5):
            head = html.escape(clean(row[f"headline{j}"]))
            body = html.escape(clean(row[f"summary{j}"])).replace("\n\n", "<br>").replace("\n", " ")
            cols.append(f"<div><div style='font-weight:bold;font-size:11px;margin-bottom:3px'>{head}</div>"
                        f"<div style='font-size:8.6px;line-height:1.22'>{body}</div></div>")
        years = html.escape(clean(row["years"]))
        panel = ("<div style='padding:6px 8px'>"
                 f"<div style='font-weight:bold;font-size:13px;margin-bottom:4px'>Scenario: {years}</div>"
                 "<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:10px'>"
                 + "".join(cols) + "</div></div>")
        button(f"scen_btn_{i}", round(sx + i * bw), sy, round(bw) - 4, 28, clean(row["years"]),
               [{"func": "SET", "collection": ["scenario_panel"], "property": "html", "value": panel}],
               css="background:#c9b7d2;color:black;font-size:13px;border-radius:5px")

    # Rounds
    rx, ry, rw = 335, 310, 310
    for r in range(3):
        x = rx + r * rw
        label(f"round_{r+1}_label", x, ry, rw - 6, 26, f"Round {r+1}",
              "font-size:17px;font-weight:bold;text-align:center;line-height:26px;"
              "background:#fff0cd;border:1px solid black;border-radius:5px")
        for k, (name, yy, bg) in enumerate((("Crises", ry + 32, "#ffdede"),
                                            ("Interventions", ry + 32 + CARD_H + 18, "#deffe5"))):
            add({"type": "holder", "id": f"round_{r+1}_{name.lower()}", "x": x, "y": yy,
                 "width": rw - 6, "height": CARD_H + 2 * HOLDER_PAD, "text": name,
                 "color": bg, "stackOffsetX": 34, "alignChildren": True,
                 "dropTarget": {"type": "card"}})

    # Stakeholders and tokens (bottom left)
    top = 55 + CARD_H + 2 * HOLDER_PAD + (per_cr - 1) * step + 12
    box_h = (995 - top) / len(STAKEHOLDERS)
    for i, (name, (fin, pol)) in enumerate(STAKEHOLDERS.items()):
        y = round(top + i * box_h)
        sid = "sh_" + "".join(c for c in name.lower() if c.isalnum())
        label(sid, 5, y, 320, round(box_h) - 4, name,
              f"background:{STAKEHOLDER_COLOURS.get(name, '#ffffff')};border:2px solid #999;"
              "border-radius:5px;font-size:12px;font-weight:bold;padding:3px 6px;box-sizing:border-box",
              layer=-2)
        for t in range(fin):
            add({"id": f"{sid}_fin_{t}", "x": 195 + t * 22, "y": y + 6, "width": 18, "height": 18,
                 "css": "border-radius:50%;background:#ffd400;border:1px solid #9a7d00",
                 "z": 500 + t})
        for t in range(pol):
            add({"id": f"{sid}_pol_{t}", "x": 195 + t * 22, "y": y + 30, "width": 18, "height": 18,
                 "css": "border-radius:3px;background:#34c759;border:1px solid #1d7a35",
                 "z": 500 + t})

    # Scales and civil unrest (bottom right)
    top_in = 55 + CARD_H + 2 * HOLDER_PAD + (per_in - 1) * step + 12
    x0 = 1275
    label("scales_head", x0, top_in, 320, 30, html_=(
        "<div style='background:linear-gradient(90deg,#ff5d5d,#5dff7b);border:1px solid black;"
        "border-radius:6px;text-align:center;font-weight:bold;font-size:16px;line-height:28px'>Scales</div>"))
    calc = ["// Civil unrest threshold, as in the Streamlit app: 12 - int(average * 10 / 12)"]
    for n, (_, name, key) in enumerate(INDICATORS):
        y = top_in + 36 + n * 33
        label(f"lbl_{key}", x0, y, 170, 30, name, "font-size:13px;line-height:30px")
        sw_id = f"score_{key}"
        add({"id": sw_id, "x": x0 + 210, "y": y, "width": 50, "height": 30, "movable": False,
             "score": 6, "text": 6,
             "css": "font-size:18px;font-weight:bold;text-align:center;line-height:30px;"
                    "background:white;border:1px solid #444;border-radius:4px"})
        for sign, bx, limit, fn in (("-", x0 + 175, 0, "max"), ("+", x0 + 265, 12, "min")):
            button(f"{key}_{'minus' if sign == '-' else 'plus'}", bx, y, 30, 30,
                   "−" if sign == "-" else "+", [
                       f"var v = ${{PROPERTY score OF {sw_id}}} {sign} 1",
                       f"var v = {fn} ${{v}} {limit}",
                       {"func": "SET", "collection": [sw_id], "property": "score", "value": "${v}"},
                       {"func": "SET", "collection": [sw_id], "property": "text", "value": "${v}"},
                       {"func": "CLICK", "collection": ["calc_unrest"]},
                   ], css="font-size:18px;padding:0")
        calc.append(f"var {key} = ${{PROPERTY score OF {sw_id}}}")
    calc += ["var s = ${aff} + ${ava}", "var s = ${s} + ${suf}", "var s = ${s} + ${res}",
             "var s = ${s} + ${tru}", "var t = ${s} / 6", "var t = floor ${t}", "var thr = 12 - ${t}",
             {"func": "SET", "collection": ["unrest_thr"], "property": "score", "value": "${thr}"},
             {"func": "SET", "collection": ["unrest_thr"], "property": "text", "value": "${thr}"}]

    y = top_in + 36 + 5 * 33 + 6
    label("unrest_lbl", x0, y, 170, 34, "Civil unrest threshold", "font-size:13px;font-weight:bold;line-height:34px")
    add({"id": "unrest_thr", "x": x0 + 210, "y": y, "width": 50, "height": 34, "movable": False,
         "score": 7, "text": 7,
         "css": "font-size:20px;font-weight:bold;text-align:center;line-height:34px;"
                "background:#ff6666;border:1px solid black;border-radius:4px"})
    for sign, bx, limit, fn in (("-", x0 + 175, 2, "max"), ("+", x0 + 265, 12, "min")):
        button(f"thr_{'minus' if sign == '-' else 'plus'}", bx, y + 2, 30, 30,
               "−" if sign == "-" else "+", [
                   f"var v = ${{PROPERTY score OF unrest_thr}} {sign} 1",
                   f"var v = {fn} ${{v}} {limit}",
                   {"func": "SET", "collection": ["unrest_thr"], "property": "score", "value": "${v}"},
                   {"func": "SET", "collection": ["unrest_thr"], "property": "text", "value": "${v}"},
               ], css="font-size:18px;padding:0")

    y += 44
    add({"type": "dice", "id": "die1", "x": x0, "y": y, "width": 50, "height": 50, "activeFace": 2})
    add({"type": "dice", "id": "die2", "x": x0 + 58, "y": y, "width": 50, "height": 50, "activeFace": 3})
    button("roll", x0 + 120, y + 5, 90, 40, "Roll!", [
        {"func": "CLICK", "collection": ["die1", "die2"]},
        "var d1 = ${PROPERTY value OF die1}",
        "var d2 = ${PROPERTY value OF die2}",
        "var r = ${d1} + ${d2}",
        "var thr = ${PROPERTY score OF unrest_thr}",
        "var hit = ${thr} > ${r}",
        {"func": "IF", "condition": "${hit}",
         "thenRoutine": [{"func": "SET", "collection": ["roll_result"], "property": "html",
                          "value": "<div style='background:#ff6666;padding:4px;border-radius:4px'>"
                                   "<b>Rolled ${r}, threshold ${thr}: civil unrest is triggered</b></div>"}],
         "elseRoutine": [{"func": "SET", "collection": ["roll_result"], "property": "html",
                          "value": "<div style='background:#93ffc2;padding:4px;border-radius:4px'>"
                                   "<b>Rolled ${r}, threshold ${thr}: no civil unrest</b></div>"}]},
    ], css="font-size:16px;font-weight:bold")
    button("reset_scales", x0 + 218, y + 5, 100, 40, "Reset scales", [
        *[{"func": "SET", "collection": [f"score_{k}" for _, _, k in INDICATORS], "property": p, "value": 6}
          for p in ("score", "text")],
        {"func": "CLICK", "collection": ["calc_unrest"]},
        {"func": "SET", "collection": ["roll_result"], "property": "html", "value": ""},
    ], css="font-size:12px")

    y += 58
    label("roll_result", x0, y, 320, 34, html_="", css="font-size:12px")
    label("roll_rule", x0, y + 36, 320, 34,
          "Roll two dice. If the threshold is higher than the roll, civil unrest is triggered.",
          "font-size:11px;line-height:1.3")
    # Hidden helper that recalculates the threshold; scale buttons click it
    button("calc_unrest", 2100, 0, 60, 30, "calc", calc)

    return n_cr, n_in


def main():
    here = Path(__file__).resolve().parent
    lib = Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent / "library"
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else here
    out.mkdir(parents=True, exist_ok=True)
    n_cr, n_in = build(lib)
    state = {"_meta": {
        "version": 21,
        "gameSettings": {"legacyModes": {"convertNumericVarParametersToNumbers": True,
                                         "useOneAsDefaultForVarParameters": True}},
        "info": {"name": "Barefood", "image": "", "rules": "", "bgg": "", "year": "2026",
                 "mode": "Cooperative", "time": "", "attribution": "", "showName": True,
                 "lastUpdate": 0, "skill": "", "description": "Barefood food system game board",
                 "similarImage": "", "similarName": "", "similarAwards": "", "ruleText": "",
                 "helpText": "", "similarDesigner": "", "variantImage": "",
                 "variant": f"Prototype ({', '.join(sorted(INCLUDE_STATUS))} cards)",
                 "language": "en-US", "players": "1-20"}}}
    state.update(widgets)
    with zipfile.ZipFile(out / "barefood.vtt", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("0.json", json.dumps(state, ensure_ascii=False))
    print(f"{n_cr} crisis cards, {n_in} intervention cards, {len(widgets)} widgets -> {out}")


if __name__ == "__main__":
    main()
