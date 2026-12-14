# -*- coding: utf-8 -*-
"""
tex2preprints_docx.py  --  LaTeX (.tex + .aux [+ .pdf]) -> Word (.docx) estilo preprints.org
=========================================================================================

Autor del flujo: Ibar Federico Anderson.  Script: generado con Claude (Anthropic).

Que hace
--------
1. PRE-PROCESA una copia del .tex (nunca toca el original):
   - numera secciones, teoremas/lemas/..., ecuaciones, tablas y figuras igual que LaTeX
     (contadores de \\newtheorem, \\numberwithin, \\appendix, \\part, \\tag, \\notag ...);
   - usa el .aux como fuente autoritativa (\\newlabel, \\bibcite) cuando existe;
   - resuelve \\ref, \\eqref, \\autoref, \\cref, \\pageref  ->  "4.1", "(2)", ...;
   - resuelve \\cite{a,b}  ->  "[1, 2]" (pandoc los BORRA si no se hace esto);
   - convierte thebibliography (o el .bbl) en parrafos separados;
   - quita \\notag, \\label, \\tag de las formulas (pandoc falla con ellos);
   - deja "marcas" invisibles para reconocer cada elemento despues.
2. Ejecuta PANDOC con la plantilla de estilos (v15.docx) como --reference-doc.
3. POST-PROCESA el .docx:
   - bloque inicial: titulo, autor, afiliacion, email, Abstract, Keywords, MSC 2020;
   - titulos "1  Introduction", "1.1  Objects", "Part I. ...", apendices "A", ...;
   - ecuaciones numeradas en tabla invisible de 3 columnas con (N) a la derecha;
     ecuaciones no numeradas centradas;
   - "Theorem 4.1 (Nombre)." con numeracion correcta;
   - "Table 1:" en negrita en los epigrafes;
   - referencias "[1] Autor..." una por parrafo con sangria francesa;
   - quita hipervinculos (salvo el mailto del email) y el color azul;
   - tablas con bordes finos y anchos proporcionales;
   - fuente Cambria Math en todo el texto (como v15.docx).
4. Escribe un INFORME (.report.txt) con todo lo corregido y lo que no pudo resolver.
   Si se da el .pdf (y esta instalado pypdf), verifica la numeracion contra el PDF real.

Uso
---
  GUI (Kivy):  python tex2preprints_docx.py
  Consola:     python tex2preprints_docx.py --tex v16.tex --aux v16.aux --pdf v16.pdf \
                   --template v15.docx --out v16.docx

Requisitos
----------
  pandoc instalado y en el PATH (https://pandoc.org)
  pip install lxml kivy pypdf        (pypdf es opcional; kivy solo para la ventana)
"""

import argparse
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import zipfile

from lxml import etree

# =====================================================================================
#  CONFIGURACION DE ESTILO  (todo lo "visual" se ajusta aqui)
# =====================================================================================
FONT = "Cambria Math"           # fuente aplicada a todo el texto (v15.docx usa Cambria Math)
TITLE_SIZE_PT = 20              # titulo del paper
AUTHOR_SIZE_PT = 16             # autor / afiliacion / email
ABSTRACT_HEAD_SIZE_PT = 16      # palabra "Abstract"
TITLE_ADD_PERIOD = False        # v15 tenia un punto final en el titulo; preprints no lo usa
KEYWORDS_ADD_PERIOD = True      # "Keywords: a; b; c."
MSC_LABEL = "MSC 2020:"
# Estilo de Word (por NOMBRE interno) para cada nivel de titulo -- igual que v15.docx
HEADING_STYLE = {
    "part": "heading 1",
    "section": "heading 3",
    "subsection": "heading 4",
    "subsubsection": "heading 5",
}
PART_NUMBERING = "roman"        # "roman" -> Part I. ; "arabic" -> Part 1.
REFERENCES_TITLE = "References"
BIB_FORMAT = "[{n}] "           # "[{n}] " (v15 / IEEE)  o  "{n}. " (preprints.org)
BIB_INDENT_TWIPS = 567          # sangria francesa de cada referencia (1 cm)
QED_SYMBOL = ""                 # v15 no lleva simbolo; pon "■" si lo quieres
EQ_SPACING_TWIPS = 120          # espacio antes/despues de cada ecuacion
EQ_SIDE_COL_TWIPS = 560         # ancho de las columnas laterales de la tabla de ecuacion
EQ_EMPTY_PARA_AROUND = True     # parrafo vacio antes/despues de la tabla (como v15)
TABLE_HEADER_BOLD = False       # v15 no pone la primera fila en negrita
KEEP_EMAIL_LINK = True          # unico hipervinculo conservado
PANDOC = "pandoc"               # ruta a pandoc si no esta en el PATH

CONFIG_FILE = os.path.join(os.path.expanduser("~"), ".tex2preprints_docx.json")

# =====================================================================================
#  NAMESPACES / utilidades XML
# =====================================================================================
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
W = "{%s}" % NS["w"]
M = "{%s}" % NS["m"]
R = "{%s}" % NS["r"]
PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
HYPERLINK_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"

MARK_RE = re.compile(r"ZQX([A-Z]+)(\d+)QZX")

RPR_ORDER = ["rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps", "strike",
             "dstrike", "outline", "shadow", "emboss", "imprint", "noProof", "snapToGrid",
             "vanish", "webHidden", "color", "spacing", "w", "kern", "position", "sz", "szCs",
             "highlight", "u", "effect", "bdr", "shd", "fitText", "vertAlign", "rtl", "cs",
             "em", "lang", "eastAsianLayout", "specVanish", "oMath"]
PPR_ORDER = ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl",
             "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens",
             "kinsoku", "wordWrap", "overflowPunct", "topLinePunct", "autoSpaceDE",
             "autoSpaceDN", "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind",
             "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc", "textDirection",
             "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr",
             "sectPr", "pPrChange"]


def _sort_children(el, order):
    def key(c):
        name = etree.QName(c).localname
        return order.index(name) if name in order else len(order)
    kids = list(el)
    kids.sort(key=key)
    for k in kids:
        el.remove(k)
    for k in kids:
        el.append(k)


def get_or_make(parent, tag, first=False):
    el = parent.find(tag)
    if el is None:
        el = etree.Element(tag)
        if first:
            parent.insert(0, el)
        else:
            parent.append(el)
    return el


def set_rpr(run, bold=None, italic=None, size=None, font=True, rstyle=None):
    rpr = run.find(W + "rPr")
    if rpr is None:
        rpr = etree.Element(W + "rPr")
        run.insert(0, rpr)
    if font and FONT:
        rf = rpr.find(W + "rFonts")
        if rf is None:
            rf = etree.SubElement(rpr, W + "rFonts")
        rf.set(W + "ascii", FONT)
        rf.set(W + "hAnsi", FONT)
    if rstyle is not None:
        rs = rpr.find(W + "rStyle")
        if rs is None:
            rs = etree.SubElement(rpr, W + "rStyle")
        rs.set(W + "val", rstyle)
    for flag, tags in ((bold, ("b", "bCs")), (italic, ("i", "iCs"))):
        if flag is None:
            continue
        for t in tags:
            el = rpr.find(W + t)
            if flag and el is None:
                etree.SubElement(rpr, W + t)
            if not flag and el is not None:
                rpr.remove(el)
    if size is not None:
        for t in ("sz", "szCs"):
            el = rpr.find(W + t)
            if el is None:
                el = etree.SubElement(rpr, W + t)
            el.set(W + "val", str(int(round(size * 2))))
    _sort_children(rpr, RPR_ORDER)
    return rpr


def set_ppr(p, style=None, jc=None, spacing=None, ind=None, remove_style=False,
            para_font=True):
    ppr = p.find(W + "pPr")
    if ppr is None:
        ppr = etree.Element(W + "pPr")
        p.insert(0, ppr)
    if remove_style:
        ps = ppr.find(W + "pStyle")
        if ps is not None:
            ppr.remove(ps)
    if style:
        ps = ppr.find(W + "pStyle")
        if ps is None:
            ps = etree.SubElement(ppr, W + "pStyle")
        ps.set(W + "val", style)
    if jc:
        el = ppr.find(W + "jc")
        if el is None:
            el = etree.SubElement(ppr, W + "jc")
        el.set(W + "val", jc)
    if spacing is not None:
        el = ppr.find(W + "spacing")
        if el is None:
            el = etree.SubElement(ppr, W + "spacing")
        before, after = spacing
        if before is not None:
            el.set(W + "before", str(before))
        if after is not None:
            el.set(W + "after", str(after))
    if ind is not None:
        el = ppr.find(W + "ind")
        if el is None:
            el = etree.SubElement(ppr, W + "ind")
        for k, v in ind.items():
            el.set(W + k, str(v))
    if para_font and FONT:
        rpr = ppr.find(W + "rPr")
        if rpr is None:
            rpr = etree.SubElement(ppr, W + "rPr")
        rf = rpr.find(W + "rFonts")
        if rf is None:
            rf = etree.SubElement(rpr, W + "rFonts")
        rf.set(W + "ascii", FONT)
        rf.set(W + "hAnsi", FONT)
        _sort_children(rpr, RPR_ORDER)
    _sort_children(ppr, PPR_ORDER)
    return ppr


def make_run(text="", bold=False, italic=False, size=None, tab=False, br_before=False,
             rstyle=None):
    r = etree.Element(W + "r")
    set_rpr(r, bold=bold or None, italic=italic or None, size=size, rstyle=rstyle)
    if br_before:
        etree.SubElement(r, W + "br")
    if tab:
        etree.SubElement(r, W + "tab")
    if text:
        t = etree.SubElement(r, W + "t")
        t.text = text
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return r


