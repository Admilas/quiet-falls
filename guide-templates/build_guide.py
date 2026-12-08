#!/usr/bin/env python3
"""Quiet Falls guide builder.

Fill in a guide-info.txt, drop photos in the same folder, and this builds a
finished, buyer-stamped guide PDF in one of two layouts.

Usage:
  python3 build_guide.py <folder> --style classic|field [--copy 3] [--buyer a@b.com] [--sample]

The guide-info.txt format:

  name: Falls No. 03 — The Cedar Staircase
  area: Central Cascades, WA
  type: Waterfall            (Waterfall / Swim hole / Waterfall + Swim hole / Creek spot / Lake / Other)
  difficulty: Moderate       (Easy / Moderate / Hard)
  distance: 3.2 mi round trip
  season: May–Oct
  swim: No                   (Yes / No)
  hammock: Yes               (Yes / No — are there good trees for a hammock?)
  copies: 25
  photo1: cedar-main.jpg     (optional — a placeholder box is used if missing)
  photo2: cedar-pool.jpg     (optional, field style uses it; classic ignores it)

  [about]
  Free text, as many lines as you like.

  [directions-public]
  The non-secret approach anyone could know.

  [directions-secret]
  Parking: ...
  Turnoff: ...
  Final approach: ...
  (This section is rendered into the PDF as an IMAGE, never as copyable text.)

  [challenges]
  - One challenge per line, starting with "- "
  - ...

  [bring]
  Free text or lines, what to bring.
"""
import argparse, os, sys
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, Image as RLImage, HRFlowable, Table, TableStyle)

FOREST = HexColor("#1d2b22"); MOSS = HexColor("#3c5a45"); FERN = HexColor("#6f9a7d")
BODY = HexColor("#3d443a"); ACCENT = HexColor("#c98f3d"); SAND = HexColor("#e5ddc8")
CREAM = HexColor("#f3efe4")

# ---------------- helpers ----------------

def load_font(bold, size):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    p = f"/usr/share/fonts/truetype/dejavu/{name}"
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()

def parse_info(folder):
    path = os.path.join(folder, "guide-info.txt")
    if not os.path.exists(path):
        sys.exit(f"No guide-info.txt in {folder}")
    fields, sections, current = {}, {}, None
    for raw in open(path, encoding="utf-8").read().splitlines():
        line = raw.rstrip()
        if line.startswith("[") and line.endswith("]"):
            current = line[1:-1].strip()
            sections[current] = []
        elif current:
            sections[current].append(line)
        elif ":" in line and line.strip():
            k, v = line.split(":", 1)
            fields[k.strip().lower()] = v.strip()
    return fields, {k: "\n".join(v).strip() for k, v in sections.items()}

def get_photo(folder, name, build_dir, label):
    """Return a JPG path for the named photo, or generate a placeholder box."""
    if name:
        for cand in (os.path.join(folder, name), name):
            if os.path.exists(cand):
                im = Image.open(cand).convert("RGB")
                out = os.path.join(build_dir, f"photo-{label}.jpg")
                im.save(out, quality=88)
                return out
    im = Image.new("RGB", (1600, 1000), (60, 90, 69))
    d = ImageDraw.Draw(im)
    d.rectangle([24, 24, 1576, 976], outline=(243, 239, 228), width=6)
    d.text((800, 440), "YOUR PHOTO HERE", font=load_font(True, 84), fill=(243, 239, 228), anchor="mm")
    d.text((800, 540), "Drop the image file in the guide folder", font=load_font(False, 44), fill=(229, 221, 200), anchor="mm")
    d.text((800, 610), "and name it in guide-info.txt (photo1 / photo2)", font=load_font(False, 44), fill=(229, 221, 200), anchor="mm")
    out = os.path.join(build_dir, f"photo-{label}.jpg")
    im.save(out, quality=88)
    return out

def render_secret_image(secret_text, build_dir):
    """Render the secret directions into a PNG so the PDF holds pixels, not text."""
    lines = [l for l in secret_text.splitlines() if l.strip()] or ["(secret directions go here)"]
    wrapped = []
    for l in lines:
        while len(l) > 62:
            cut = l.rfind(" ", 0, 62)
            wrapped.append(l[:cut]); l = l[cut + 1:]
        wrapped.append(l)
    W = 1240; H = 150 + 52 * (len(wrapped) + 2)
    img = Image.new("RGB", (W, H), (243, 239, 228))
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 8, H - 8], outline=(29, 43, 34), width=6)
    d.text((50, 34), "EXACT TRAILHEAD — DELIVERED AS AN IMAGE", font=load_font(True, 38), fill=(29, 43, 34))
    d.text((50, 88), "So it can't be copied, pasted, or searched.", font=load_font(False, 30), fill=(74, 82, 69))
    y = 150
    for l in wrapped:
        d.text((50, y), l, font=load_font(False, 33), fill=(34, 39, 31))
        y += 52
    out = os.path.join(build_dir, "secret.png")
    img.save(out)
    return out, W, H