def make_para(style=None, jc=None, spacing=None):
    p = etree.Element(W + "p")
    set_ppr(p, style=style, jc=jc, spacing=spacing)
    return p


def para_text(p, include_math=False):
    parts = []
    for t in p.iter(W + "t", M + "t") if include_math else p.iter(W + "t"):
        parts.append(t.text or "")
    return "".join(parts)


def pstyle_of(p):
    ps = p.find(W + "pPr/" + W + "pStyle")
    return ps.get(W + "val") if ps is not None else None


def insert_after_ppr(p, elements):
    """Inserta runs al comienzo del parrafo (despues de pPr y de bookmarks iniciales)."""
    idx = 0
    for i, c in enumerate(list(p)):
        ln = etree.QName(c).localname
        if ln in ("pPr", "bookmarkStart", "bookmarkEnd"):
            idx = i + 1
        else:
            break
    for k, e in enumerate(elements):
        p.insert(idx + k, e)


# =====================================================================================
#  UTILIDADES LaTeX
# =====================================================================================
def match_brace(s, i):
    """s[i] == '{'  ->  indice de la '}' que la cierra (o -1)."""
    depth = 0
    j = i
    n = len(s)
    while j < n:
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return j
        j += 1
    return -1


def skip_ws(s, i):
    while i < len(s) and s[i] in " \t\r\n":
        i += 1
    return i


def read_optional(s, i):
    """Si en s[i:] (saltando blancos) hay [..], devuelve (contenido, indice_tras_]). Si no, (None, i)."""
    j = skip_ws(s, i)
    if j < len(s) and s[j] == "[":
        depth = 0
        k = j
        while k < len(s):
            c = s[k]
            if c == "\\":
                k += 2
                continue
            if c == "{":
                b = match_brace(s, k)
                if b < 0:
                    break
                k = b + 1
                continue
            if c == "[":
                depth += 1
            elif c == "]":
                depth -= 1
                if depth == 0:
                    return s[j + 1:k], k + 1
            k += 1
    return None, i


def read_arg(s, i):
    """Lee {..} desde i (saltando blancos). Devuelve (contenido, ini_llave, fin_llave)."""
    j = skip_ws(s, i)
    if j < len(s) and s[j] == "{":
        e = match_brace(s, j)
        if e > 0:
            return s[j + 1:e], j, e
    return None, i, i


def strip_comments(tex):
    out = []
    for line in tex.split("\n"):
        m = re.search(r"(?<!\\)%", line)
        if m:
            line = line[:m.start()]
            out.append((line, True))
        else:
            out.append((line, False))
    res = []
    for line, had_comment in out:
        res.append(line)
    # Las lineas que eran solo comentario quedan vacias pero NO deben partir un parrafo:
    text = "\n".join(res)
    return text


def inline_inputs(tex, base_dir, report, depth=0):
    if depth > 8:
        return tex

    def repl(m):
        name = m.group(2).strip()
        cands = [name, name + ".tex"]
        for c in cands:
            path = os.path.join(base_dir, c)
            if os.path.isfile(path):
                report.append("  \\%s{%s} incorporado al documento." % (m.group(1), name))
                sub = read_text(path)
                return inline_inputs(strip_comments(sub), base_dir, report, depth + 1)
        report.append("  AVISO: no se encontro el archivo de \\%s{%s}." % (m.group(1), name))
        return ""

    return re.sub(r"\\(input|include)\s*\{([^}]*)\}", repl, tex)


def read_text(path):
    with open(path, "rb") as f:
        data = f.read()
    for enc in ("utf-8", "latin-1"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def roman(n):
    vals = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
            (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = ""
    for v, s in vals:
        while n >= v:
            out += s
            n -= v
    return out


def alph(n):
    s = ""
    while n > 0:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


# =====================================================================================
#  LECTURA DEL .aux
# =====================================================================================
def parse_aux(path, report):
    labels, bibcite = {}, {}
    if not path or not os.path.isfile(path):
        return labels, bibcite
    s = read_text(path)
    for m in re.finditer(r"\\newlabel\{([^}]*)\}\{", s):
        key = m.group(1)
        start = m.end() - 1
        end = match_brace(s, start)
        if end < 0:
            continue
        inner = s[start + 1:end]
        num, a, b = read_arg(inner, 0)
        page, _, _ = read_arg(inner, b + 1)
        if num is None:
            continue
        num = re.sub(r"\\relax\s*|\\ignorespaces\s*", "", num).strip()
        num = re.sub(r"\\[a-zA-Z]+\s*\{([^}]*)\}", r"\1", num).strip()
        labels[key] = (num, (page or "").strip())
    for m in re.finditer(r"\\bibcite\{([^}]*)\}\{([^}]*)\}", s):
        bibcite[m.group(1)] = m.group(2).strip()
    report.append("  .aux: %d etiquetas (\\newlabel), %d citas (\\bibcite)."
                  % (len(labels), len(bibcite)))
    return labels, bibcite


# =====================================================================================
#  PRE-PROCESADO DEL .tex
# =====================================================================================
MATH_NUMBERED_MULTI = {"align", "gather", "flalign", "alignat", "eqnarray", "xalignat"}
MATH_NUMBERED_SINGLE = {"equation", "multline"}
MATH_ENVS = set()
for _e in MATH_NUMBERED_MULTI | MATH_NUMBERED_SINGLE | {"displaymath"}:
    MATH_ENVS.add(_e)
    MATH_ENVS.add(_e + "*")
MATH_ENVS.add("math")


class TexInfo:
    def __init__(self):
        self.markers = {}          # id -> dict(kind=..., ...)
        self.next_id = 1
        self.label_num = {}        # label -> numero (texto) simulado
        self.label_kind = {}       # label -> (tipo, nombre)
        self.label_marker = {}     # label -> (marker id, indice de linea o None)
        self.theorem_names = {}    # env -> nombre visible
        self.front = {}            # titulo, autores, keywords, msc
        self.bib_count = 0
        self.has_abstract = False

    def new_marker(self, **kw):
        i = self.next_id
        self.next_id += 1
        self.markers[i] = kw
        return i


def mk(kind, i):
    return "ZQX%s%dQZX" % (kind, i)


def split_top_lines(content):
    """Divide el contenido de align/gather en lineas por \\\\ de nivel superior."""
    lines, cur = [], []
    i, depth, envdepth = 0, 0, 0
    n = len(content)
    while i < n:
        if content.startswith("\\begin{", i):
            envdepth += 1
        elif content.startswith("\\end{", i):
            envdepth -= 1
        c = content[i]
        if c == "\\" and i + 1 < n and content[i + 1] == "\\" and depth == 0 and envdepth == 0:
            j = i + 2
            if j < n and content[j] == "*":
                j += 1
            opt, j2 = read_optional(content, j)
            lines.append("".join(cur))
            cur = []
            i = j2 if opt is not None else j
            continue
        if c == "\\" and i + 1 < n:
            cur.append(content[i:i + 2])
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        cur.append(c)
        i += 1
    lines.append("".join(cur))
    return lines


def clean_math_line(line):
    """Quita \\label, \\tag, \\notag; devuelve (texto, labels, tag, tagstar, notag)."""
    labels = re.findall(r"\\label\s*\{([^}]*)\}", line)
    line = re.sub(r"\\label\s*\{[^}]*\}", "", line)
    notag = bool(re.search(r"\\(notag|nonumber)\b", line))
    line = re.sub(r"\\(notag|nonumber)\b", "", line)
    tag, tagstar = None, False
    m = re.search(r"\\tag(\*?)\s*\{", line)
    if m:
        b = match_brace(line, m.end() - 1)
        if b > 0:
            tag = line[m.end():b].strip()
            tagstar = bool(m.group(1))
            line = line[:m.start()] + line[b + 1:]
    return line, labels, tag, tagstar, notag


def preprocess(tex_path, aux_path, report):
    """Devuelve (texto LaTeX pre-procesado, TexInfo)."""
    info = TexInfo()
    base_dir = os.path.dirname(os.path.abspath(tex_path))
    tex = strip_comments(read_text(tex_path))
    tex = inline_inputs(tex, base_dir, report)

    if "\\begin{document}" not in tex:
        raise RuntimeError("El .tex no contiene \\begin{document}.")
    if "\\end{document}" not in tex:
        report.append("  AVISO: el .tex no tiene \\end{document} (archivo incompleto); "
                      "se agrega para poder convertirlo.")
        tex += "\n\\end{document}\n"
    tex = tex[:tex.index("\\end{document}") + len("\\end{document}")]

    aux_labels, aux_bib = parse_aux(aux_path, report)

    # ---------- \newtheorem y \numberwithin -------------------------------------------
    counters_within = {"equation": None, "table": None, "figure": None}
    env_counter = {}
    for m in re.finditer(r"\\newtheorem(\*?)\s*\{([^}]+)\}\s*(?:\[([^\]]+)\])?\s*\{([^}]+)\}"
                         r"\s*(?:\[([^\]]+)\])?", tex):
        star, env, shared, name, within = m.groups()
        env, name = env.strip(), name.strip()
        info.theorem_names[env] = name
        if star:
            env_counter[env] = None
        elif shared:
            env_counter[env] = shared.strip()
        else:
            env_counter[env] = env
            counters_within[env] = within.strip() if within else None
    for env, cnt in env_counter.items():
        if cnt is not None and cnt not in counters_within:
            counters_within[cnt] = None
    for m in re.finditer(r"\\numberwithin\s*\{([^}]+)\}\s*\{([^}]+)\}", tex):
        counters_within[m.group(1).strip()] = m.group(2).strip()
    report.append("  Entornos tipo teorema: %s" % ", ".join(
        "%s=%s" % (e, info.theorem_names[e]) for e in info.theorem_names) or "  ninguno")

    pre_end = tex.index("\\begin{document}") + len("\\begin{document}")
    preamble, body = tex[:pre_end], tex[pre_end:]

    # ---------- front matter -----------------------------------------------------------
    body, preamble = extract_front_matter(preamble, body, info, report)

    # ---------- bibliografia ---------------------------------------------------------
    body, bib_keys = convert_bibliography(body, tex_path, aux_path, aux_bib, info, report)

    # ---------- numeracion (secciones, teoremas, ecuaciones, tablas) ------------------
    body = number_structure(body, info, env_counter, counters_within, report)
    # pandoc no conoce \Bigl / \Bigr (si \Big): se normalizan para que la formula se convierta
    body = re.sub(r"\\Big[lr](?![A-Za-z])", lambda _m: "\\Big", body)

    # ---------- sincronizar con el .aux ------------------------------------------------
    mism = 0
    for lab, num in list(info.label_num.items()):
        if lab in aux_labels:
            auxn = aux_labels[lab][0]
            if auxn and auxn != num:
                mism += 1
                if mism <= 15:
                    report.append("  .aux corrige \\label{%s}: simulado %s -> real %s"
                                  % (lab, num, auxn))
                info.label_num[lab] = auxn
                mid, line = info.label_marker.get(lab, (None, None))
                if mid is not None:
                    mk_ = info.markers[mid]
                    if mk_["kind"] == "EQ":
                        mk_["num"] = auxn
                    else:
                        mk_["num"] = auxn
    if aux_labels:
        report.append("  Diferencias numeracion simulada vs .aux: %d" % mism)
    for lab, (num, page) in aux_labels.items():
        info.label_num.setdefault(lab, num)

    # ---------- referencias cruzadas y citas ------------------------------------------
    body = resolve_refs(body, info, aux_labels, report)
    body = resolve_cites(body, bib_keys, report)

    # ---------- limpiezas varias -------------------------------------------------------
    body = re.sub(r"\\label\s*\{[^}]*\}", "", body)
    body = re.sub(r"\\(maketitle|tableofcontents|listoftables|listoffigures)\b", "", body)
    preamble = re.sub(r"\\(hypersetup)\s*\{[^}]*\}", "", preamble)
    return preamble + body, info


def latex_snippets_to_text(snippets):
    """Convierte fragmentos LaTeX cortos a texto plano usando pandoc (acentos, \\\\ ...)."""
    if not snippets:
        return []
    sep = "\n\nZQXSEP0QZX\n\n"
    src = "\\documentclass{article}\\begin{document}\n" + sep.join(
        s.replace("\\\\", "\n\nZQXBR0QZX\n\n") for s in snippets) + "\n\\end{document}"
    try:
        out = subprocess.run([PANDOC, "-f", "latex", "-t", "plain", "--wrap=none"],
                             input=src.encode("utf-8"), capture_output=True, timeout=60)
        txt = out.stdout.decode("utf-8")
    except Exception:
        txt = sep.join(snippets)
    parts = [p.strip() for p in txt.split("ZQXSEP0QZX")]
    res = []
    for p in parts:
        lines = [re.sub(r"\s+", " ", x).strip() for x in p.split("ZQXBR0QZX")]
        res.append([x for x in lines if x])
    while len(res) < len(snippets):
        res.append([])
    return res


FRONT_CMDS = ("author", "address", "curraddr", "email", "urladdr", "thanks", "keywords",
              "subjclass", "date", "dedicatory", "translator")


def extract_front_matter(preamble, body, info, report):
    events = []   # (cmd, opt, arg)
    full = preamble + "\x00" + body
    out = []
    i = 0
    pat = re.compile(r"\\(%s)\b" % "|".join(FRONT_CMDS))
    while True:
        m = pat.search(full, i)
        if not m:
            out.append(full[i:])
            break
        cmd = m.group(1)
        opt, j = read_optional(full, m.end())
        arg, a, b = read_arg(full, j)
        if arg is None:
            out.append(full[i:m.end()])
            i = m.end()
            continue
        events.append((cmd, opt, arg))
        out.append(full[i:m.start()])
        if cmd == "author":   # pandoc necesita algo de autor; lo dejamos (luego se reemplaza)
            out.append("\\author{%s}" % re.sub(r"\\thanks\s*\{[^}]*\}", "", arg))
        i = b + 1
    full = "".join(out)
    preamble, body = full.split("\x00", 1)

    # titulo
    tm = re.search(r"\\title\s*(?:\[[^\]]*\])?\s*\{", preamble + body)
    # Agrupar autores (amsart: \author seguido de \address/\email ; article: \author{A \\ afil \\ mail \and B})
    authors = []
    keywords, msc = None, None
    for cmd, opt, arg in events:
        if cmd == "author":
            for chunk in re.split(r"\\and\b", arg):
                authors.append({"name": chunk, "address": [], "email": []})
        elif cmd in ("address", "curraddr") and authors:
            authors[-1]["address"].append(arg)
        elif cmd == "email" and authors:
            authors[-1]["email"].append(arg)
        elif cmd == "keywords":
            keywords = arg
        elif cmd == "subjclass":
            msc = (opt, arg)
    # convertir a texto
    snippets = []
    for a in authors:
        snippets.append(a["name"])
        snippets.extend(a["address"])
    if keywords:
        snippets.append(keywords)
    if msc:
        snippets.append(msc[1])
    conv = latex_snippets_to_text(snippets)
    k = 0
    final_authors = []
    for a in authors:
        lines = conv[k]
        k += 1
        name = lines[0] if lines else ""
        addr = []
        emails = [e.strip() for e in a["email"]]
        for extra in lines[1:]:          # estilo article: lineas extra del \author
            if "@" in extra and " " not in extra.strip():
                emails.append(extra.strip())
            else:
                addr.append(extra)
        for _ in a["address"]:
            addr.extend(conv[k])
            k += 1
        final_authors.append({"name": name, "address": addr, "email": emails})
    kw_text = None
    if keywords:
        kw_text = " ".join(conv[k])
        k += 1
    msc_text = None
    if msc:
        msc_text = " ".join(conv[k])
        k += 1
    info.front = {"authors": final_authors, "keywords": kw_text, "msc": msc_text}
    info.has_abstract = "\\begin{abstract}" in body
    report.append("  Front matter: %d autor(es); keywords: %s; MSC: %s"
                  % (len(final_authors), "si" if kw_text else "NO", "si" if msc_text else "NO"))
    return body, preamble


def convert_bibliography(body, tex_path, aux_path, aux_bib, info, report):
    env_re = re.compile(r"\\begin\{thebibliography\}\s*\{[^}]*\}(.*?)\\end\{thebibliography\}",
                        re.S)
    m = env_re.search(body)
    content, span = None, None
    if m:
        content, span = m.group(1), m.span()
    else:
        bm = re.search(r"\\bibliography\s*\{[^}]*\}", body)
        if bm:
            stems = [os.path.splitext(tex_path)[0]]
            if aux_path:
                stems.append(os.path.splitext(aux_path)[0])
            for st in stems:
                if os.path.isfile(st + ".bbl"):
                    bbl = strip_comments(read_text(st + ".bbl"))
                    mm = env_re.search(bbl)
                    if mm:
                        content, span = mm.group(1), bm.span()
                        report.append("  Bibliografia tomada de %s" % (st + ".bbl"))
                        break
            if content is None:
                report.append("  AVISO: \\bibliography{} sin archivo .bbl junto al .tex: "
                              "las referencias NO se pueden generar. Compila con BibTeX "
                              "y deja el .bbl en la misma carpeta.")
        body = re.sub(r"\\bibliographystyle\s*\{[^}]*\}", "", body)
    keys = {}
    if content is None:
        return body, dict((k, v) for k, v in aux_bib.items())
    items = re.split(r"\\bibitem", content)[1:]
    parts = []
    hid = info.new_marker(kind="H", level="section", num="", title=REFERENCES_TITLE)
    parts.append("\n\n\\section*{%s %s}\n\n" % (mk("H", hid), REFERENCES_TITLE))
    for n, it in enumerate(items, 1):
        opt, j = read_optional(it, 0)
        key, a, b = read_arg(it, j)
        text = it[b + 1:] if key is not None else it
        key = (key or "").strip()
        num = aux_bib.get(key, str(n))
        keys[key] = num
        text = re.sub(r"\\newblock\b", " ", text).strip()
        bid = info.new_marker(kind="BI", num=num)
        parts.append("%s %s\n\n" % (mk("BI", bid), text))
    info.bib_count = len(items)
    body = body[:span[0]] + "".join(parts) + body[span[1]:]
    report.append("  Bibliografia: %d referencias." % len(items))
    return body, keys


def number_structure(body, info, env_counter, counters_within, report):
    cnt = {"part": 0, "section": 0, "subsection": 0, "subsubsection": 0}
    for c in counters_within:
        cnt[c] = 0
    state = {"appendix": False}

    def disp(c):
        if c == "part":
            return roman(cnt["part"]) if PART_NUMBERING == "roman" else str(cnt["part"])
        if c == "section":
            return alph(cnt["section"]) if state["appendix"] else str(cnt["section"])
        if c == "subsection":
            return "%s.%d" % (disp("section"), cnt["subsection"])
        if c == "subsubsection":
            return "%s.%d" % (disp("subsection"), cnt["subsubsection"])
        w = counters_within.get(c)
        if w:
            return "%s.%d" % (disp(w), cnt[c])
        return str(cnt[c])

    def step(c):
        cnt[c] = cnt.get(c, 0) + 1
        chain = {"section": ["subsection"], "subsection": ["subsubsection"]}
        for child in chain.get(c, []):
            cnt[child] = 0
            step_reset(child)
        step_reset(c)

    def step_reset(c):
        for other, w in counters_within.items():
            if w == c:
                cnt[other] = 0

    edits = []           # (start, end, text)
    float_stack = []
    label_target = [None]   # (number, kind, name, marker id)
    pat = re.compile(r"\\(part|section|subsection|subsubsection)\b(\*?)"
                     r"|\\appendix\b"
                     r"|\\begin\s*\{([^}]+)\}"
                     r"|\\end\s*\{([^}]+)\}"
                     r"|(?<!\\)\\\["
                     r"|(?<!\\)(\$\$)"          # grupo 5 (sin uso): mantiene label=6, verb=7
                     r"|\\label\s*\{([^}]*)\}"
                     r"|\\caption\b"
                     r"|\\verb\*?(\S).*?\7", re.S)
    pos = 0
    n_eq = n_th = n_h = n_cap = 0
    while True:
        m = pat.search(body, pos)
        if not m:
            break
        tok = m.group(0)
        pos = m.end()
        if tok.startswith("\\verb"):
            continue
        if m.group(1):                                    # ---------- titulos
            level, star = m.group(1), m.group(2)
            opt, j = read_optional(body, m.end())
            arg, a, b = read_arg(body, j)
            if arg is None:
                continue
            if star:
                num = ""
            else:
                step(level)
                num = disp(level)
            hid = info.new_marker(kind="H", level=level, num=num)
            edits.append((a + 1, a + 1, mk("H", hid) + " "))
            if not star:
                label_target[0] = (num, "section", level.capitalize(), hid)
            n_h += 1
            pos = b + 1
            continue
        if tok.startswith("\\appendix"):
            state["appendix"] = True
            cnt["section"] = 0
            continue
        if m.group(3):                                    # ---------- \begin{env}
            env = m.group(3).strip()
            if env in MATH_ENVS:
                end_tok = "\\end{%s}" % env
                e = body.find(end_tok, m.end())
                if e < 0:
                    continue
                start_content = m.end()
                if env.startswith("alignat") or env.startswith("xalignat"):
                    _, a, b = read_arg(body, start_content)
                    if _ is not None:
                        start_content = b + 1
                content = body[start_content:e]
                new = process_math_block(env, content, info, cnt, disp, step, label_target)
                n_eq += 1
                edits.append((start_content, e, new))
                pos = e + len(end_tok)
                continue
            if env in env_counter:
                c = env_counter[env]
                opt, j = read_optional(body, m.end())
                if c is None:
                    num = ""
                else:
                    step(c)
                    num = disp(c)
                tid = info.new_marker(kind="TH", env=env, name=info.theorem_names[env], num=num)
                edits.append((j, j, mk("TH", tid) + " "))
                if c is not None:
                    label_target[0] = (num, "theorem", info.theorem_names[env], tid)
                n_th += 1
                pos = j
                continue
            base = env.rstrip("*")
            if base in ("table", "figure"):
                float_stack.append(base)
            continue
        if m.group(4):                                    # ---------- \end{env}
            base = m.group(4).strip().rstrip("*")
            if base in ("table", "figure") and float_stack:
                float_stack.pop()
            continue
        if tok in ("\\[", "$$"):                          # ---------- display sin entorno
            close = "\\]" if tok == "\\[" else "$$"
            e = body.find(close, m.end())
            if e < 0:
                continue
            content = body[m.end():e]
            has_label = re.search(r"\\label\s*\{", content) is not None
            new = process_math_block("equation" if has_label else "equation*", content, info,
                                     cnt, disp, step, label_target)
            edits.append((m.end(), e, new))
            n_eq += 1
            pos = e + len(close)
            continue
        if m.group(6) is not None:                        # ---------- \label fuera de math
            lab = m.group(6).strip()
            if label_target[0] is not None:
                num, kind, name, mid = label_target[0]
                info.label_num[lab] = num
                info.label_kind[lab] = (kind, name)
                info.label_marker[lab] = (mid, None)
            continue
        if tok.startswith("\\caption"):                   # ---------- epigrafes
            opt, j = read_optional(body, m.end())
            arg, a, b = read_arg(body, j)
            if arg is None:
                continue
            kind = float_stack[-1] if float_stack else "table"
            step(kind)
            num = disp(kind)
            cid = info.new_marker(kind="CA", float=kind, num=num)
            edits.append((a + 1, a + 1, mk("CA", cid) + " "))
            label_target[0] = (num, kind, kind.capitalize(), cid)
            n_cap += 1
            pos = a + 1
            continue

    for s, e, t in sorted(edits, key=lambda x: x[0], reverse=True):
        body = body[:s] + t + body[e:]
    report.append("  Estructura: %d titulos, %d teoremas/lemas/..., %d bloques de formulas, "
                  "%d epigrafes." % (n_h, n_th, n_eq, n_cap))
    return body


def process_math_block(env, content, info, cnt, disp, step, label_target):
    base = env.rstrip("*")
    starred = env.endswith("*") or base in ("displaymath", "math")
    if base in MATH_NUMBERED_MULTI:
        lines = split_top_lines(content)
        out_lines = []
        for li, line in enumerate(lines):
            text, labels, tag, tagstar, notag = clean_math_line(line)
            if not text.strip() and li == len(lines) - 1 and li > 0:
                continue
            num = None
            if tag is not None:
                num = tag if tagstar else "(%s)" % tag
                bare = tag
            elif not starred and not notag:
                step("equation")
                bare = disp("equation")
                num = "(%s)" % bare
            if num is not None:
                eid = info.new_marker(kind="EQ", num=num)
                text = text.rstrip() + " \\text{%s}" % mk("EQ", eid)
                for lab in labels:
                    info.label_num[lab] = bare
                    info.label_kind[lab] = ("equation", "Equation")
                    info.label_marker[lab] = (eid, li)
            out_lines.append(text)
        return " \\\\\n".join(out_lines)
    # bloque de un solo numero
    text, labels, tag, tagstar, notag = clean_math_line(content)
    # en multline/split puede haber \notag por linea; se quita igual
    text = re.sub(r"\\(notag|nonumber)\b", "", text)
    num = None
    if tag is not None:
        num = tag if tagstar else "(%s)" % tag
        bare = tag
    elif not starred and not notag:
        step("equation")
        bare = disp("equation")
        num = "(%s)" % bare
    if num is not None:
        eid = info.new_marker(kind="EQ", num=num)
        text = text.rstrip() + " \\text{%s}" % mk("EQ", eid)
        for lab in labels:
            info.label_num[lab] = bare
            info.label_kind[lab] = ("equation", "Equation")
            info.label_marker[lab] = (eid, None)
    return text


def resolve_refs(body, info, aux_labels, report):
    missing = []

    def num_of(k):
        k = k.strip()
        if k in aux_labels and aux_labels[k][0]:
            return aux_labels[k][0]
        return info.label_num.get(k)

    def kindname(k):
        kind, name = info.label_kind.get(k.strip(), ("", ""))
        return name

    def repl(m):
        cmd, keys = m.group(1), m.group(2)
        outs = []
        for k in keys.split(","):
            k = k.strip()
            if cmd == "pageref":
                p = aux_labels.get(k, (None, None))[1]
                if not p:
                    missing.append(k)
                    p = "??"
                outs.append(p)
                continue
            n = num_of(k)
            if n is None:
                missing.append(k)
                n = "??"
            kind = info.label_kind.get(k, ("", ""))[0]
            if cmd == "eqref":
                outs.append("(%s)" % n)
            elif cmd in ("autoref", "cref", "Cref"):
                name = kindname(k)
                if kind == "equation":
                    outs.append("(%s)" % n)
                elif name:
                    nm = name if cmd != "cref" or kind != "theorem" else name.lower()
                    outs.append("%s %s" % (name, n))
                else:
                    outs.append(n)
            else:
                outs.append(n)
        return ", ".join(outs)

    body = re.sub(r"\\(eqref|ref|autoref|cref|Cref|pageref)\*?\s*\{([^}]*)\}", repl, body)
    if missing:
        report.append("  AVISO: %d referencias sin etiqueta conocida (quedan como ??): %s"
                      % (len(missing), ", ".join(sorted(set(missing))[:20])))
    return body


def resolve_cites(body, bib_keys, report):
    missing = []
    cmds = r"cite|citep|citet|citealt|citealp|parencite|textcite|autocite|Cite|citeauthor"

    def repl(m):
        o1, o2, keys = m.group(2), m.group(3), m.group(4)
        post = o2 if o2 is not None else o1
        nums = []
        for k in keys.split(","):
            k = k.strip()
            if not k:
                continue
            if k in bib_keys:
                nums.append(bib_keys[k])
            else:
                missing.append(k)
                nums.append("?")
        txt = ", ".join(nums)
        if post:
            post = post.strip()[1:-1].strip()
            if post:
                txt += ", " + post
        return "[%s]" % txt

    body = re.sub(r"\\(%s)\*?\s*(\[[^\]]*\])?\s*(\[[^\]]*\])?\s*\{([^}]*)\}" % cmds, repl, body)
    body = re.sub(r"\\nocite\s*\{[^}]*\}", "", body)
    if missing:
        report.append("  AVISO: %d citas sin \\bibitem (quedan como [?]): %s"
                      % (len(missing), ", ".join(sorted(set(missing))[:20])))
    return body


# =====================================================================================
#  PANDOC
# =====================================================================================
def run_pandoc(pre_tex, tex_path, template, out_docx, report):
    base_dir = os.path.dirname(os.path.abspath(tex_path))
    fd, tmp_tex = tempfile.mkstemp(prefix="_tmp_preprints_", suffix=".tex", dir=base_dir)
    os.close(fd)
    with open(tmp_tex, "w", encoding="utf-8") as f:
        f.write(pre_tex)
    cmd = [PANDOC, os.path.basename(tmp_tex), "-f", "latex", "-t", "docx",
           "--resource-path=" + base_dir, "-o", out_docx]
    if template:
        cmd += ["--reference-doc=" + os.path.abspath(template)]
    try:
        res = subprocess.run(cmd, cwd=base_dir, capture_output=True, timeout=900)
    except FileNotFoundError:
        raise RuntimeError("No se encontro pandoc. Instalalo desde https://pandoc.org "
                           "o corrige la variable PANDOC al inicio del script.")
    finally:
        try:
            os.remove(tmp_tex)
        except OSError:
            pass
    err = res.stderr.decode("utf-8", errors="replace").strip()
    if res.returncode != 0:
        raise RuntimeError("pandoc fallo:\n" + err)
    if err:
        warns = [l for l in err.splitlines() if l.startswith("[WARNING]")]
        report.append("  pandoc emitio %d avisos:" % len(warns))
        for l in err.splitlines()[:60]:
            report.append("    " + l)


# =====================================================================================
#  POST-PROCESADO DEL .docx
# =====================================================================================
class Docx:
    def __init__(self, path):
        self.path = path
        with zipfile.ZipFile(path) as z:
            self.files = {n: z.read(n) for n in z.namelist()}
        self.doc = etree.fromstring(self.files["word/document.xml"])
        self.styles = etree.fromstring(self.files["word/styles.xml"])
        self.rels = etree.fromstring(self.files["word/_rels/document.xml.rels"])
        self.style_by_name = {}
        for st in self.styles.findall(W + "style"):
            nm = st.find(W + "name")
            if nm is not None:
                self.style_by_name[nm.get(W + "val").lower()] = st.get(W + "styleId")
        self.body = self.doc.find(W + "body")

    def sid(self, name, fallback=None):
        return self.style_by_name.get(name.lower(), fallback)

    def rel_target(self, rid):
        for r in self.rels:
            if r.get("Id") == rid:
                return r.get("Target")
        return None

    def add_hyperlink_rel(self, target):
        ids = {r.get("Id") for r in self.rels}
        n = 1
        while "rId%d" % n in ids:
            n += 1
        rid = "rId%d" % n
        el = etree.SubElement(self.rels, "{%s}Relationship" % PKG_REL)
        el.set("Id", rid)
        el.set("Type", HYPERLINK_TYPE)
        el.set("Target", target)
        el.set("TargetMode", "External")
        return rid

    def text_width(self):
        sp = self.body.find(W + "sectPr")
        try:
            w = int(sp.find(W + "pgSz").get(W + "w"))
            mar = sp.find(W + "pgMar")
            return w - int(mar.get(W + "left")) - int(mar.get(W + "right"))
        except Exception:
            return 8838

    def save(self, out):
        self.files["word/document.xml"] = etree.tostring(self.doc, xml_declaration=True,
                                                         encoding="UTF-8", standalone=True)
        self.files["word/_rels/document.xml.rels"] = etree.tostring(
            self.rels, xml_declaration=True, encoding="UTF-8", standalone=True)
        tmp = out + ".tmp"
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
            if "[Content_Types].xml" in self.files:
                z.writestr("[Content_Types].xml", self.files["[Content_Types].xml"])
            for n, data in self.files.items():
                if n != "[Content_Types].xml":
                    z.writestr(n, data)
        if os.path.exists(out):
            os.remove(out)
        os.replace(tmp, out)


def take_markers(p, kinds):
    """Busca y elimina marcas en el parrafo. Devuelve lista de (kind, id)."""
    found = []
    for t in list(p.iter(W + "t", M + "t")):
        txt = t.text or ""
        if "ZQX" not in txt:
            continue
        hits = [(mm.group(1), int(mm.group(2))) for mm in MARK_RE.finditer(txt)
                if mm.group(1) in kinds]
        if not hits:
            continue
        found.extend(hits)
        new = MARK_RE.sub(lambda mm: "" if mm.group(1) in kinds else mm.group(0), txt)
        run = t.getparent()
        if new.strip() == "" and etree.QName(t).localname == "t":
            # quitar el run vacio y el espacio que lo seguia
            nxt = run.getnext()
            parent = run.getparent()
            others = [c for c in run if etree.QName(c).localname not in ("rPr", "t")]
            if not others:
                parent.remove(run)
            else:
                run.remove(t)
            if etree.QName(run).localname == "r" and nxt is not None and \
                    etree.QName(nxt).localname == "r":
                nt = nxt.find(W + "t")
                if nt is not None and nt.text is not None:
                    if nt.text.strip() == "":
                        parent.remove(nxt)
                    else:
                        nt.text = nt.text.lstrip()
        else:
            t.text = new.lstrip() if new.startswith(" ") else new
            if etree.QName(t).localname == "t" and t.text == "":
                pass
    return found



def _plain_text_run(r):
    """True si el run solo contiene rPr + un <w:t> (sin tabs, saltos ni imagenes)."""
    if r.tag != W + "r":
        return False
    kids = [c for c in r if c.tag != W + "rPr"]
    return len(kids) == 1 and kids[0].tag == W + "t"


def _same_rpr(a, b):
    ra, rb = a.find(W + "rPr"), b.find(W + "rPr")
    if ra is None or rb is None:
        return ra is None and rb is None
    return etree.tostring(ra, method="c14n") == etree.tostring(rb, method="c14n")


def merge_space_runs(body):
    """Pandoc deja los espacios que rodean a una formula inline como runs que contienen
    SOLO un espacio. Word los dibuja mal junto a una ecuacion ('Forr', 'realb'). Se
    pegan al run de texto vecino (el anterior; si no hay, el siguiente) con el mismo formato."""
    n = 0
    for p in body.iter(W + "p"):
        for r in list(p):
            if not _plain_text_run(r):
                continue
            t = r.find(W + "t")
            if t.text is None or t.text == "" or t.text.strip() != "":
                continue
            prv, nxt = r.getprevious(), r.getnext()
            if prv is not None and _plain_text_run(prv) and _same_rpr(prv, r):
                pt = prv.find(W + "t")
                pt.text = (pt.text or "") + t.text
                pt.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                p.remove(r); n += 1
            elif nxt is not None and _plain_text_run(nxt) and _same_rpr(nxt, r):
                nt = nxt.find(W + "t")
                nt.text = t.text + (nt.text or "")
                nt.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                p.remove(r); n += 1
    return n

def postprocess(docx_path, out_path, info, report):
    d = Docx(docx_path)
    body = d.body
    S = {
        "body": d.sid("body text"),
        "first": d.sid("first paragraph", d.sid("body text")),
        "biblio": d.sid("bibliography", d.sid("body text")),
        "compact": d.sid("compact", d.sid("body text")),
        "title": d.sid("title"), "author": d.sid("author"), "date": d.sid("date"),
        "abstract": d.sid("abstract"), "abstract_title": d.sid("abstract title"),
        "hyperlink": d.sid("hyperlink"), "secnum": d.sid("section number"),
        "caption": d.sid("table caption"), "imgcap": d.sid("image caption"),
    }
    stats = {k: 0 for k in ("H", "TH", "EQ", "EQU", "CA", "BI", "LINK", "QED", "TBL")}

    # ---------------- 1. hipervinculos ---------------------------------------------
    for hl in list(body.iter(W + "hyperlink")):
        rid = hl.get(R + "id")
        target = d.rel_target(rid) if rid else None
        if KEEP_EMAIL_LINK and target and target.startswith("mailto:"):
            continue
        parent = hl.getparent()
        idx = parent.index(hl)
        for c in list(hl):
            parent.insert(idx, c)
            idx += 1
        parent.remove(hl)
        stats["LINK"] += 1
    if S["hyperlink"]:
        for rs in list(body.iter(W + "rStyle")):
            if rs.get(W + "val") == S["hyperlink"]:
                if rs.getparent().getparent().getparent().tag != W + "hyperlink":
                    rs.getparent().remove(rs)
    for col in list(body.iter(W + "color")):
        if col.get(W + "val", "").upper() in ("0563C1", "0000FF"):
            col.getparent().remove(col)

    paras = list(body.iter(W + "p"))

    # ---------------- 2. titulos ---------------------------------------------------
    for p in paras:
        for kind, mid in take_markers(p, ("H",)):
            mkr = info.markers.get(mid)
            if not mkr:
                continue
            level = mkr["level"]
            style = d.sid(HEADING_STYLE.get(level, "heading 3"))
            set_ppr(p, style=style)
            num = mkr.get("num", "")
            if level == "part":
                # "Part I. Titulo" en un solo run
                first_t = next(p.iter(W + "t"), None)
                prefix = ("Part %s. " % num) if num else ""
                insert_after_ppr(p, [make_run(prefix)] if prefix else [])
            elif num:
                insert_after_ppr(p, [make_run(num, rstyle=S["secnum"]), make_run(tab=True)])
            stats["H"] += 1

    # ---------------- 3. teoremas --------------------------------------------------
    for p in paras:
        hits = take_markers(p, ("TH",))
        for kind, mid in hits:
            mkr = info.markers.get(mid)
            if not mkr or not mkr.get("num"):
                continue
            name = mkr["name"]
            ok = False
            for t in p.iter(W + "t"):
                txt = (t.text or "")
                mm = re.match(r"^(\s*)%s(\s+[0-9A-Za-z.]+)?(\s*)$" % re.escape(name), txt)
                if mm:
                    t.text = "%s%s %s%s" % (mm.group(1), name, mkr["num"], mm.group(3))
                    ok = True
                    break
            if ok:
                stats["TH"] += 1
            else:
                report.append("  AVISO: no se encontro la etiqueta '%s' para numerarla %s"
                              % (name, mkr["num"]))

    # ---------------- 4. epigrafes -------------------------------------------------
    for p in paras:
        for kind, mid in take_markers(p, ("CA",)):
            mkr = info.markers[mid]
            label = "Table" if mkr["float"] == "table" else "Figure"
            insert_after_ppr(p, [make_run("%s %s:" % (label, mkr["num"]), bold=True),
                                 make_run(" ")])
            stats["CA"] += 1

    # ---------------- 5. bibliografia ----------------------------------------------
    for p in paras:
        for kind, mid in take_markers(p, ("BI",)):
            mkr = info.markers[mid]
            set_ppr(p, style=S["biblio"],
                    ind={"left": BIB_INDENT_TWIPS, "hanging": BIB_INDENT_TWIPS})
            insert_after_ppr(p, [make_run(BIB_FORMAT.format(n=mkr["num"]))])
            stats["BI"] += 1

    # ---------------- 6. bloque inicial ----------------------------------------------
    build_front_matter(d, info, S, report)

    # ---------------- 7. tablas de datos -------------------------------------------
    tw = d.text_width()
    for tbl in list(body.iter(W + "tbl")):
        format_data_table(tbl, tw, S)
        stats["TBL"] += 1

    # ---------------- 8. ecuaciones --------------------------------------------------
    for omp in list(body.iter(M + "oMathPara")):
        p = omp.getparent()
        if p is None or p.tag != W + "p":
            continue
        in_cell = any(a.tag == W + "tc" for a in p.iterancestors())
        if not in_cell and "".join(t.text or "" for t in p.iter(W + "t")).strip():
            p = split_para_around_display(omp, p)      # ecuacion dentro de un teorema/lema
        hits = take_markers(p, ("EQ",))
        nums = [info.markers[mid]["num"] for k, mid in hits if mid in info.markers]
        other_text = "".join(t.text or "" for t in p.iter(W + "t")).strip()
        jc = omp.find(M + "oMathParaPr/" + M + "jc")
        if jc is None:
            ompp = get_or_make(omp, M + "oMathParaPr", first=True)
            jc = etree.SubElement(ompp, M + "jc")
        jc.set(M + "val", "center")
        if not nums:
            if not other_text and not in_cell:
                set_ppr(p, remove_style=True, spacing=(EQ_SPACING_TWIPS, EQ_SPACING_TWIPS))
            stats["EQU"] += 1
            continue
        if other_text or in_cell:
            p.append(make_run("  " + " ".join(nums)))
            report.append("  AVISO: ecuacion %s dentro de texto/tabla: numero agregado al "
                          "final del parrafo." % ", ".join(nums))
            stats["EQ"] += len(nums)
            continue
        build_equation_table(p, nums, tw)
        stats["EQ"] += len(nums)

    merge_space_runs(body)          # espacios junto a formulas inline

    # ---------------- 9. QED y fuentes ---------------------------------------------
    for t in body.iter(W + "t"):
        if t.text and "◻" in t.text:
            if QED_SYMBOL:
                t.text = t.text.replace("◻", QED_SYMBOL)
            else:
                t.text = t.text.replace(" ◻", "").replace("◻", "")
            stats["QED"] += 1
    for r in body.iter(W + "r"):
        set_rpr(r)
    for p in body.iter(W + "p"):
        ppr = p.find(W + "pPr")
        if ppr is None:
            set_ppr(p)
        else:
            set_ppr(p)

    # marcas que hayan quedado sueltas
    left = 0
    for t in body.iter(W + "t", M + "t"):
        if t.text and "ZQX" in t.text:
            t.text = MARK_RE.sub("", t.text)
            left += 1
    if left:
        report.append("  AVISO: %d marcas internas sobrantes eliminadas." % left)

    d.save(out_path)
    report.append("")
    report.append("RESUMEN DE CORRECCIONES")
    report.append("  Titulos numerados/re-estilados ........ %d" % stats["H"])
    report.append("  Teoremas/lemas/... numerados ........... %d" % stats["TH"])
    report.append("  Numeros de ecuacion colocados .......... %d" % stats["EQ"])
    report.append("  Ecuaciones sin numero centradas ........ %d" % stats["EQU"])
    report.append("  Epigrafes de tabla/figura .............. %d" % stats["CA"])
    report.append("  Referencias bibliograficas ............. %d" % stats["BI"])
    report.append("  Hipervinculos eliminados ............... %d" % stats["LINK"])
    report.append("  Tablas de datos formateadas ............ %d" % stats["TBL"])
    report.append("  Simbolos QED tratados .................. %d" % stats["QED"])
    exp = sum(1 for v in info.markers.values() if v["kind"] == "TH" and v.get("num"))
    if exp != stats["TH"]:
        report.append("  AVISO: se esperaban %d teoremas numerados y se numeraron %d."
                      % (exp, stats["TH"]))


def build_front_matter(d, info, S, report):
    body = d.body
    title_p = None
    remove = []
    abstract_ps = []
    for p in list(body):
        if p.tag != W + "p":
            continue
        st = pstyle_of(p)
        if st and st == S["title"] and title_p is None:
            title_p = p
        elif st and st in (S["author"], S["date"], S["abstract_title"]) and st is not None:
            remove.append(p)
        elif st and st == S["abstract"]:
            abstract_ps.append(p)
    for p in remove:
        body.remove(p)

    first_block = body[0] if len(body) else None
    anchor = title_p
    if title_p is not None:
        set_ppr(title_p, style=S["first"], jc="center")
        for r in title_p.iter(W + "r"):
            set_rpr(r, bold=True, size=TITLE_SIZE_PT)
        rpr = set_ppr(title_p).find(W + "rPr")
        etree.SubElement(rpr, W + "b")
        sz = etree.SubElement(rpr, W + "sz")
        sz.set(W + "val", str(TITLE_SIZE_PT * 2))
        _sort_children(rpr, RPR_ORDER)
        if TITLE_ADD_PERIOD:
            ts = list(title_p.iter(W + "t"))
            if ts and not ts[-1].text.rstrip().endswith("."):
                ts[-1].text = ts[-1].text.rstrip() + "."

    new_blocks = [make_para(style=S["body"])]
    for a in info.front.get("authors", []):
        p = make_para(style=S["body"], jc="center")
        p.append(make_run(a["name"], size=AUTHOR_SIZE_PT))
        new_blocks.append(p)
        if a["address"] or a["email"]:
            p = make_para(style=S["body"], jc="center")
            first = True
            for line in a["address"]:
                p.append(make_run(line, size=AUTHOR_SIZE_PT, br_before=not first))
                first = False
            for em in a["email"]:
                if KEEP_EMAIL_LINK:
                    rid = d.add_hyperlink_rel("mailto:" + em)
                    if not first:
                        p.append(make_run("", size=AUTHOR_SIZE_PT, br_before=True))
                    hl = etree.SubElement(p, W + "hyperlink")
                    hl.set(R + "id", rid)
                    hl.set(W + "history", "1")
                    hl.append(make_run(em, size=AUTHOR_SIZE_PT, rstyle=S["hyperlink"]))
                else:
                    p.append(make_run(em, size=AUTHOR_SIZE_PT, br_before=not first))
                first = False
            new_blocks.append(p)
    new_blocks.append(make_para(style=S["body"]))
    if abstract_ps:
        h = make_para(style=S["body"], jc="center")
        h.append(make_run("Abstract", bold=True, size=ABSTRACT_HEAD_SIZE_PT))
        new_blocks.append(h)

    # insertar despues del titulo (o al principio)
    if anchor is not None:
        idx = body.index(anchor) + 1
    else:
        idx = 0
    for k, b in enumerate(new_blocks):
        body.insert(idx + k, b)

    for p in abstract_ps:
        set_ppr(p, style=S["body"])

    tail = []
    kw, msc = info.front.get("keywords"), info.front.get("msc")
    if kw:
        kwt = kw.strip()
        if KEYWORDS_ADD_PERIOD and not kwt.endswith("."):
            kwt += "."
        tail.append(make_para(style=S["body"]))
        p = make_para(style=S["body"])
        p.append(make_run("Keywords:", bold=True))
        p.append(make_run(" " + kwt))
        tail.append(p)
    if msc:
        tail.append(make_para(style=S["body"]))
        p = make_para(style=S["body"])
        p.append(make_run(MSC_LABEL, bold=True))
        p.append(make_run(" " + msc.strip()))
        tail.append(p)
    if tail:
        last = abstract_ps[-1] if abstract_ps else new_blocks[-1]
        idx = body.index(last) + 1
        for k, b in enumerate(tail):
            body.insert(idx + k, b)
    report.append("  Bloque inicial reconstruido (titulo, %d autor(es), abstract %s, "
                  "keywords %s, MSC %s)." % (len(info.front.get("authors", [])),
                                             "si" if abstract_ps else "no",
                                             "si" if kw else "no", "si" if msc else "no"))



def split_para_around_display(omp, p):
    """Saca una ecuacion display (oMathPara) de un parrafo con texto: devuelve el nuevo
    parrafo que contiene SOLO la ecuacion; el texto previo y posterior quedan en
    parrafos propios (el posterior sin sangria ni estilo de teorema)."""
    kids = list(p)
    i = kids.index(omp)
    start = 1 if (kids and kids[0].tag == W + "pPr") else 0
    before, after = kids[start:i], kids[i + 1:]
    eqp = make_para()
    eqp.append(omp)
    p.addnext(eqp)
    def has_content(items):
        for el in items:
            if el.tag == M + "oMath" or el.tag == M + "oMathPara":
                return True
            if "".join(t.text or "" for t in el.iter(W + "t")).strip():
                return True
        return False
    if has_content(after):
        p3 = make_para()
        for el in after:
            p3.append(el)
        eqp.addnext(p3)
        set_ppr(p3, style=pstyle_of(p) if pstyle_of(p) else None, ind={"firstLine": 0})
    else:
        for el in after:
            p.remove(el)
    if not has_content(before):
        p.getparent().remove(p)
    return eqp

def build_equation_table(p, nums, tw):
    parent = p.getparent()
    idx = parent.index(p)
    mid_w = max(tw - 2 * EQ_SIDE_COL_TWIPS, 2000)
    tbl = etree.Element(W + "tbl")
    tblPr = etree.SubElement(tbl, W + "tblPr")
    e = etree.SubElement(tblPr, W + "tblW")
    e.set(W + "w", str(tw)); e.set(W + "type", "dxa")
    e = etree.SubElement(tblPr, W + "tblLayout"); e.set(W + "type", "fixed")
    cm = etree.SubElement(tblPr, W + "tblCellMar")
    for side in ("left", "right"):
        e = etree.SubElement(cm, W + side); e.set(W + "w", "0"); e.set(W + "type", "dxa")
    e = etree.SubElement(tblPr, W + "tblLook"); e.set(W + "val", "0000")
    for k in ("firstRow", "lastRow", "firstColumn", "lastColumn", "noHBand", "noVBand"):
        e.set(W + k, "0")
    grid = etree.SubElement(tbl, W + "tblGrid")
    widths = [EQ_SIDE_COL_TWIPS, mid_w, EQ_SIDE_COL_TWIPS]
    for wv in widths:
        g = etree.SubElement(grid, W + "gridCol"); g.set(W + "w", str(wv))
    tr = etree.SubElement(tbl, W + "tr")
    trPr = etree.SubElement(tr, W + "trPr")
    etree.SubElement(trPr, W + "cantSplit")
    cells = []
    for wv in widths:
        tc = etree.SubElement(tr, W + "tc")
        tcPr = etree.SubElement(tc, W + "tcPr")
        e = etree.SubElement(tcPr, W + "tcW"); e.set(W + "w", str(wv)); e.set(W + "type", "dxa")
        e = etree.SubElement(tcPr, W + "vAlign"); e.set(W + "val", "center")
        cells.append(tc)
    # izquierda vacia
    cells[0].append(make_para())
    # centro: la formula
    parent.remove(p)
    set_ppr(p, remove_style=True, spacing=(EQ_SPACING_TWIPS, EQ_SPACING_TWIPS))
    cells[1].append(p)
    # derecha: numero(s)
    q = make_para(jc="right")
    for k, n in enumerate(nums):
        q.append(make_run(n, br_before=k > 0))
    cells[2].append(q)
    blocks = []
    prev = parent[idx - 1] if idx > 0 else None
    if EQ_EMPTY_PARA_AROUND and not (prev is not None and prev.tag == W + "p"
                                     and prev.get("eqspacer") == "1"):
        sp = make_para()
        blocks.append(sp)
    blocks.append(tbl)
    if EQ_EMPTY_PARA_AROUND:
        sp2 = make_para()
        blocks.append(sp2)
    for k, b in enumerate(blocks):
        parent.insert(idx + k, b)


def format_data_table(tbl, tw, S):
    tblPr = get_or_make(tbl, W + "tblPr", first=True)
    for cap in tblPr.findall(W + "tblCaption"):       # marca ZQXCA..QZX filtrada al alt-text
        cap.set(W + "val", MARK_RE.sub("", cap.get(W + "val", "")).strip())
    for tag in ("tblW", "tblBorders", "tblLayout", "tblLook"):
        el = tblPr.find(W + tag)
        if el is not None:
            tblPr.remove(el)
    e = etree.SubElement(tblPr, W + "tblW"); e.set(W + "w", str(tw)); e.set(W + "type", "dxa")
    b = etree.SubElement(tblPr, W + "tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        s = etree.SubElement(b, W + side)
        s.set(W + "val", "single"); s.set(W + "sz", "4"); s.set(W + "space", "0")
        s.set(W + "color", "auto")
    e = etree.SubElement(tblPr, W + "tblLayout"); e.set(W + "type", "fixed")
    # orden de tblPr
    _sort_children(tblPr, ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
                           "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd",
                           "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook"])
    rows = tbl.findall(W + "tr")
    if not rows:
        return
    ncol = max(len(r.findall(W + "tc")) for r in rows)
    sums = [0] * ncol
    cnts = [0] * ncol
    maxword = [0] * ncol
    for r in rows:
        for j, tc in enumerate(r.findall(W + "tc")):
            txt = "".join(t.text or "" for t in tc.iter(W + "t", M + "t"))
            sums[j] += len(txt)
            cnts[j] += 1
            for wd in txt.split():
                maxword[j] = max(maxword[j], len(wd))
    # peso = longitud MEDIA del texto de la columna (no la maxima), acotada; asi una
    # columna de una letra ("St.") queda angosta y la de texto largo ancha
    weights = [min(max(sums[j] / float(max(cnts[j], 1)), 4.0), 120.0) for j in range(ncol)]
    tot = float(sum(weights)) or 1.0
    MIN_COL = 760                       # ancho minimo de columna (twips, ~1.3 cm)
    # ninguna columna mas angosta que su palabra mas larga (evita "Ada|pted")
    widths = [max(int(tw * w / tot), MIN_COL, min(maxword[j], 18) * 118 + 260)
              for j, w in enumerate(weights)]
    excess = sum(widths) - tw
    if excess > 0:                      # quitar el exceso de la columna mas ancha
        k = widths.index(max(widths))
        widths[k] -= excess
    else:
        widths[widths.index(max(widths))] -= excess
    grid = tbl.find(W + "tblGrid")
    if grid is not None:
        tbl.remove(grid)
    grid = etree.Element(W + "tblGrid")
    tbl.insert(list(tbl).index(tblPr) + 1, grid)
    for wv in widths:
        g = etree.SubElement(grid, W + "gridCol"); g.set(W + "w", str(wv))
    for ri, r in enumerate(rows):
        trPr = get_or_make(r, W + "trPr", first=True)
        if trPr.find(W + "cantSplit") is None:
            etree.SubElement(trPr, W + "cantSplit")
        is_header = r.find(W + "trPr/" + W + "tblHeader") is not None
        for j, tc in enumerate(r.findall(W + "tc")):
            tcPr = get_or_make(tc, W + "tcPr", first=True)
            tcw = tcPr.find(W + "tcW")
            if tcw is None:
                tcw = etree.SubElement(tcPr, W + "tcW")
                tcPr.insert(0, tcw)
            tcw.set(W + "w", str(widths[j] if j < len(widths) else widths[-1]))
            tcw.set(W + "type", "dxa")
            for p in tc.findall(W + "p"):
                set_ppr(p, style=S["compact"], jc="left")
                if is_header and TABLE_HEADER_BOLD:
                    for rr in p.iter(W + "r"):
                        set_rpr(rr, bold=True)


# =====================================================================================
#  CONTROL CONTRA EL PDF (opcional)
# =====================================================================================
def check_against_pdf(pdf_path, info, report):
    if not pdf_path or not os.path.isfile(pdf_path):
        return
    try:
        try:
            from pypdf import PdfReader
        except ImportError:
            from PyPDF2 import PdfReader
    except ImportError:
        report.append("  (pypdf no instalado: se omite el control contra el PDF; "
                      "pip install pypdf)")
        return
    try:
        txt = "\n".join((pg.extract_text() or "") for pg in PdfReader(pdf_path).pages)
    except Exception as ex:
        report.append("  No se pudo leer el PDF: %s" % ex)
        return
    # ligaduras de LaTeX que pypdf extrae como caracteres de control ("De\x1cnition")
    for bad, good in (("\x1c", "fi"), ("\x1d", "fl"), ("\x1b", "ff"), ("\ufb01", "fi"),
                      ("\ufb02", "fl"), ("\ufb00", "ff")):
        txt = txt.replace(bad, good)
    txt = re.sub(r"\s+", " ", txt)
    total, ok, missing = 0, 0, []
    for v in info.markers.values():
        if v["kind"] == "TH" and v.get("num"):
            total += 1
            if re.search(r"%s\s*%s\b" % (re.escape(v["name"]), re.escape(v["num"])), txt):
                ok += 1
            else:
                missing.append("%s %s" % (v["name"], v["num"]))
    report.append("  Control PDF: %d de %d teoremas/lemas encontrados con el mismo numero."
                  % (ok, total))
    if missing:
        report.append("    No encontrados en el PDF: %s" % ", ".join(missing[:15]))


# =====================================================================================
#  CONVERSION COMPLETA
# =====================================================================================
def convert(tex, aux, pdf, template, out, log=print):
    report = ["tex2preprints_docx -- informe", "=" * 60,
              "  .tex      : %s" % tex, "  .aux      : %s" % (aux or "(no)"),
              "  .pdf      : %s" % (pdf or "(no)"), "  plantilla : %s" % (template or "(no)"),
              "  salida    : %s" % out, ""]
    if not tex or not os.path.isfile(tex):
        raise RuntimeError("Falta el archivo .tex")
    if template and not os.path.isfile(template):
        raise RuntimeError("No existe la plantilla: %s" % template)
    if not aux:
        report.append("  AVISO: sin .aux la numeracion se simula desde el .tex "
                      "(recomendado darlo).")
    log("1/4 Pre-procesando el .tex ...")
    report.append("PRE-PROCESADO")
    pre, info = preprocess(tex, aux, report)
    log("2/4 Ejecutando pandoc ...")
    report.append("")
    report.append("PANDOC")
    tmp_docx = out + ".pandoc_tmp.docx"
    run_pandoc(pre, tex, template, tmp_docx, report)
    log("3/4 Corrigiendo el Word ...")
    report.append("")
    report.append("POST-PROCESADO")
    if os.path.exists(out):
        old = os.path.splitext(out)[0] + "_old.docx"
        shutil.copy2(out, old)
        report.append("  Ya existia %s: copia de seguridad en %s" % (os.path.basename(out),
                                                                    os.path.basename(old)))
    try:
        postprocess(tmp_docx, out, info, report)
    finally:
        if os.path.exists(tmp_docx):
            os.remove(tmp_docx)
    log("4/4 Controles finales ...")
    report.append("")
    report.append("CONTROLES")
    check_against_pdf(pdf, info, report)
    rep_path = os.path.splitext(out)[0] + ".report.txt"
    with open(rep_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report))
    log("Listo: %s" % out)
    log("Informe: %s" % rep_path)
    return "\n".join(report)


# =====================================================================================
#  CONFIG persistente
# =====================================================================================
def load_cfg():
    try:
        with open(CONFIG_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_cfg(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass


# =====================================================================================
#  INTERFAZ GRAFICA (Kivy)
# =====================================================================================
def run_gui():
    from kivy.app import App
    from kivy.clock import Clock
    from kivy.core.window import Window
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.button import Button
    from kivy.uix.filechooser import FileChooserListView
    from kivy.uix.label import Label
    from kivy.uix.popup import Popup
    from kivy.uix.textinput import TextInput

    Window.size = (980, 720)
    cfg = load_cfg()

    class Converter(BoxLayout):
        def __init__(self, **kw):
            super().__init__(orientation="vertical", padding=12, spacing=8, **kw)
            self.add_widget(Label(text="[b]LaTeX  ->  Word estilo preprints.org[/b]",
                                  markup=True, size_hint_y=None, height=36, font_size=20))
            self.fields = {}
            rows = [("tex", "Archivo .tex (obligatorio)", ["*.tex"]),
                    ("aux", "Archivo .aux (recomendado)", ["*.aux"]),
                    ("pdf", "Archivo .pdf (opcional, control)", ["*.pdf"]),
                    ("template", "Plantilla de estilo (.docx, p.ej. v15.docx)", ["*.docx"]),
                    ("out", "Word de salida (.docx)", ["*.docx"])]
            for key, label, filt in rows:
                row = BoxLayout(size_hint_y=None, height=40, spacing=6)
                row.add_widget(Label(text=label, size_hint_x=0.34, halign="left",
                                     valign="middle", text_size=(300, None)))
                ti = TextInput(multiline=False, size_hint_x=0.52,
                               text=cfg.get("template", "") if key == "template" else "")
                self.fields[key] = ti
                row.add_widget(ti)
                b = Button(text="Elegir...", size_hint_x=0.14)
                b.bind(on_release=lambda _b, k=key, f=filt: self.choose(k, f))
                row.add_widget(b)
                self.add_widget(row)
            self.fields["tex"].bind(text=self.on_tex)
            btns = BoxLayout(size_hint_y=None, height=48, spacing=8)
            self.go = Button(text="CONVERTIR", bold=True)
            self.go.bind(on_release=self.start)
            btns.add_widget(self.go)
            self.add_widget(btns)
            self.log = TextInput(readonly=True, font_size=13)
            self.add_widget(self.log)

        def on_tex(self, _ti, value):
            base = os.path.splitext(value)[0]
            if value.lower().endswith(".tex"):
                if not self.fields["aux"].text and os.path.isfile(base + ".aux"):
                    self.fields["aux"].text = base + ".aux"
                if not self.fields["pdf"].text and os.path.isfile(base + ".pdf"):
                    self.fields["pdf"].text = base + ".pdf"
                if not self.fields["out"].text:
                    self.fields["out"].text = base + ".docx"

        def choose(self, key, filters):
            home = os.path.expanduser("~")
            script_dir = os.path.dirname(os.path.abspath(__file__))
            candidates = [os.path.dirname(self.fields[key].text),
                          cfg.get("last_dir"), script_dir,
                          os.path.join(home, "Downloads"),
                          os.path.join(home, "Descargas"), home]
            start = next((c for c in candidates if c and os.path.isdir(c)), home)
            fc = FileChooserListView(path=start, filters=filters)
            box = BoxLayout(orientation="vertical")
            path_in = TextInput(multiline=False, size_hint_y=None, height=36,
                                text=start,
                                hint_text="carpeta (pegar ruta y Enter)")

            def go_dir(_ti):
                p = path_in.text.strip().strip('"')
                if os.path.isdir(p):
                    fc.path = p
            path_in.bind(on_text_validate=go_dir)
            fc.bind(path=lambda _fc, p: setattr(path_in, "text", p))
            box.add_widget(path_in)
            box.add_widget(fc)
            name_in = None
            if key == "out":
                name_in = TextInput(multiline=False, size_hint_y=None, height=36,
                                    hint_text="nombre del archivo, p.ej. v16.docx")
                box.add_widget(name_in)
            bar = BoxLayout(size_hint_y=None, height=44, spacing=6)
            ok = Button(text="Aceptar")
            cancel = Button(text="Cancelar")
            bar.add_widget(ok)
            bar.add_widget(cancel)
            box.add_widget(bar)
            pop = Popup(title="Elegir archivo", content=box, size_hint=(0.92, 0.92))

            def accept(*_):
                path = None
                if fc.selection:
                    path = fc.selection[0]
                if key == "out" and name_in is not None and name_in.text.strip():
                    nm = name_in.text.strip()
                    if not nm.lower().endswith(".docx"):
                        nm += ".docx"
                    path = os.path.join(fc.path, nm)
                if path:
                    self.fields[key].text = path
                    cfg["last_dir"] = os.path.dirname(path)
                    save_cfg(cfg)
                pop.dismiss()
            ok.bind(on_release=accept)
            cancel.bind(on_release=lambda *_: pop.dismiss())
            pop.open()

        def write(self, msg):
            def _w(dt):
                self.log.text += msg + "\n"
            Clock.schedule_once(_w, 0)

        def start(self, *_):
            v = {k: f.text.strip() for k, f in self.fields.items()}
            if not v["tex"]:
                self.write("Falta el archivo .tex")
                return
            if not v["out"]:
                v["out"] = os.path.splitext(v["tex"])[0] + ".docx"
                self.fields["out"].text = v["out"]
            if v["template"]:
                cfg["template"] = v["template"]
                save_cfg(cfg)
            self.go.disabled = True
            self.log.text = ""

            def work():
                try:
                    rep = convert(v["tex"], v["aux"] or None, v["pdf"] or None,
                                  v["template"] or None, v["out"], log=self.write)
                    self.write("")
                    self.write(rep)
                except Exception as ex:
                    import traceback
                    self.write("ERROR: %s" % ex)
                    self.write(traceback.format_exc())
                finally:
                    Clock.schedule_once(lambda dt: setattr(self.go, "disabled", False), 0)
            threading.Thread(target=work, daemon=True).start()

    class TexApp(App):
        title = "tex2preprints_docx"

        def build(self):
            return Converter()

    TexApp().run()


# =====================================================================================
def main():
    ap = argparse.ArgumentParser(description="LaTeX -> Word estilo preprints.org")
    ap.add_argument("--tex")
    ap.add_argument("--aux")
    ap.add_argument("--pdf")
    ap.add_argument("--template", help="docx con los estilos (p.ej. v15.docx)")
    ap.add_argument("--out")
    a = ap.parse_args()
    if not a.tex:
        run_gui()
        return
    out = a.out or os.path.splitext(a.tex)[0] + ".docx"
    template = a.template or load_cfg().get("template")
    rep = convert(a.tex, a.aux, a.pdf, template, out)
    print()
    print(rep)


if __name__ == "__main__":
    main()