def st(name, **kw):
    base = dict(fontName="Helvetica", fontSize=11.5, leading=17, textColor=BODY)
    base.update(kw)
    return ParagraphStyle(name, **base)

def make_styles():
    return {
        "title":   st("title", fontName="Helvetica-Bold", fontSize=29, leading=35, textColor=FOREST, alignment=TA_CENTER),
        "subtitle": st("subtitle", fontSize=13, leading=19, textColor=MOSS, alignment=TA_CENTER),
        "kick":    st("kick", fontSize=11, textColor=FERN, alignment=TA_CENTER),
        "h2":      st("h2", fontName="Helvetica-Bold", fontSize=16, leading=21, textColor=FOREST, spaceBefore=16, spaceAfter=6),
        "body":    st("body", spaceAfter=8),
        "bullet":  st("bullet", leftIndent=16, spaceAfter=4),
        "center":  st("center", alignment=TA_CENTER, spaceAfter=8),
        "reg":     st("reg", fontName="Helvetica-Bold", fontSize=15, leading=21, textColor=FOREST, alignment=TA_CENTER),
        "small":   st("small", fontSize=10, leading=14),
    }

def bullets(text):
    return [l[2:].strip() if l.strip().startswith("- ") else l.strip()
            for l in text.splitlines() if l.strip()]

def glance_rows(f):
    return [
        ("Type", f.get("type", "—")),
        ("Difficulty", f.get("difficulty", "—")),
        ("Distance", f.get("distance", "—")),
        ("Swimming", f.get("swim", "—")),
        ("Hammock spot", f.get("hammock", "—")),
        ("Crowd level", f.get("crowds", "—")),
        ("Cliff jumping", f.get("cliff", "—")),
        ("Best season", f.get("season", "—")),
        ("Copies", f"{f.get('copies', '—')} ever, then retired"),
    ]

# ---------------- layouts ----------------

def build(folder, style, copy_no, buyer, sample, out_path):
    f, sec = parse_info(folder)
    build_dir = os.path.join(folder, "_build"); os.makedirs(build_dir, exist_ok=True)
    S = make_styles()
    copies = f.get("copies", "25")
    stamp = (f"Quiet Falls · {f.get('name','Guide').split('—')[0].strip()} · "
             f"Copy #{copy_no} of {copies} · Registered to {buyer}")
    photo1 = get_photo(folder, f.get("photo1"), build_dir, "1")
    photo2 = get_photo(folder, f.get("photo2"), build_dir, "2")
    secret_img, sw, sh = render_secret_image(sec.get("directions-secret", ""), build_dir)

    def on_page(canv, doc):
        if sample:
            canv.saveState()
            canv.translate(LETTER[0] / 2, LETTER[1] / 2); canv.rotate(32)
            canv.setFillColor(Color(60/255, 90/255, 69/255, alpha=0.07))
            canv.setFont("Helvetica-Bold", 100); canv.drawCentredString(0, -34, "TEMPLATE")
            canv.restoreState()
        canv.saveState()
        canv.setFillColor(MOSS); canv.setFont("Helvetica", 7.8)
        canv.drawCentredString(LETTER[0] / 2, 30, stamp)
        canv.drawRightString(LETTER[0] - 0.6 * inch, 30, f"Page {doc.page}")
        canv.restoreState()

    doc = BaseDocTemplate(out_path, pagesize=LETTER,
                          leftMargin=0.85 * inch, rightMargin=0.85 * inch,
                          topMargin=0.8 * inch, bottomMargin=0.7 * inch,
                          title=f"Quiet Falls — {f.get('name','Guide')}", author="Quiet Falls")
    doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height)], onPage=on_page)])
    story = []
    name = f.get("name", "Falls No. __ — Your Falls Name")
    area = f.get("area", "Area, WA")

    if style == "classic":
        story.append(Spacer(1, 0.4 * inch))
        story.append(Paragraph("QUIET FALLS", S["kick"]))
        story.append(Spacer(1, 0.1 * inch))
        story.append(Paragraph(name, S["title"]))
        story.append(Paragraph(area, S["subtitle"]))
        story.append(Spacer(1, 0.22 * inch))
        story.append(RLImage(photo1, width=doc.width, height=doc.width * 0.6))
        story.append(Spacer(1, 0.2 * inch))
        story.append(Paragraph("This copy is registered", S["h2"]))
        story.append(Paragraph(f"Copy #{copy_no} of {copies} — registered to {buyer}", S["reg"]))
        story.append(Paragraph("Every Quiet Falls guide is stamped with its copy number and the buyer's "
                               "email, here and in the footer of every page. If a copy is shared or posted, "
                               "it can be traced to its buyer. By buying this guide you agree to the Quiet "
                               "Promise: no geotagging, no sharing coordinates, no forwarding this file, "
                               "leave no trace.", S["body"]))
        story.append(Paragraph("About this spot", S["h2"]))
        story.append(Paragraph(sec.get("about", "(about text goes here)").replace("\n", "<br/>"), S["body"]))
        story.append(Paragraph("The trip at a glance", S["h2"]))
        for k, v in glance_rows(f):
            story.append(Paragraph(f"• <b>{k}:</b> {v}", S["bullet"]))
        story.append(Paragraph("How to get there", S["h2"]))
        story.append(Paragraph(sec.get("directions-public", "(public approach goes here)").replace("\n", "<br/>"), S["body"]))
        story.append(RLImage(secret_img, width=doc.width, height=doc.width * (sh / sw)))
        story.append(Paragraph("Potential challenges", S["h2"]))
        for b in bullets(sec.get("challenges", "")):
            story.append(Paragraph("• " + b, S["bullet"]))
        story.append(Paragraph("What to bring", S["h2"]))
        story.append(Paragraph(sec.get("bring", "(what to bring goes here)").replace("\n", "<br/>"), S["body"]))
        story.append(Paragraph("The Quiet Promise", S["h2"]))
        story.append(Paragraph("Post the photo if you like, but never the location. No pins, no coordinates, "
                               "no trail names that give it away. Pack out everything. Go with a small group, "
                               "on a weekday if you can.", S["body"]))

    else:  # field sheet — compact, photo-forward, need-to-know up front
        story.append(Paragraph("QUIET FALLS · FIELD SHEET", S["kick"]))
        story.append(Spacer(1, 0.08 * inch))
        story.append(Paragraph(name, S["title"]))
        story.append(Paragraph(area, S["subtitle"]))
        story.append(Spacer(1, 0.18 * inch))
        rows = [[Paragraph(f"<b>{k}</b>", S["small"]), Paragraph(v, S["small"])] for k, v in glance_rows(f)]
        rows.append([Paragraph("<b>Registered</b>", S["small"]),
                     Paragraph(f"Copy #{copy_no} of {copies} · {buyer} — stamped on every page; sharing is traceable.", S["small"])])
        t = Table(rows, colWidths=[1.5 * inch, doc.width - 1.5 * inch])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), SAND), ("BOX", (0, 0), (-1, -1), 1, FERN),
            ("INNERGRID", (0, 0), (-1, -1), 0.4, HexColor("#cfd8bd")),
            ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ]))
        story.append(Paragraph("NEED TO KNOW", ParagraphStyle("ntk", parent=S["h2"], spaceBefore=4)))
        story.append(t)
        story.append(Spacer(1, 0.14 * inch))
        story.append(RLImage(photo1, width=doc.width, height=doc.width * 0.58))
        story.append(Paragraph("About this spot", S["h2"]))
        story.append(Paragraph(sec.get("about", "(about text goes here)").replace("\n", "<br/>"), S["body"]))
        story.append(Paragraph("Directions", S["h2"]))
        story.append(Paragraph(sec.get("directions-public", "(public approach goes here)").replace("\n", "<br/>"), S["body"]))
        story.append(RLImage(secret_img, width=doc.width, height=doc.width * (sh / sw)))
        story.append(Spacer(1, 0.1 * inch))
        story.append(RLImage(photo2, width=doc.width, height=doc.width * 0.5))
        story.append(Paragraph("Challenges — check before you go", S["h2"]))
        for b in bullets(sec.get("challenges", "")):
            story.append(Paragraph("☐ " + b, S["bullet"]))
        story.append(Paragraph("Pack list", S["h2"]))
        for b in bullets(sec.get("bring", "")):
            story.append(Paragraph("☐ " + b, S["bullet"]))
        story.append(Paragraph("The Quiet Promise", S["h2"]))
        story.append(Paragraph("No geotags. No shared coordinates. No forwarding this file. "
                               "Leave it exactly as you found it.", S["body"]))

    doc.build(story)
    print("Built:", out_path)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--style", choices=["classic", "field"], default="classic")
    ap.add_argument("--copy", default="__")
    ap.add_argument("--buyer", default="buyer@email.com")
    ap.add_argument("--sample", action="store_true", help="adds the TEMPLATE watermark")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    out = a.out or os.path.join(a.folder, f"guide-{a.style}.pdf")
    build(a.folder, a.style, a.copy, a.buyer, a.sample, out)
