import io
import math
import re
import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

try:
    from pypdf import PdfReader
except Exception:
    PdfReader = None

try:
    import docx
except Exception:
    docx = None

try:
    from PIL import Image
except Exception:
    Image = None

st.set_page_config(
    page_title="Straight Line Projection Studio",
    page_icon="📐",
    layout="wide",
)

st.markdown(
    """
    <style>
        .stApp, [data-testid="stAppViewContainer"], .main {
            background-color: #000000 !important;
            color: #ffffff !important;
        }
        [data-testid="stHeader"] {
            background-color: #000000 !important;
        }
        [data-testid="stSidebar"] {
            display: none !important;
        }
        h1, h2, h3, h4, p, label, .stMarkdown {
            color: #ffffff !important;
        }
        .hero-box {
            background: linear-gradient(135deg, #000000 0%, #0033cc 100%);
            color: #ffffff;
            padding: 1.5rem 2rem;
            border: 1px solid #3b82f6;
            border-radius: 16px;
            margin-bottom: 1.4rem;
        }
        .hero-box h1 {
            color: #ffffff !important;
            margin: 0 0 0.35rem 0;
            font-size: 1.8rem;
        }
        .hero-box p {
            color: #93c5fd !important;
            margin: 0;
            font-size: 0.96rem;
        }
        .section-badge {
            display: inline-block;
            background: #001f66;
            color: #93c5fd;
            border: 1px solid #3b82f6;
            font-weight: 700;
            font-size: 0.78rem;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            padding: 0.25rem 0.7rem;
            border-radius: 999px;
            margin-top: 0.6rem;
            margin-bottom: 0.4rem;
        }
        .parser-box {
            background: #001033;
            border: 1px solid #3b82f6;
            border-left: 5px solid #60a5fa;
            border-radius: 12px;
            padding: 1rem 1.25rem;
            margin-top: 0.75rem;
            color: #ffffff;
        }
        .draw-guide {
            background: #00143d;
            border: 1px solid #2563eb;
            border-radius: 8px;
            padding: 0.65rem 0.9rem;
            margin-top: 0.5rem;
            margin-bottom: 0.85rem;
            color: #93c5fd;
            font-size: 0.92rem;
        }
        .trace-note {
            background: #00143d;
            border: 1px solid #2563eb;
            color: #ffffff;
            padding: 0.85rem 1rem;
            border-radius: 10px;
            font-size: 0.95rem;
            margin-top: 0.8rem;
            margin-bottom: 1.0rem;
        }
        [data-testid="stMetric"] {
            background-color: #000000;
            border: 1px solid #1d4ed8;
            border-radius: 12px;
            padding: 0.85rem 1rem;
        }
        [data-testid="stMetricLabel"] {
            color: #93c5fd !important;
        }
        [data-testid="stMetricValue"] {
            color: #ffffff !important;
        }
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #000000 !important;
            border: 1px solid #1d4ed8 !important;
            border-radius: 14px !important;
            padding: 0.65rem 0.9rem !important;
            margin-bottom: 0.85rem !important;
        }
        .stButton > button, .stButton > button[kind="primary"] {
            background-color: #2563eb !important;
            color: #ffffff !important;
            border: 1px solid #60a5fa !important;
            font-weight: 700 !important;
        }
        .stButton > button:hover, .stButton > button[kind="primary"]:hover {
            background-color: #1d4ed8 !important;
            color: #ffffff !important;
        }
        textarea, input {
            background-color: #000b24 !important;
            color: #ffffff !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-box">
        <h1>📐 Straight Line Projection Studio (All 25 EG Problem Types)</h1>
        <p>1. Paste/Upload Problem (Text, PDF, DOCX, JPG, PNG) or Load Sample &nbsp;→&nbsp; 2. Follow Step-by-Step Construction &nbsp;→&nbsp; 3. Check Measurements & Final Answers</p>
    </div>
    """,
    unsafe_allow_html=True,
)

MODES = [
    "01. [Most Common] TL + Both True Angles (θ, φ) & One End",
    "02. [Very Common] Both Ends + Projector Distance (Δx)",
    "03. [Very Common] TL + Both Ends (h1, d1, h2, d2)",
    "04. [Very Common] TL + One True Angle (θ or φ) & One Apparent Angle (α or β)",
    "05. [Common] TL + One View (FV or TV) & Both Ends / Depth",
    "06. [Common] TL + Both View Lengths (FV & TV)",
    "07. [Common] Both View Lengths (FV & TV) + Projector Distance (Δx)",
    "08. [Common] Projector Distance (Δx) + One View & One True Angle",
    "09. [Common] Midpoint (or Ratio Division Point) Given",
    "10. [Moderate] Trace Given (HT or VT Distance) + View / Inclination",
    "11. [Moderate] Finding HT & VT from Projections (Trace Focus)",
    "12. [Moderate] One End on XY Line (Zero Height & Depth)",
    "13. [Moderate] Inclined to HP & Parallel to VP",
    "14. [Moderate] Inclined to VP & Parallel to HP",
    "15. [Moderate] Profile Line (Perpendicular to XY, Inclined to HP & VP)",
    "16. [Applied] Two Lines from a Common Point / 3D Bearing & Slope (Q6)",
    "17. [Applied] Trapezoid / Auxiliary Plane True Length Construction",
    "18. [Elementary] Contained in HP (Front View on XY)",
    "19. [Elementary] Contained in VP (Top View on XY)",
    "20. [Elementary] Perpendicular to HP & Parallel to VP",
    "21. [Elementary] Perpendicular to VP & Parallel to HP",
    "22. [Elementary] Parallel to Both HP and VP",
    "23. [Elementary] Contained in Both HP and VP (Lies on XY)",
    "24. [Special] Line Parallel to Plane with Trace at Infinity / Opposite Side",
    "25. [Least Common] Multi-Quadrant Variation (1st / 2nd / 3rd / 4th Quadrant)",
]

PRESETS = {
    "Custom Input (or Auto-Detected from Text/File)": None,
    "Sample 01 (Type 01): TL = 55 mm, θ = 40°, φ = 30°, End P (25 mm above HP, 35 mm in front of VP)": {
        "mode": MODES[0], "tl": 55.0, "theta": 40.0, "phi": 30.0, "h1": 25.0, "d1": 35.0,
    },
    "Sample 02 (Type 02): End A (15, 20), End B (40, 45), Projector Distance = 50 mm": {
        "mode": MODES[1], "h1": 15.0, "d1": 20.0, "h2": 40.0, "d2": 45.0, "proj_dist": 50.0,
    },
    "Sample 03 (Type 03): TL = 80 mm, End N (10, 15), End S (65, 50)": {
        "mode": MODES[2], "tl": 80.0, "h1": 10.0, "d1": 15.0, "h2": 65.0, "d2": 50.0,
    },
    "Sample 04 (Type 04): TL = 75 mm, θ = 30° with HP, α = 45° in FV, End A (15, 20)": {
        "mode": MODES[3], "tl": 75.0, "known_true": "θ (with HP)", "true_ang": 30.0,
        "known_app": "α (FV angle)", "app_ang": 45.0, "h1": 15.0, "d1": 20.0,
    },
    "Sample 05 (Type 05): TL = 80 mm, TV = 52 mm, End A (15, 50), End B 15 mm in front of VP": {
        "mode": MODES[4], "tl": 80.0, "tv": 52.0, "h1": 15.0, "d1": 50.0, "d2": 15.0,
    },
    "Sample 06 (Type 06): TL = 85 mm, FV = 65 mm, TV = 55 mm, End A (15, 20)": {
        "mode": MODES[5], "tl": 85.0, "fv": 65.0, "tv": 55.0, "h1": 15.0, "d1": 20.0,
    },
    "Sample 07 (Type 07): FV = 65 mm, TV = 55 mm, Projector Distance Δx = 45 mm, End A (15, 20)": {
        "mode": MODES[6], "fv": 65.0, "tv": 55.0, "proj_dist": 45.0, "h1": 15.0, "d1": 20.0,
    },
    "Sample 08 (Type 08): Projector Distance Δx = 45 mm, TV = 55 mm, θ = 35°, End A (15, 20)": {
        "mode": MODES[7], "proj_dist": 45.0, "tv": 55.0, "theta": 35.0, "h1": 15.0, "d1": 20.0,
    },
    "Sample 09 (Type 09): Midpoint M (30 above HP, 35 in front of VP), TL = 70 mm, θ = 35°, φ = 40°": {
        "mode": MODES[8], "tl": 70.0, "theta": 35.0, "phi": 40.0, "h_mid": 30.0, "d_mid": 35.0, "ratio_m": 1.0, "ratio_n": 1.0,
    },
    "Sample 10 (Type 10): HT 25 mm in front of VP, End B (45 above HP, 55 in front of VP), Δx = 50 mm": {
        "mode": MODES[9], "ht_dist": 25.0, "h2": 45.0, "d2": 55.0, "proj_dist": 50.0,
    },
    "Sample 11 (Type 11): Find HT & VT for End A (15, 20), End B (45, 50), Δx = 50 mm": {
        "mode": MODES[10], "h1": 15.0, "d1": 20.0, "h2": 45.0, "d2": 50.0, "proj_dist": 50.0,
    },
    "Sample 12 (Type 12): End A on XY Line, TL = 70 mm, θ = 35°, φ = 40°": {
        "mode": MODES[11], "tl": 70.0, "theta": 35.0, "phi": 40.0,
    },
    "Sample 13 (Type 13): TL = 70 mm, Inclined 35° to HP & Parallel to VP, End A (15, 25)": {
        "mode": MODES[12], "tl": 70.0, "plane_ang": 35.0, "h1": 15.0, "d1": 25.0,
    },
    "Sample 14 (Type 14): TL = 70 mm, Inclined 40° to VP & Parallel to HP, End A (15, 25)": {
        "mode": MODES[13], "tl": 70.0, "plane_ang": 40.0, "h1": 15.0, "d1": 25.0,
    },
    "Sample 15 (Type 15): Profile Line Perpendicular to XY, End A in HP (0, 50), End B in VP (40, 0)": {
        "mode": MODES[14], "h1": 0.0, "d1": 50.0, "h2": 40.0, "d2": 0.0,
    },
    "Sample 16 (Type 16): Road AB (3 km, 50° SE, 30° down) & Road AC (1.8 km, 55° NE, 20° down)": {
        "mode": MODES[15], "l_ab": 3.0, "bear_ab": 50.0, "slope_ab": 30.0, "l_ac": 1.8, "bear_ac": 55.0, "slope_ac": 20.0,
    },
    "Sample 17 (Type 17): Trapezoid / Auxiliary Method — End A (15, 20), End B (45, 50), Δx = 50 mm": {
        "mode": MODES[16], "h1": 15.0, "d1": 20.0, "h2": 45.0, "d2": 50.0, "proj_dist": 50.0,
    },
    "Sample 18 (Type 18): Line Contained in HP, TL = 70 mm, Inclined 35° to VP, End A (0, 20)": {
        "mode": MODES[17], "tl": 70.0, "plane_ang": 35.0, "h1": 0.0, "d1": 20.0,
    },
    "Sample 19 (Type 19): Line Contained in VP, TL = 70 mm, Inclined 40° to HP, End A (15, 0)": {
        "mode": MODES[18], "tl": 70.0, "plane_ang": 40.0, "h1": 15.0, "d1": 0.0,
    },
    "Sample 20 (Type 20): Line Perpendicular to HP & Parallel to VP, TL = 60 mm, End A (15, 25)": {
        "mode": MODES[19], "tl": 60.0, "plane_ang": 90.0, "h1": 15.0, "d1": 25.0,
    },
    "Sample 21 (Type 21): Line Perpendicular to VP & Parallel to HP, TL = 60 mm, End A (15, 25)": {
        "mode": MODES[20], "tl": 60.0, "plane_ang": 90.0, "h1": 15.0, "d1": 25.0,
    },
    "Sample 22 (Type 22): Line Parallel to Both HP & VP, TL = 65 mm, End A (20, 25)": {
        "mode": MODES[21], "tl": 65.0, "plane_ang": 0.0, "h1": 20.0, "d1": 25.0,
    },
    "Sample 23 (Type 23): Line Contained in Both HP & VP (on XY Line), TL = 65 mm": {
        "mode": MODES[22], "tl": 65.0, "plane_ang": 0.0, "h1": 0.0, "d1": 0.0,
    },
    "Sample 24 (Type 24): Special Trace Case — End A (20, 30), End B (45, 30), Δx = 50 mm": {
        "mode": MODES[23], "h1": 20.0, "d1": 30.0, "h2": 45.0, "d2": 30.0, "proj_dist": 50.0,
    },
    "Sample 25 (Type 25): 2nd Quadrant — TL = 70 mm, End A (15 above HP, 25 behind VP), θ = 30°, φ = 40°": {
        "mode": MODES[24], "quadrant": "2nd Quadrant (Above HP, Behind VP)", "tl": 70.0, "h1": 15.0, "d1": 25.0, "theta": 30.0, "phi": 40.0,
    },
}


def extract_text_from_upload(raw_bytes: bytes, filename: str) -> str:
    if not raw_bytes:
        return ""
    name = (filename or "").lower()
    if name.endswith(".txt") or name.endswith(".md"):
        return raw_bytes.decode("utf-8", errors="ignore")
    if name.endswith(".pdf") and PdfReader is not None:
        reader = PdfReader(io.BytesIO(raw_bytes))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if name.endswith(".docx") and docx is not None:
        doc_obj = docx.Document(io.BytesIO(raw_bytes))
        parts = [p.text for p in doc_obj.paragraphs if p.text.strip()]
        for tbl in doc_obj.tables:
            for row in tbl.rows:
                parts.append(" | ".join(cell.text.strip() for cell in row.cells))
        return "\n".join(parts)
    if name.endswith((".jpg", ".jpeg", ".png")):
        return ""
    return raw_bytes.decode("utf-8", errors="ignore")


def parse_eg_problem(text: str):
    t = " ".join(text.split())
    tl_low = t.lower()
    extracted = {}

    m_tl = re.search(
        r"(?:true\s*length|tl|line\s+[a-z]{2}\s+(?:is\s+)?(?:of\s+)?length|line\s+of\s+length|length\s*=)\s*(?:is|of|=|:)?\s*(\d+(?:\.\d+)?)\s*(?:mm|cm)?",
        tl_low,
    )
    if not m_tl:
        m_tl = re.search(r"(\d+(?:\.\d+)?)\s*mm\s+long", tl_low)
    if m_tl:
        extracted["tl"] = float(m_tl.group(1))

    m_fv = re.search(
        r"(?:front\s*view|fv|elevation|a'b')\s*(?:length|measures|is|of|=|:)?\s*(\d+(?:\.\d+)?)\s*mm",
        tl_low,
    )
    if m_fv:
        extracted["fv"] = float(m_fv.group(1))

    m_tv = re.search(
        r"(?:top\s*view|tv|plan)(?: of the line)?\s*(?:length|measures|is|of|=|:)?\s*(\d+(?:\.\d+)?)\s*mm",
        tl_low,
    )
    if m_tv:
        extracted["tv"] = float(m_tv.group(1))

    m_proj = re.search(
        r"(?:distance\s*between\s*(?:the\s*)?(?:end\s*)?projectors|projectors\s*(?:are\s*|is\s*)?(?:apart\s*)?|projector\s*distance|Δx|dx)\s*(?:is|are|of|=|:)?\s*(\d+(?:\.\d+)?)\s*mm",
        tl_low,
    )
    if m_proj:
        extracted["proj_dist"] = float(m_proj.group(1))

    m_th = re.search(
        r"(?:inclined\s*(?:at\s*)?(\d+(?:\.\d+)?)\s*(?:°|deg|degrees)?\s*(?:to|with)\s*(?:the\s*)?hp|θ\s*=\s*(\d+(?:\.\d+)?)|theta\s*=\s*(\d+(?:\.\d+)?))",
        tl_low,
    )
    if m_th:
        extracted["theta"] = float(next(g for g in m_th.groups() if g is not None))

    m_ph = re.search(
        r"(?:inclined\s*(?:at\s*)?(\d+(?:\.\d+)?)\s*(?:°|deg|degrees)?\s*(?:to|with)\s*(?:the\s*)?vp|φ\s*=\s*(\d+(?:\.\d+)?)|phi\s*=\s*(\d+(?:\.\d+)?))",
        tl_low,
    )
    if m_ph:
        extracted["phi"] = float(next(g for g in m_ph.groups() if g is not None))

    m_al = re.search(
        r"(?:apparent\s*(?:inclination|angle)\s*(?:with\s*hp|in\s*fv)?\s*(?:is|=|:)?\s*(\d+(?:\.\d+)?)|α\s*=\s*(\d+(?:\.\d+)?)|alpha\s*=\s*(\d+(?:\.\d+)?))",
        tl_low,
    )
    if m_al:
        extracted["alpha"] = float(next(g for g in m_al.groups() if g is not None))

    m_be = re.search(
        r"(?:apparent\s*(?:inclination|angle)\s*(?:with\s*vp|in\s*tv)?\s*(?:is|=|:)?\s*(\d+(?:\.\d+)?)|β\s*=\s*(\d+(?:\.\d+)?)|beta\s*=\s*(\d+(?:\.\d+)?))",
        tl_low,
    )
    if m_be:
        extracted["beta"] = float(next(g for g in m_be.groups() if g is not None))

    for key, plane in (("theta", "hp"), ("phi", "vp")):
        m = re.search(r"(\d+(?:\.\d+)?)\s*(?:°|deg(?:rees)?)\s*(?:to|with)\s*(?:the\s*)?" + plane, tl_low)
        if m:
            extracted[key] = float(m.group(1))
    roads = re.findall(r"bears?\s*(\d+(?:\.\d+)?)\s*°?\s*(north|south)[\s-]*(east|west)", tl_low)
    slopes = re.findall(r"slope\s*of\s*(\d+(?:\.\d+)?)", tl_low)
    for leg, road in zip(("ab", "ac"), roads):
        extracted["bear_" + leg] = float(road[0])
        extracted["dir_" + leg] = (road[1][0] + road[2][0]).upper()
    for leg, value in zip(("ab", "ac"), slopes):
        extracted["slope_" + leg] = float(value)

    split_b = re.split(r"\b(?:the\s+)?end\s+b\b|\bpoint\s+b\b|\bend\s+s\b|\bend\s+q\b", tl_low, maxsplit=1)
    part_a = split_b[0]
    part_b = split_b[1] if len(split_b) > 1 else ""

    def extract_h_d(segment):
        h_val = None
        d_val = None
        mh = re.search(r"(\d+(?:\.\d+)?)\s*mm\s*(?:above\s*(?:the\s*)?hp|below\s*(?:the\s*)?hp)", segment)
        if mh:
            h_val = float(mh.group(1))
        elif re.search(r"\b(?:in\s*(?:the\s*)?hp|on\s*(?:the\s*)?hp|lies\s*(?:in|on)\s*(?:the\s*)?hp)\b", segment):
            h_val = 0.0

        md = re.search(r"(\d+(?:\.\d+)?)\s*mm\s*(?:in\s*front\s*of\s*(?:the\s*)?vp|behind\s*(?:the\s*)?vp)", segment)
        if md:
            d_val = float(md.group(1))
        elif re.search(r"\b(?:in\s*(?:the\s*)?vp|on\s*(?:the\s*)?vp|lies\s*(?:in|on)\s*(?:the\s*)?vp)\b", segment):
            d_val = 0.0
        return h_val, d_val

    h1_val, d1_val = extract_h_d(part_a)
    h2_val, d2_val = extract_h_d(part_b) if part_b else (None, None)

    if h1_val is not None:
        extracted["h1"] = h1_val
    if d1_val is not None:
        extracted["d1"] = d1_val
    if h2_val is not None:
        extracted["h2"] = h2_val
    if d2_val is not None:
        extracted["d2"] = d2_val

    if "km" in tl_low and ("south" in tl_low or "north" in tl_low or "bearing" in tl_low or "slope" in tl_low):
        detected_mode = MODES[15]
        kms = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*km", tl_low)]
        if len(kms) >= 1:
            extracted["l_ab"] = kms[0]
        if len(kms) >= 2:
            extracted["l_ac"] = kms[1]
    elif any(k in tl_low for k in ("1st quadrant", "first quadrant", "2nd quadrant", "second quadrant", "3rd quadrant", "fourth quadrant", "4th quadrant", "behind vp", "below hp")):
        detected_mode = MODES[24]
    elif any(k in tl_low for k in ("midpoint", "mid-point", "mid point")):
        detected_mode = MODES[8]
        if "h1" in extracted:
            extracted["h_mid"] = extracted["h1"]
        if "d1" in extracted:
            extracted["d_mid"] = extracted["d1"]
    elif "perpendicular to xy" in tl_low:
        detected_mode = MODES[14]
    elif "on xy" in tl_low or "on the xy" in tl_low:
        detected_mode = MODES[11]
    elif "parallel to both" in tl_low:
        detected_mode = MODES[21]
    elif "perpendicular to hp" in tl_low:
        detected_mode = MODES[19]
    elif "perpendicular to vp" in tl_low:
        detected_mode = MODES[20]
    elif "parallel to vp" in tl_low and "theta" in extracted:
        detected_mode = MODES[12]
        extracted["plane_ang"] = extracted["theta"]
    elif "parallel to hp" in tl_low and "phi" in extracted:
        detected_mode = MODES[13]
        extracted["plane_ang"] = extracted["phi"]
    elif "contained in hp" in tl_low or "lies in hp" in tl_low:
        detected_mode = MODES[17]
    elif "contained in vp" in tl_low or "lies in vp" in tl_low:
        detected_mode = MODES[18]
    elif re.search(r"\bht\b|horizontal trace", tl_low) and ("trace" in tl_low or "horizontal trace" in tl_low) and "h1" not in extracted:
        detected_mode = MODES[9]
        if "d1" in extracted:
            extracted["ht_dist"] = extracted["d1"]
    elif "trapezoid" in tl_low or "auxiliary" in tl_low:
        detected_mode = MODES[16]
    elif "proj_dist" in extracted and ("h2" in extracted or "d2" in extracted):
        detected_mode = MODES[1]
    elif ("h2" in extracted or "d2" in extracted) and "tl" not in extracted:
        detected_mode = MODES[1]
    elif "tl" in extracted and "h2" in extracted and "d2" in extracted:
        detected_mode = MODES[2]
    elif "tl" in extracted and ("theta" in extracted or "phi" in extracted) and ("alpha" in extracted or "beta" in extracted):
        detected_mode = MODES[3]
        if "theta" in extracted:
            extracted["known_true"] = "θ (with HP)"
            extracted["true_ang"] = extracted["theta"]
        else:
            extracted["known_true"] = "φ (with VP)"
            extracted["true_ang"] = extracted["phi"]
        if "alpha" in extracted:
            extracted["known_app"] = "α (FV angle)"
            extracted["app_ang"] = extracted["alpha"]
        else:
            extracted["known_app"] = "β (TV angle)"
            extracted["app_ang"] = extracted["beta"]
    elif "tl" in extracted and ("tv" in extracted or "fv" in extracted) and "d1" in extracted and "d2" in extracted:
        detected_mode = MODES[4]
    elif "tl" in extracted and "fv" in extracted and "tv" in extracted:
        detected_mode = MODES[5]
    elif "fv" in extracted and "tv" in extracted and "proj_dist" in extracted:
        detected_mode = MODES[6]
    elif "proj_dist" in extracted and ("tv" in extracted or "fv" in extracted) and ("theta" in extracted or "phi" in extracted):
        detected_mode = MODES[7]
    elif "tl" in extracted and "theta" in extracted and "phi" in extracted:
        detected_mode = MODES[0]
    else:
        detected_mode = MODES[0]

    return detected_mode, extracted


def split_questions(text):
    parts = re.split(r"(?m)^\s*\d{1,2}[.)]\s+(?=[A-Z])", text)[1:]
    return [" ".join(p.split()) for p in parts if len(p.split()) > 8]


# ==============================================================================
# 1. INPUT SECTION
# ==============================================================================
st.markdown('<span class="section-badge">Section 1 • Input & Problem Analyzer</span>', unsafe_allow_html=True)
st.subheader("Paste / Upload Problem or Enter Parameters")

with st.container(border=True):
    st.markdown("**🔍 Auto-Detect Problem Type & Parameters (Type, Paste, or Upload Text/Doc/Image)**")
    p_col1, p_col2 = st.columns([1.6, 1.0])
    with p_col1:
        problem_text = st.text_area(
            "Type or paste your straight-line problem statement here:",
            placeholder="Example: Two roads AB and AC start from point A...",
            height=95,
        )
    with p_col2:
        uploaded_prob = st.file_uploader(
            "Or upload problem file (.txt, .pdf, .docx, .jpg, .png)",
            type=["txt", "pdf", "docx", "jpg", "jpeg", "png"],
        )

    if uploaded_prob is not None:
        ext_now = uploaded_prob.name.lower().rsplit(".", 1)[-1] if "." in uploaded_prob.name else ""
        if ext_now in ("jpg", "jpeg", "png") and Image is not None:
            img_preview = Image.open(io.BytesIO(uploaded_prob.getvalue()))
            st.image(img_preview, caption=f"Uploaded image: {uploaded_prob.name}", use_container_width=True)

    analyze_clicked = st.button("🔎 Identify Problem Type & Extract Parameters", use_container_width=True)

    if analyze_clicked:
        combined_text = (problem_text or "").strip()
        is_image_upload = False
        if uploaded_prob is not None:
            ext_now = uploaded_prob.name.lower().rsplit(".", 1)[-1] if "." in uploaded_prob.name else ""
            if ext_now in ("jpg", "jpeg", "png"):
                is_image_upload = True
            else:
                file_txt = extract_text_from_upload(uploaded_prob.getvalue(), uploaded_prob.name).strip()
                combined_text = f"{combined_text}\n{file_txt}".strip()

        raw = problem_text or ""
        if uploaded_prob is not None and not is_image_upload:
            raw += "\n" + extract_text_from_upload(uploaded_prob.getvalue(), uploaded_prob.name)
        st.session_state["questions"] = split_questions(raw)
        if len(st.session_state["questions"]) > 1:
            combined_text = st.session_state["questions"][0]

        if not combined_text and is_image_upload:
            st.info("Image uploaded for reference. OCR is not enabled in this build, so enter or paste the problem numbers in the text box or presets below.")
        elif not combined_text:
            st.warning("Please type/paste a problem statement or upload a `.txt`, `.pdf`, `.docx`, `.jpg`, or `.png` file first.")
        else:
            det_mode, det_params = parse_eg_problem(combined_text)
            st.session_state["detected_mode"] = det_mode
            st.session_state["detected_params"] = det_params

    if "detected_mode" in st.session_state:
        det_mode = st.session_state["detected_mode"]
        det_params = st.session_state.get("detected_params", {})
        param_labels = {
            "tl": "True Length (TL)",
            "fv": "Front View (FV)",
            "tv": "Top View (TV)",
            "proj_dist": "Projector Distance (Δx)",
            "theta": "True Angle with HP (θ)",
            "phi": "True Angle with VP (φ)",
            "alpha": "Apparent Angle in FV (α)",
            "beta": "Apparent Angle in TV (β)",
            "h1": "End A Height above HP (h1)",
            "d1": "End A Distance in front of VP (d1)",
            "h2": "End B Height above HP (h2)",
            "d2": "End B Distance in front of VP (d2)",
            "h_mid": "Midpoint Height above HP",
            "d_mid": "Midpoint Distance in front of VP",
            "ht_dist": "HT Distance in front of VP",
            "l_ab": "Road AB Length (km)",
            "l_ac": "Road AC Length (km)",
        }
        if det_params:
            bullets = " &nbsp;|&nbsp; ".join(
                f"<strong>{param_labels.get(k, k)}:</strong> {v}"
                for k, v in det_params.items()
                if k in param_labels
            )
        else:
            bullets = "No explicit numbers matched—please verify or enter values below."

        st.markdown(
            f"""
            <div class="parser-box">
                <strong>✅ Detected Problem Type:</strong> {det_mode}<br/>
                <strong>📌 Extracted Parameters:</strong> {bullets}
            </div>
            """,
            unsafe_allow_html=True,
        )

with st.container(border=True):
    top_c1, top_c2 = st.columns([1.2, 1.3])
    with top_c1:
        selected_preset = st.selectbox("Load Sample Problem", list(PRESETS.keys()))
    preset_data = PRESETS[selected_preset]

    active_data = {}
    if preset_data is not None:
        active_data = dict(preset_data)
        default_mode_idx = MODES.index(preset_data["mode"])
    elif "detected_mode" in st.session_state:
        active_data = dict(st.session_state.get("detected_params", {}))
        default_mode_idx = MODES.index(st.session_state["detected_mode"])
    else:
        default_mode_idx = 0

    with top_c2:
        mode = st.selectbox("Problem Type (Most Common → Least Common)", MODES, index=default_mode_idx)

    st.divider()

    tl_in = float(active_data.get("tl", 75.0))
    tv_in = float(active_data.get("tv", 52.0))
    fv_in = float(active_data.get("fv", 65.0))
    theta_in = float(active_data.get("theta", 35.0))
    phi_in = float(active_data.get("phi", 30.0))
    h1 = float(active_data.get("h1", 15.0))
    d1 = float(active_data.get("d1", 20.0))
    h2 = float(active_data.get("h2", 45.0))
    d2 = float(active_data.get("d2", 50.0))
    proj_dist = float(active_data.get("proj_dist", 50.0))
    known_true = active_data.get("known_true", "θ (with HP)")
    true_ang = float(active_data.get("true_ang", 30.0))
    known_app = active_data.get("known_app", "α (FV angle)")
    app_ang = float(active_data.get("app_ang", 45.0))
    h_mid = float(active_data.get("h_mid", 30.0))
    d_mid = float(active_data.get("d_mid", 35.0))
    ratio_m = float(active_data.get("ratio_m", 1.0))
    ratio_n = float(active_data.get("ratio_n", 1.0))
    ht_dist = float(active_data.get("ht_dist", 25.0))
    vt_dist = float(active_data.get("vt_dist", 20.0))
    trace_kind = active_data.get("trace_kind", "HT (in front of VP)")
    plane_ang = float(active_data.get("plane_ang", 35.0))
    quadrant = active_data.get("quadrant", "2nd Quadrant (Above HP, Behind VP)")
    l_ab = float(active_data.get("l_ab", 3.0))
    bear_ab = float(active_data.get("bear_ab", 50.0))
    slope_ab = float(active_data.get("slope_ab", 30.0))
    l_ac = float(active_data.get("l_ac", 1.8))
    bear_ac = float(active_data.get("bear_ac", 55.0))
    slope_ac = float(active_data.get("slope_ac", 20.0))

    mode_num = int(mode[:2])

    if mode_num == 1:
        c1, c2, c3 = st.columns(3)
        with c1:
            tl_in = st.number_input("True Length TL (mm)", min_value=1.0, value=tl_in, step=1.0)
            h1 = st.number_input("End A height above HP (mm)", min_value=0.0, value=h1, step=1.0)
            d1 = st.number_input("End A distance in front of VP (mm)", min_value=0.0, value=d1, step=1.0)
        with c2:
            theta_in = st.number_input("True inclination with HP, θ (deg)", min_value=0.0, max_value=89.0, value=theta_in, step=1.0)
        with c3:
            phi_in = st.number_input("True inclination with VP, φ (deg)", min_value=0.0, max_value=89.0, value=phi_in, step=1.0)

    elif mode_num in (2, 11, 17, 24):
        c1, c2, c3 = st.columns(3)
        with c1:
            h1 = st.number_input("End A height above HP (mm)", min_value=0.0, value=h1, step=1.0)
            d1 = st.number_input("End A distance in front of VP (mm)", min_value=0.0, value=d1, step=1.0)
        with c2:
            h2 = st.number_input("End B height above HP (mm)", min_value=0.0, value=h2, step=1.0)
            d2 = st.number_input("End B distance in front of VP (mm)", min_value=0.0, value=d2, step=1.0)
        with c3:
            proj_dist = st.number_input("Distance between end projectors Δx (mm)", min_value=1.0, value=proj_dist, step=1.0)

    elif mode_num == 3:
        c1, c2, c3 = st.columns(3)
        with c1:
            tl_in = st.number_input("True Length TL (mm)", min_value=1.0, value=tl_in, step=1.0)
        with c2:
            h1 = st.number_input("End A height above HP (mm)", min_value=0.0, value=h1, step=1.0)
            d1 = st.number_input("End A distance in front of VP (mm)", min_value=0.0, value=d1, step=1.0)
        with c3:
            h2 = st.number_input("End B height above HP (mm)", min_value=0.0, value=h2, step=1.0)
            d2 = st.number_input("End B distance in front of VP (mm)", min_value=0.0, value=d2, step=1.0)

    elif mode_num == 4:
        c1, c2, c3 = st.columns(3)
        with c1:
            tl_in = st.number_input("True Length TL (mm)", min_value=1.0, value=tl_in, step=1.0)
            h1 = st.number_input("End A height above HP (mm)", min_value=0.0, value=h1, step=1.0)
            d1 = st.number_input("End A distance in front of VP (mm)", min_value=0.0, value=d1, step=1.0)
        with c2:
            known_true = st.selectbox("Known True Angle", ["θ (with HP)", "φ (with VP)"], index=0 if known_true == "θ (with HP)" else 1)
            true_ang = st.number_input("True Angle Value (deg)", min_value=0.0, max_value=89.0, value=true_ang, step=1.0)
        with c3:
            known_app = st.selectbox("Known Apparent Angle", ["α (FV angle)", "β (TV angle)"], index=0 if known_app == "α (FV angle)" else 1)
            app_ang = st.number_input("Apparent Angle Value (deg)", min_value=0.0, max_value=89.0, value=app_ang, step=1.0)

    elif mode_num == 5:
        c1, c2, c3 = st.columns(3)
        with c1:
            tl_in = st.number_input("True Length TL (mm)", min_value=1.0, value=tl_in, step=1.0)
            tv_in = st.number_input("Top View length ab (mm)", min_value=1.0, value=tv_in, step=1.0)
        with c2:
            h1 = st.number_input("End A height above HP (mm)", min_value=0.0, value=h1, step=1.0)
            d1 = st.number_input("End A distance in front of VP (mm)", min_value=0.0, value=d1, step=1.0)
        with c3:
            d2 = st.number_input("End B distance in front of VP (mm)", min_value=0.0, value=d2, step=1.0)

    elif mode_num == 6:
        c1, c2, c3 = st.columns(3)
        with c1:
            tl_in = st.number_input("True Length TL (mm)", min_value=1.0, value=tl_in, step=1.0)
            fv_in = st.number_input("Front View length a'b' (mm)", min_value=1.0, value=fv_in, step=1.0)
        with c2:
            tv_in = st.number_input("Top View length ab (mm)", min_value=1.0, value=tv_in, step=1.0)
        with c3:
            h1 = st.number_input("End A height above HP (mm)", min_value=0.0, value=h1, step=1.0)
            d1 = st.number_input("End A distance in front of VP (mm)", min_value=0.0, value=d1, step=1.0)

    elif mode_num == 7:
        c1, c2, c3 = st.columns(3)
        with c1:
            fv_in = st.number_input("Front View length a'b' (mm)", min_value=1.0, value=fv_in, step=1.0)
            tv_in = st.number_input("Top View length ab (mm)", min_value=1.0, value=tv_in, step=1.0)
        with c2:
            proj_dist = st.number_input("Distance between end projectors Δx (mm)", min_value=1.0, value=proj_dist, step=1.0)
        with c3:
            h1 = st.number_input("End A height above HP (mm)", min_value=0.0, value=h1, step=1.0)
            d1 = st.number_input("End A distance in front of VP (mm)", min_value=0.0, value=d1, step=1.0)

    elif mode_num == 8:
        c1, c2, c3 = st.columns(3)
        with c1:
            proj_dist = st.number_input("Distance between end projectors Δx (mm)", min_value=1.0, value=proj_dist, step=1.0)
            tv_in = st.number_input("Top View length ab (mm)", min_value=1.0, value=tv_in, step=1.0)
        with c2:
            theta_in = st.number_input("True inclination with HP, θ (deg)", min_value=0.0, max_value=89.0, value=theta_in, step=1.0)
        with c3:
            h1 = st.number_input("End A height above HP (mm)", min_value=0.0, value=h1, step=1.0)
            d1 = st.number_input("End A distance in front of VP (mm)", min_value=0.0, value=d1, step=1.0)

    elif mode_num == 9:
        c1, c2, c3 = st.columns(3)
        with c1:
            tl_in = st.number_input("True Length TL (mm)", min_value=1.0, value=tl_in, step=1.0)
            h_mid = st.number_input("Point M height above HP (mm)", min_value=0.0, value=h_mid, step=1.0)
            d_mid = st.number_input("Point M distance in front of VP (mm)", min_value=0.0, value=d_mid, step=1.0)
        with c2:
            theta_in = st.number_input("True inclination with HP, θ (deg)", min_value=0.0, max_value=89.0, value=theta_in, step=1.0)
            phi_in = st.number_input("True inclination with VP, φ (deg)", min_value=0.0, max_value=89.0, value=phi_in, step=1.0)
        with c3:
            ratio_m = st.number_input("Division ratio part AM", min_value=0.1, value=ratio_m, step=0.5)
            ratio_n = st.number_input("Division ratio part MB (1:1 = Midpoint)", min_value=0.1, value=ratio_n, step=0.5)

    elif mode_num == 10:
        c1, c2, c3 = st.columns(3)
        with c1:
            trace_kind = st.selectbox("Given Trace Type", ["HT (in front of VP)", "VT (above HP)"])
            if trace_kind.startswith("HT"):
                ht_dist = st.number_input("HT distance in front of VP (mm)", min_value=0.0, value=ht_dist, step=1.0)
            else:
                vt_dist = st.number_input("VT height above HP (mm)", min_value=0.0, value=vt_dist, step=1.0)
        with c2:
            h2 = st.number_input("End B height above HP (mm)", min_value=0.0, value=h2, step=1.0)
            d2 = st.number_input("End B distance in front of VP (mm)", min_value=0.0, value=d2, step=1.0)
        with c3:
            proj_dist = st.number_input("Projector distance from Trace to B (mm)", min_value=1.0, value=proj_dist, step=1.0)

    elif mode_num == 12:
        c1, c2, c3 = st.columns(3)
        with c1:
            tl_in = st.number_input("True Length TL (mm) [End A is on XY]", min_value=1.0, value=tl_in, step=1.0)
        with c2:
            theta_in = st.number_input("True inclination with HP, θ (deg)", min_value=0.0, max_value=89.0, value=theta_in, step=1.0)
        with c3:
            phi_in = st.number_input("True inclination with VP, φ (deg)", min_value=0.0, max_value=89.0, value=phi_in, step=1.0)

    elif mode_num in (13, 14, 18, 19, 20, 21, 22, 23):
        c1, c2, c3 = st.columns(3)
        with c1:
            tl_in = st.number_input("True Length TL (mm)", min_value=1.0, value=tl_in, step=1.0)
        with c2:
            plane_ang = st.number_input("Plane / Reference Angle (deg)", min_value=0.0, max_value=90.0, value=plane_ang, step=1.0)
        with c3:
            h1 = st.number_input("End A height above HP (mm)", min_value=0.0, value=h1, step=1.0)
            d1 = st.number_input("End A distance in front of VP (mm)", min_value=0.0, value=d1, step=1.0)

    elif mode_num == 15:
        c1, c2 = st.columns(2)
        with c1:
            h1 = st.number_input("End A height above HP (mm)", min_value=0.0, value=h1, step=1.0)
            d1 = st.number_input("End A distance in front of VP (mm)", min_value=0.0, value=d1, step=1.0)
        with c2:
            h2 = st.number_input("End B height above HP (mm)", min_value=0.0, value=h2, step=1.0)
            d2 = st.number_input("End B distance in front of VP (mm)", min_value=0.0, value=d2, step=1.0)

    elif mode_num == 16:
        c1, c2 = st.columns(2)
        with c1:
            l_ab = st.number_input("Leg AB Length (km)", min_value=0.1, value=l_ab, step=0.1)
            bear_ab = st.number_input("Leg AB Bearing (deg)", min_value=0.0, max_value=90.0, value=bear_ab, step=1.0)
            slope_ab = st.number_input("Leg AB Slope (deg)", min_value=0.0, max_value=80.0, value=slope_ab, step=1.0)
        with c2:
            l_ac = st.number_input("Leg AC Length (km)", min_value=0.1, value=l_ac, step=0.1)
            bear_ac = st.number_input("Leg AC Bearing (deg)", min_value=0.0, max_value=90.0, value=bear_ac, step=1.0)
            slope_ac = st.number_input("Leg AC Slope (deg)", min_value=0.0, max_value=80.0, value=slope_ac, step=1.0)

    elif mode_num == 25:
        c1, c2, c3 = st.columns(3)
        with c1:
            quadrant = st.selectbox(
                "Quadrant Convention",
                [
                    "1st Quadrant (Above HP, In Front of VP)",
                    "2nd Quadrant (Above HP, Behind VP)",
                    "3rd Quadrant (Below HP, Behind VP)",
                    "4th Quadrant (Below HP, In Front of VP)",
                ],
                index=1,
            )
            tl_in = st.number_input("True Length TL (mm)", min_value=1.0, value=tl_in, step=1.0)
        with c2:
            h1 = st.number_input("End A vertical offset (mm)", min_value=0.0, value=h1, step=1.0)
            d1 = st.number_input("End A horizontal offset (mm)", min_value=0.0, value=d1, step=1.0)
        with c3:
            theta_in = st.number_input("Inclination θ (deg)", min_value=0.0, max_value=89.0, value=theta_in, step=1.0)
            phi_in = st.number_input("Inclination φ (deg)", min_value=0.0, max_value=89.0, value=phi_in, step=1.0)

    theta_in, phi_in = min(theta_in, 89.0), min(phi_in, 89.0)
    dir_ab, dir_ac = active_data.get("dir_ab", "SE"), active_data.get("dir_ac", "NE")
    if mode_num == 16:
        dirs = ["NE", "SE", "SW", "NW"]
        dir_ab = st.selectbox("Road AB quadrant", dirs, index=dirs.index(dir_ab))
        dir_ac = st.selectbox("Road AC quadrant", dirs, index=dirs.index(dir_ac))


def _clamp(val, low, high):
    return min(max(val, low), high)


def _angles_from_tl_and_views(tl, fv_len, tv_len, dh, dd, dx):
    tl_safe = max(tl, 1e-6)
    theta_deg = math.degrees(math.asin(_clamp(abs(dh) / tl_safe, 0.0, 1.0)))
    phi_deg = math.degrees(math.asin(_clamp(abs(dd) / tl_safe, 0.0, 1.0)))
    alpha_deg = math.degrees(math.atan2(abs(dh), max(dx, 1e-6)))
    beta_deg = math.degrees(math.atan2(abs(dd), max(dx, 1e-6)))
    if abs(fv_len) < 1e-4:
        alpha_deg = 90.0
    if abs(tv_len) < 1e-4:
        beta_deg = 90.0
    return theta_deg, phi_deg, alpha_deg, beta_deg


def solve_eg_problem(mode_num, inp):
    tl_in = max(float(inp.get("tl_in", 75.0)), 1.0)
    tv_in = max(float(inp.get("tv_in", 52.0)), 0.0)
    fv_in = max(float(inp.get("fv_in", 65.0)), 0.0)
    theta_in = _clamp(float(inp.get("theta_in", 35.0)), 0.0, 89.9)
    phi_in = _clamp(float(inp.get("phi_in", 30.0)), 0.0, 89.9)
    h1 = float(inp.get("h1", 15.0))
    d1 = float(inp.get("d1", 20.0))
    h2 = float(inp.get("h2", 45.0))
    d2 = float(inp.get("d2", 50.0))
    proj_dist = max(float(inp.get("proj_dist", 50.0)), 0.0)
    known_true = inp.get("known_true", "θ (with HP)")
    true_ang = _clamp(float(inp.get("true_ang", 30.0)), 0.0, 89.9)
    known_app = inp.get("known_app", "α (FV angle)")
    app_ang = _clamp(float(inp.get("app_ang", 45.0)), 0.0, 89.9)
    h_mid = float(inp.get("h_mid", 30.0))
    d_mid = float(inp.get("d_mid", 35.0))
    ratio_m = max(float(inp.get("ratio_m", 1.0)), 0.1)
    ratio_n = max(float(inp.get("ratio_n", 1.0)), 0.1)
    ht_dist = float(inp.get("ht_dist", 25.0))
    vt_dist = float(inp.get("vt_dist", 20.0))
    trace_kind = inp.get("trace_kind", "HT (in front of VP)")
    plane_ang = _clamp(float(inp.get("plane_ang", 35.0)), 0.0, 90.0)
    quadrant = inp.get("quadrant", "2nd Quadrant (Above HP, Behind VP)")
    l_ab = max(float(inp.get("l_ab", 3.0)), 0.1)
    bear_ab = float(inp.get("bear_ab", 50.0))
    slope_ab = float(inp.get("slope_ab", 30.0))
    l_ac = max(float(inp.get("l_ac", 1.8)), 0.1)
    bear_ac = float(inp.get("bear_ac", 55.0))
    slope_ac = float(inp.get("slope_ac", 20.0))

    if mode_num == 16:
        b1 = math.radians(bear_ab)
        s1 = math.radians(slope_ab)
        b2 = math.radians(bear_ac)
        s2 = math.radians(slope_ac)

        plan_ab = l_ab * math.cos(s1)
        dir_ab = inp.get("dir_ab", "SE")
        dir_ac = inp.get("dir_ac", "NE")
        xb = plan_ab * math.sin(b1) * (1 if "E" in dir_ab else -1)
        yb = plan_ab * math.cos(b1) * (1 if "N" in dir_ab else -1)
        zb = -l_ab * math.sin(s1)

        plan_ac = l_ac * math.cos(s2)
        xc = plan_ac * math.sin(b2) * (1 if "E" in dir_ac else -1)
        yc = plan_ac * math.cos(b2) * (1 if "N" in dir_ac else -1)
        zc = -l_ac * math.sin(s2)

        bc_horiz = math.hypot(xb - xc, yb - yc)
        bc_vert = abs(zb - zc)
        tl_bc = math.hypot(bc_horiz, bc_vert)
        slope_bc = math.degrees(math.atan2(bc_vert, max(bc_horiz, 1e-6)))

        steps = [
            ("q6_s1", "Plot Common Origin & Plan Leg AB", f"Mark origin A and draw plan leg AB ({plan_ab:.2f} km at {bear_ab:.0f}° {dir_ab}).", "Plot A in plan view and draw AB using slope-reduced horizontal length and bearing."),
            ("q6_s2", "Plot Plan Leg AC & Closing Leg BC", f"Draw plan leg AC ({plan_ac:.2f} km at {bear_ac:.0f}° {dir_ac}) and join BC ({bc_horiz:.2f} km).", "Plot C in plan view and connect B to C to obtain the horizontal plan distance of BC."),
            ("q6_s3", "Draw Elevation Slopes from A'", f"Plot elevation rays from A' for B' (slope {slope_ab:.0f}°) and C' (slope {slope_ac:.0f}°).", "Draw elevation lines from A' using each road's true slope angle."),
            ("q6_s4", "Project Points Between Plan & Elevation", "Align vertical projectors linking B, C in plan with B', C' in elevation.", "Project B and C onto their elevation locus/slope lines."),
            ("q6_s5", "True Length & Slope of BC", f"True length BC = {tl_bc:.2f} km and true slope θ = {slope_bc:.1f}°.", "Rotate BC horizontal in plan to get c2, project to c2' in elevation, and measure true length b'c2'."),
        ]
        return {
            "is_q6": True,
            "feasibility_note": "",
            "q": {
                "l_ab": l_ab, "l_ac": l_ac,
                "bear_ab": bear_ab, "bear_ac": bear_ac,
                "slope_ab": slope_ab, "slope_ac": slope_ac,
                "plan_ab": plan_ab, "plan_ac": plan_ac,
                "xb": xb, "yb": yb, "xc": xc, "yc": yc,
                "zb": zb, "zc": zc,
                "bc_horiz": bc_horiz, "bc_vert": bc_vert,
                "tl": tl_bc, "slope": slope_bc,
            },
            "tl": tl_bc,
            "fv_len": bc_horiz,
            "tv_len": bc_horiz,
            "theta_deg": slope_bc,
            "phi_deg": math.degrees(math.asin(_clamp(bc_vert / max(tl_bc, 1e-6), 0.0, 1.0))),
            "alpha_deg": slope_bc,
            "beta_deg": math.degrees(math.atan2(abs(yb - yc), max(abs(xb - xc), 1e-6))),
            "ht_text": f"BC True Length = {tl_bc:.2f} km at slope θ = {slope_bc:.1f}°",
            "vt_text": f"BC Plan Length = {bc_horiz:.2f} km | Elevation Δz = {bc_vert:.2f} km",
            "steps": steps,
        }

    tl = tl_in
    h_a, d_a = h1, d1
    h_b, d_b = h2, d2
    dx = max(proj_dist, 1.0)
    fv_sign = 1.0
    tv_sign = -1.0
    feasibility_note = ""

    if mode_num == 1:
        dh = tl * math.sin(math.radians(theta_in))
        dd = tl * math.sin(math.radians(phi_in))
        rem = tl**2 - dh**2 - dd**2
        if theta_in + phi_in > 90.0 + 1e-6:
            raise ValueError(f"Impossible data: θ + φ = {theta_in + phi_in:g}°, but it cannot exceed 90°. Please check the question.")
        rem = max(tl**2 - dh**2 - dd**2, 0.0)
        dx = math.sqrt(rem)
        h_b = h_a + dh
        d_b = d_a + dd

    elif mode_num in (2, 11, 17, 24):
        dx = max(proj_dist, 1.0)

    elif mode_num == 3:
        dh = h_b - h_a
        dd = d_b - d_a
        rem = tl**2 - dh**2 - dd**2
        if rem <= 1e-4:
            feasibility_note = "Note: |h2 - h1| and |d2 - d1| exceed given TL; TL was adjusted to fit the endpoints."
            tl = max(math.sqrt(dh**2 + dd**2 + 1.0), 1.0)
            dx = 14.0
        else:
            dx = math.sqrt(rem)

    elif mode_num == 4:
        known = math.radians(true_ang)
        app = math.radians(max(app_ang, 0.1))
        with_hp = "θ" in known_true
        first = tl * math.sin(known)          # dh if θ given, dd if φ given
        same_view = ("α" in known_app) == with_hp
        if same_view:                          # θ with α, or φ with β
            dx = first / math.tan(app)
        else:                                  # θ with β, or φ with α
            dx = tl * math.cos(known) * math.cos(app)
        rest_sq = tl**2 - first**2 - dx**2
        if rest_sq < -1e-6:
            feasibility_note = "These angles cannot occur together for this true length. Please check the values."
        other = math.sqrt(max(rest_sq, 0.0))
        dh, dd = (first, other) if with_hp else (other, first)
        h_b = h_a + dh
        d_b = d_a + dd

    elif mode_num == 5:
        dd = d2 - d_a
        if abs(dd) >= tl:
            dd = math.copysign(0.95 * tl, dd if abs(dd) > 1e-6 else 1.0)
            d_b = d_a + dd
        if tv_in > tl or tv_in < abs(dd):
            feasibility_note = "Top view length must lie between |d2 - d1| and TL. Please check the values."
        dx = math.sqrt(max(tv_in**2 - dd**2, 0.0))
        rem_fv_sq = max(tl**2 - dd**2, 1.0)
        dh = math.sqrt(max(rem_fv_sq - dx**2, 0.0))
        h_b = h_a + dh

    elif mode_num == 6:
        fv_eff = max(fv_in, 1.0)
        tv_eff = max(tv_in, 1.0)
        dx_sq = fv_eff**2 + tv_eff**2 - tl**2
        if dx_sq > 1.0:
            dx = math.sqrt(dx_sq)
            dh = math.sqrt(max(fv_eff**2 - dx**2, 0.0))
            dd = math.sqrt(max(tv_eff**2 - dx**2, 0.0))
        else:
            feasibility_note = "Note: TL is larger than sqrt(FV^2 + TV^2) sum-of-squares constraint; fallback Δx used."
            tl = max(math.sqrt(fv_eff**2 + tv_eff**2), 1.0)
            dx = max(min(fv_eff, tv_eff) * 0.7, 10.0)
            dh = math.sqrt(max(fv_eff**2 - dx**2, 0.0))
            dd = math.sqrt(max(tv_eff**2 - dx**2, 0.0))
        h_b = h_a + dh
        d_b = d_a + dd

    elif mode_num == 7:
        dx = max(proj_dist, 1.0)
        dh = math.sqrt(max(fv_in**2 - dx**2, 0.0))
        dd = math.sqrt(max(tv_in**2 - dx**2, 0.0))
        h_b = h_a + dh
        d_b = d_a + dd
        tl = max(math.sqrt(dx**2 + dh**2 + dd**2), 1.0)

    elif mode_num == 8:
        dx = max(proj_dist, 1.0)
        dd = math.sqrt(max(tv_in**2 - dx**2, 0.0))
        cos_th = max(math.cos(math.radians(theta_in)), 1e-3)
        sin_th = math.sin(math.radians(theta_in))
        tl = max(tv_in / cos_th, math.hypot(tv_in, 0.0))
        dh = math.sqrt(max(tl**2 - tv_in**2, 0.0)) if sin_th > 1e-6 else 0.0
        h_b = h_a + dh
        d_b = d_a + dd

    elif mode_num == 9:
        frac = ratio_m / (ratio_m + ratio_n)
        dh = tl * math.sin(math.radians(theta_in))
        dd = tl * math.sin(math.radians(phi_in))
        rem = tl**2 - dh**2 - dd**2
        dx = math.sqrt(rem) if rem > 1.0 else max(tl * math.cos(math.radians(max(theta_in, phi_in))), 14.0)
        h_a = h_mid - frac * dh
        d_a = d_mid - frac * dd
        h_b = h_mid + (1.0 - frac) * dh
        d_b = d_mid + (1.0 - frac) * dd

    elif mode_num == 10:
        dx = max(proj_dist, 1.0)
        if trace_kind.startswith("HT"):
            h_a = 0.0
            d_a = ht_dist
        else:
            h_a = vt_dist
            d_a = 0.0
        dh = h_b - h_a
        dd = d_b - d_a
        tl = max(math.sqrt(dx**2 + dh**2 + dd**2), 1.0)

    elif mode_num == 12:
        h_a, d_a = 0.0, 0.0
        dh = tl * math.sin(math.radians(theta_in))
        dd = tl * math.sin(math.radians(phi_in))
        rem = tl**2 - dh**2 - dd**2
        dx = math.sqrt(rem) if rem > 1.0 else max(tl * math.cos(math.radians(max(theta_in, phi_in))), 14.0)
        h_b = dh
        d_b = dd

    elif mode_num == 13:
        dh = tl * math.sin(math.radians(plane_ang))
        dx = max(tl * math.cos(math.radians(plane_ang)), 0.0)
        d_b = d_a
        h_b = h_a + dh

    elif mode_num == 14:
        dd = tl * math.sin(math.radians(plane_ang))
        dx = max(tl * math.cos(math.radians(plane_ang)), 0.0)
        h_b = h_a
        d_b = d_a + dd

    elif mode_num == 15:
        dx = 0.0
        dh = h_b - h_a
        dd = d_b - d_a
        tl = max(math.hypot(dh, dd), 1.0)

    elif mode_num == 18:
        h_a = 0.0
        h_b = 0.0
        dd = tl * math.sin(math.radians(plane_ang))
        dx = max(tl * math.cos(math.radians(plane_ang)), 0.0)
        d_b = d_a + dd

    elif mode_num == 19:
        d_a = 0.0
        d_b = 0.0
        dh = tl * math.sin(math.radians(plane_ang))
        dx = max(tl * math.cos(math.radians(plane_ang)), 0.0)
        h_b = h_a + dh

    elif mode_num == 20:
        dx = 0.0
        h_b = h_a + tl
        d_b = d_a

    elif mode_num == 21:
        dx = 0.0
        h_b = h_a
        d_b = d_a + tl

    elif mode_num == 22:
        h_b = h_a
        d_b = d_a
        dx = max(tl, 14.0)

    elif mode_num == 23:
        h_a, d_a = 0.0, 0.0
        h_b, d_b = 0.0, 0.0
        dx = max(tl, 14.0)

    elif mode_num == 25:
        dh = tl * math.sin(math.radians(theta_in))
        dd = tl * math.sin(math.radians(phi_in))
        rem = tl**2 - dh**2 - dd**2
        dx = math.sqrt(rem) if rem > 1.0 else max(tl * math.cos(math.radians(max(theta_in, phi_in))), 14.0)
        h_b = h_a + dh
        d_b = d_a + dd
        if "1st Quadrant" in quadrant:
            fv_sign, tv_sign = 1.0, -1.0
        elif "2nd Quadrant" in quadrant:
            fv_sign, tv_sign = 1.0, 1.0
        elif "3rd Quadrant" in quadrant:
            fv_sign, tv_sign = -1.0, 1.0
        elif "4th Quadrant" in quadrant:
            fv_sign, tv_sign = -1.0, -1.0

    dh_final = h_b - h_a
    dd_final = d_b - d_a
    fv_len = math.hypot(dx, dh_final)
    tv_len = math.hypot(dx, dd_final)
    if mode_num != 16:
        tl = max(math.sqrt(dx**2 + dh_final**2 + dd_final**2), 1.0)

    theta_deg, phi_deg, alpha_deg, beta_deg = _angles_from_tl_and_views(
        tl, fv_len, tv_len, dh_final, dd_final, dx
    )

    y_a_fv = fv_sign * h_a
    y_a_tv = tv_sign * d_a
    y_b_fv = fv_sign * h_b
    y_b_tv = tv_sign * d_b

    frac_m = ratio_m / (ratio_m + ratio_n)
    y_m_fv = y_a_fv + frac_m * (y_b_fv - y_a_fv)
    y_m_tv = y_a_tv + frac_m * (y_b_tv - y_a_tv)
    x_m = frac_m * dx

    x_off_b1_dash = tv_len
    x_off_b2 = fv_len

    ht_x_off = None
    ht_y_val = None
    vt_x_off = None
    vt_y_val = None

    if abs(dh_final) > 1e-4:
        t_h = -y_a_fv / (y_b_fv - y_a_fv)
        ht_x_off = t_h * dx
        ht_y_val = y_a_tv + t_h * (y_b_tv - y_a_tv)
        ht_text = f"HT at {abs(ht_x_off):.2f} mm from A projector along XY (d = {abs(ht_y_val):.2f} mm)"
    elif abs(dh_final) <= 1e-4:
        ht_text = "Line parallel to HP — HT at infinity"
    else:
        ht_text = "Profile line — HT lies on the vertical projector"

    if abs(dd_final) > 1e-4:
        t_v = -y_a_tv / (y_b_tv - y_a_tv)
        vt_x_off = t_v * dx
        vt_y_val = y_a_fv + t_v * (y_b_fv - y_a_fv)
        vt_text = f"VT at {abs(vt_x_off):.2f} mm from A projector along XY (h = {abs(vt_y_val):.2f} mm)"
    elif abs(dd_final) <= 1e-4:
        vt_text = "Line parallel to VP — VT at infinity"
    else:
        vt_text = "Profile line — VT lies on the vertical projector"

    all_steps = [
        ("s_base", "Draw XY Line & Locate End A", f"Draw XY line and locate a' ({h_a:.1f} mm) and a ({d_a:.1f} mm).", "Draw XY axis, vertical projector through A, and mark a', a, Locus A', and Locus A."),
        ("s_tl_first", "Set True Length & True Angles (θ, φ)", f"Construct true length TL = {tl:.2f} mm at θ = {theta_deg:.1f}° and φ = {phi_deg:.1f}°.", "Plot true-length rays a'b1' and ab2 from a' and a onto Locus B' and Locus B."),
        ("s_proj_to_locus", "Project Endpoints to Locus A' & Locus A", "Project b1' vertically to Locus A (b1) and b2 vertically to Locus A' (b2').", "Drop/raise vertical projectors from b1' to b1 on Locus A and from b2 to b2' on Locus A'."),
        ("s_apparent", "Construct Apparent Views a'b' & ab", f"Locate b' and b with apparent angles α = {alpha_deg:.2f}° and β = {beta_deg:.2f}°.", "Join a' to b' for Front View and a to b for Top View."),
        ("s_arcs", "Sweep Compass Arcs & Vertical Extensions", "Sweep Arc 1 (center a', radius a'b2' = FV) to b' and Arc 2 (center a, radius ab1 = TV) to b.", "Draw compass arcs from Locus A'/A to Locus B'/B and extend straight projector lines."),
        ("s_final", "Finalize Object Lines, Measurements & Traces", "Darken final views, dimension callouts (Δx, FV, TV, TL), and locate HT / VT.", "Highlight FV (a'b'), TV (ab), true-length lines, compass arcs, measurements, and traces."),
    ]
    if mode_num in (20, 21, 22, 23):
        steps = all_steps[:4]
    elif mode_num in (18, 19):
        steps = all_steps[:5]
    else:
        steps = all_steps

    return {
        "is_q6": False,
        "mode_num": mode_num,
        "feasibility_note": feasibility_note,
        "quadrant": quadrant,
        "h_a": h_a, "d_a": d_a, "h_b": h_b, "d_b": d_b,
        "y_a_fv": y_a_fv, "y_a_tv": y_a_tv,
        "y_b_fv": y_b_fv, "y_b_tv": y_b_tv,
        "x_m": x_m, "y_m_fv": y_m_fv, "y_m_tv": y_m_tv,
        "dx": dx,
        "x_off_b1_dash": x_off_b1_dash,
        "x_off_b2": x_off_b2,
        "fv_len": fv_len,
        "tv_len": tv_len,
        "tl": tl,
        "theta_deg": theta_deg,
        "phi_deg": phi_deg,
        "alpha_deg": alpha_deg,
        "beta_deg": beta_deg,
        "ht_x_off": ht_x_off,
        "ht_y_val": ht_y_val,
        "vt_x_off": vt_x_off,
        "vt_y_val": vt_y_val,
        "ht_text": ht_text,
        "vt_text": vt_text,
        "steps": steps,
    }


def _draw_dim_line(ax, p1, p2, text, offset=(0.0, 0.0), color="#93c5fd"):
    x1, y1 = p1
    x2, y2 = p2
    ox, oy = offset
    ax.annotate(
        "",
        xy=(x2 + ox, y2 + oy),
        xytext=(x1 + ox, y1 + oy),
        arrowprops=dict(arrowstyle="<->", color=color, lw=1.1, shrinkA=0, shrinkB=0),
        zorder=8,
    )
    mx = 0.5 * (x1 + x2) + ox
    my = 0.5 * (y1 + y2) + oy
    ax.text(
        mx,
        my,
        text,
        color=color,
        fontsize=7.6,
        fontweight="bold",
        ha="center",
        va="bottom" if oy >= 0 else "top",
        bbox=dict(boxstyle="round,pad=0.14", facecolor="#000000", edgecolor="none", alpha=0.82),
        zorder=9,
    )


def _plot_compass_arc_and_extension(ax, cx, cy, rot_x, rot_y, app_x, app_y, tl_x, tl_y, color, label_txt, dir_sign=1.0):
    r = math.hypot(app_x - cx, app_y - cy)
    if r <= 1e-3:
        return

    a_rot = math.atan2(rot_y - cy, rot_x - cx)
    a_app = math.atan2(app_y - cy, app_x - cx)

    delta = (a_app - a_rot + math.pi) % (2.0 * math.pi) - math.pi
    if abs(delta) > 1e-3:
        ts = np.linspace(a_rot, a_rot + delta, 120)
        xs = cx + r * np.cos(ts)
        ys = cy + r * np.sin(ts)
        ax.plot(xs, ys, color=color, linestyle="-", linewidth=2.2, zorder=7)

        mid_t = a_rot + 0.52 * delta
        lx = cx + (r + 3.2) * math.cos(mid_t)
        ly = cy + (r + 3.2) * math.sin(mid_t) + dir_sign * 2.0
        ax.text(lx, ly, label_txt, color=color, fontsize=8.5, fontweight="bold", zorder=9)

    dy_ext = tl_y - rot_y
    if abs(dy_ext) > 1e-3:
        ext_over = math.copysign(4.5, dy_ext)
        ax.plot(
            [rot_x, tl_x],
            [rot_y, tl_y + ext_over],
            color=color,
            linestyle="--",
            linewidth=1.5,
            zorder=6,
        )


def make_step_plot(step_key, d, zoom_factor=1.0):
    if d.get("is_q6"):
        q = d["q"]
        fig, ax = plt.subplots(figsize=(9.5, 5.8), dpi=130)
        fig.patch.set_facecolor("#000000")
        fig.patch.set_edgecolor("#3b82f6")
        fig.patch.set_linewidth(1.5)
        ax.set_facecolor("#000000")

        y_xy = 0.0
        y_a_elev = max(q["l_ab"], q["l_ac"]) * 0.7
        y_a_plan = -max(q["l_ab"], q["l_ac"]) * 0.9

        xa = 0.0
        xb = q["xb"]
        xc = q["xc"]

        yb_plan = y_a_plan + q["yb"]
        yc_plan = y_a_plan + q["yc"]

        yb_elev = y_a_elev + q["zb"]
        yc_elev = y_a_elev + q["zc"]

        x_c2 = xb - q["bc_horiz"]
        y_c2_plan = yb_plan
        y_c2_elev = yc_elev

        all_x = [xa - 1.2, xa, xb, xc, x_c2, max(xb, xc) + 1.4]
        all_y = [yb_plan - 0.8, yc_plan + 0.6, y_xy, yb_elev - 0.5, y_a_elev + 0.7]
        min_x, max_x = min(all_x) * zoom_factor, max(all_x) * zoom_factor
        min_y, max_y = min(all_y) * zoom_factor, max(all_y) * zoom_factor

        ax.grid(True, linestyle=":", linewidth=0.6, color="#1d4ed8", alpha=0.45)

        ax.axhline(y_xy, color="#ffffff", linewidth=1.8, zorder=2)
        ax.text(min_x + 0.12, y_xy + 0.12, "X", fontsize=10, fontweight="bold", color="#ffffff")
        ax.text(max_x - 0.32, y_xy + 0.12, "Y", fontsize=10, fontweight="bold", color="#ffffff")

        ax.plot([xa, xa], [y_a_plan, y_a_elev], linestyle="--", color="#93c5fd", linewidth=1.1, zorder=3)
        ax.scatter([xa, xa], [y_a_elev, y_a_plan], color="#3b82f6", edgecolors="#ffffff", linewidth=0.9, s=50, zorder=7)
        ax.text(xa - 0.28, y_a_elev + 0.12, "a'", color="#ffffff", fontweight="bold", fontsize=9.5)
        ax.text(xa - 0.28, y_a_plan - 0.26, "a", color="#ffffff", fontweight="bold", fontsize=9.5)

        ax.axhline(y_a_elev, linestyle=":", color="#60a5fa", linewidth=0.95, alpha=0.85)
        ax.axhline(y_a_plan, linestyle=":", color="#60a5fa", linewidth=0.95, alpha=0.85)

        if step_key in ("q6_s1", "q6_s2", "q6_s3", "q6_s4", "q6_s5"):
            ax.plot([xa, xb], [y_a_plan, yb_plan], color="#3b82f6", linewidth=2.2, label="Plan AB", zorder=5)
            ax.scatter([xb], [yb_plan], color="#3b82f6", edgecolors="#ffffff", linewidth=0.9, s=46, zorder=7)
            ax.text(xb + 0.08, yb_plan - 0.24, "b", color="#ffffff", fontweight="bold", fontsize=9.5)
            ax.axhline(yb_plan, linestyle="-.", color="#3b82f6", linewidth=0.9, alpha=0.65)

        if step_key in ("q6_s2", "q6_s3", "q6_s4", "q6_s5"):
            ax.plot([xa, xc], [y_a_plan, yc_plan], color="#93c5fd", linewidth=2.2, label="Plan AC", zorder=5)
            ax.scatter([xc], [yc_plan], color="#93c5fd", edgecolors="#ffffff", linewidth=0.9, s=46, zorder=7)
            ax.text(xc + 0.08, yc_plan + 0.14, "c", color="#93c5fd", fontweight="bold", fontsize=9.5)
            ax.plot([xb, xc], [yb_plan, yc_plan], color="#ffffff", linewidth=2.0, label=f"Plan bc ({q['bc_horiz']:.2f} km)", zorder=6)

        if step_key in ("q6_s3", "q6_s4", "q6_s5"):
            ax.plot([xb, xb], [yb_plan, yb_elev], linestyle="--", color="#60a5fa", linewidth=1.1, zorder=3)
            ax.plot([xc, xc], [yc_plan, yc_elev], linestyle="--", color="#93c5fd", linewidth=1.1, zorder=3)

            ax.plot([xa, xb], [y_a_elev, yb_elev], color="#3b82f6", linewidth=2.2, zorder=6)
            ax.plot([xa, xc], [y_a_elev, yc_elev], color="#93c5fd", linewidth=2.2, zorder=6)
            ax.scatter([xb, xc], [yb_elev, yc_elev], color="#3b82f6", edgecolors="#ffffff", linewidth=0.9, s=46, zorder=7)
            ax.text(xb + 0.08, yb_elev - 0.22, "b'", color="#93c5fd", fontweight="bold", fontsize=9.5)
            ax.text(xc + 0.08, yc_elev + 0.14, "c'", color="#93c5fd", fontweight="bold", fontsize=9.5)

            ax.plot([xb, xc], [yb_elev, yc_elev], color="#ffffff", linewidth=1.8, linestyle="--", zorder=5)
            ax.axhline(yb_elev, linestyle=":", color="#60a5fa", linewidth=0.9, alpha=0.75)
            ax.axhline(yc_elev, linestyle=":", color="#93c5fd", linewidth=0.9, alpha=0.75)

        if step_key == "q6_s5":
            r_bc = q["bc_horiz"]
            ang_c = math.atan2(yc_plan - yb_plan, xc - xb)
            ang_c2 = math.pi
            delta = (ang_c2 - ang_c + math.pi) % (2.0 * math.pi) - math.pi
            ts = np.linspace(ang_c, ang_c + delta, 100)
            ax.plot(xb + r_bc * np.cos(ts), yb_plan + r_bc * np.sin(ts), color="#60a5fa", linewidth=1.8, zorder=6)

            ax.scatter([x_c2], [y_c2_plan], color="#ffffff", edgecolors="#3b82f6", linewidth=1.0, s=42, zorder=7)
            ax.text(x_c2 - 0.28, y_c2_plan - 0.22, "c2", color="#93c5fd", fontweight="bold", fontsize=9)

            ax.plot([x_c2, x_c2], [y_c2_plan, y_c2_elev], linestyle="--", color="#93c5fd", linewidth=1.2, zorder=4)
            ax.scatter([x_c2], [y_c2_elev], color="#ffffff", edgecolors="#3b82f6", linewidth=1.0, s=44, zorder=8)
            ax.text(x_c2 - 0.32, y_c2_elev + 0.14, "c2'", color="#ffffff", fontweight="bold", fontsize=9.5)

            ax.plot(
                [xb, x_c2],
                [yb_elev, y_c2_elev],
                color="#ffffff",
                linewidth=2.6,
                label=f"TL b'c2' = {q['tl']:.2f} km (θ = {q['slope']:.1f}°)",
                zorder=8,
            )
            _draw_dim_line(
                ax,
                (x_c2, y_c2_plan),
                (xb, yb_plan),
                f"bc_horiz = {q['bc_horiz']:.2f} km",
                offset=(0.0, -0.35),
                color="#93c5fd",
            )
            _draw_dim_line(
                ax,
                (x_c2, y_c2_elev),
                (xb, yb_elev),
                f"TL = {q['tl']:.2f} km | θ = {q['slope']:.1f}°",
                offset=(0.0, 0.35),
                color="#ffffff",
            )

        if step_key != "q6_s1":
            leg = ax.legend(loc="upper right", fontsize=7.8, frameon=True)
            leg.get_frame().set_facecolor("#000000")
            leg.get_frame().set_edgecolor("#3b82f6")
            for txt in leg.get_texts():
                txt.set_color("#ffffff")

        ax.set_aspect("equal", adjustable="box")
        ax.set_xlim(min_x, max_x)
        ax.set_ylim(min_y, max_y)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_color("#1d4ed8")
        plt.tight_layout(pad=0.8)
        return fig

    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=130)
    fig.patch.set_facecolor("#000000")
    fig.patch.set_edgecolor("#3b82f6")
    fig.patch.set_linewidth(1.5)
    ax.set_facecolor("#000000")

    mode_num = d.get("mode_num", 1)
    x0 = 25.0
    y_a_dash = d["y_a_fv"]
    y_a = d["y_a_tv"]
    y_b_dash = d["y_b_fv"]
    y_b = d["y_b_tv"]

    x_proj_b = x0 + d["dx"]
    x_b1_dash = x0 + d["x_off_b1_dash"]
    x_b2 = x0 + d["x_off_b2"]

    key_x = [0.0, x0, x_proj_b, x_b1_dash, x_b2]
    key_y = [0.0, y_a_dash, y_a, y_b_dash, y_b]

    if step_key == "s_final":
        if d.get("ht_x_off") is not None and abs(d["ht_x_off"]) <= 2.2 * max(d["tl"], 40.0):
            key_x.append(x0 + d["ht_x_off"])
            key_y.append(d["ht_y_val"])
        if d.get("vt_x_off") is not None and abs(d["vt_x_off"]) <= 2.2 * max(d["tl"], 40.0):
            key_x.append(x0 + d["vt_x_off"])
            key_y.append(d["vt_y_val"])

    span_x = max(key_x) - min(key_x)
    span_y = max(key_y) - min(key_y)
    pad_x = max(28.0, 0.25 * span_x)
    pad_y = max(30.0, 0.35 * span_y)

    min_x = (min(key_x) - pad_x) * zoom_factor if zoom_factor != 1.0 else min(key_x) - pad_x
    max_x = (max(key_x) + pad_x + 22.0) * zoom_factor if zoom_factor != 1.0 else max(key_x) + pad_x + 22.0
    min_y = (min(key_y) - pad_y) * zoom_factor if zoom_factor != 1.0 else min(key_y) - pad_y
    max_y = (max(key_y) + pad_y + 18.0) * zoom_factor if zoom_factor != 1.0 else max(key_y) + pad_y + 18.0

    ax.grid(True, linestyle=":", linewidth=0.6, color="#1d4ed8", alpha=0.45)

    ax.axhline(0, color="#ffffff", linewidth=1.8, zorder=2)
    ax.text(min_x + 2.0, 2.2, "X", fontsize=10, fontweight="bold", color="#ffffff")
    ax.text(max_x - 5.5, 2.2, "Y", fontsize=10, fontweight="bold", color="#ffffff")

    ax.plot([x0, x0], [y_a, y_a_dash], linestyle="--", color="#93c5fd", linewidth=1.1, zorder=3)
    ax.scatter([x0, x0], [y_a_dash, y_a], color="#3b82f6", edgecolors="#ffffff", linewidth=0.9, s=52, zorder=6)
    ax.text(x0 - 8.5, y_a_dash + 2.4, "a'", color="#ffffff", fontweight="bold", fontsize=9.5)
    ax.text(x0 - 8.5, y_a - 7.5, "a", color="#ffffff", fontweight="bold", fontsize=9.5)

    loc_a_dash_y = y_a_dash + 2.2 if abs(y_a_dash) > 3.5 else 6.8
    loc_a_y = y_a - 6.5 if abs(y_a) > 3.5 else -10.8
    ax.axhline(y_a_dash, linestyle=":", color="#60a5fa", linewidth=1.0, alpha=0.85)
    ax.axhline(y_a, linestyle=":", color="#60a5fa", linewidth=1.0, alpha=0.85)
    ax.text(min_x + 2.0, loc_a_dash_y, "Locus A'", color="#93c5fd", fontsize=7.5)
    ax.text(min_x + 2.0, loc_a_y, "Locus A", color="#93c5fd", fontsize=7.5)

    is_elementary_no_locus = mode_num in (20, 21, 22, 23)
    is_elementary_no_arcs = mode_num in (18, 19, 20, 21, 22, 23)

    if step_key != "s_base" and not is_elementary_no_locus:
        loc_b_dash_y = y_b_dash + 2.4 if abs(y_b_dash - loc_a_dash_y) > 4.5 else y_b_dash + 8.0
        loc_b_y = y_b - 6.8 if abs(y_b - loc_a_y) > 4.5 else y_b - 12.0
        ax.axhline(y_b_dash, linestyle="-.", color="#3b82f6", linewidth=1.25, alpha=0.95, zorder=2)
        ax.axhline(y_b, linestyle="-.", color="#93c5fd", linewidth=1.25, alpha=0.95, zorder=2)
        ax.text(min_x + 2.0, loc_b_dash_y, "Locus B'", color="#93c5fd", fontsize=8, fontweight="bold")
        ax.text(min_x + 2.0, loc_b_y, "Locus B", color="#93c5fd", fontsize=8, fontweight="bold")

    if step_key in ("s_tl_first", "s_proj_to_locus", "s_arcs", "s_final") and not is_elementary_no_arcs:
        ax.scatter([x_b1_dash, x_b2], [y_b_dash, y_b], color="#ffffff", edgecolors="#3b82f6", linewidth=1.1, s=50, zorder=8)
        ax.text(x_b1_dash + 2.4, y_b_dash + 2.2, "b1'", color="#93c5fd", fontsize=9, fontweight="bold")
        ax.text(x_b2 + 2.4, y_b - 6.8, "b2", color="#ffffff", fontsize=9, fontweight="bold")
        ax.plot([x0, x_b1_dash], [y_a_dash, y_b_dash], color="#93c5fd", linestyle="--", linewidth=1.6, zorder=5)
        ax.plot([x0, x_b2], [y_a, y_b], color="#60a5fa", linestyle="--", linewidth=1.6, zorder=5)

    if step_key in ("s_proj_to_locus", "s_arcs", "s_final") and not is_elementary_no_arcs:
        ax.plot([x_b2, x_b2], [y_a_dash, y_b], linestyle="--", color="#93c5fd", linewidth=1.4, zorder=5)
        ax.plot([x_b1_dash, x_b1_dash], [y_a, y_b_dash], linestyle="--", color="#3b82f6", linewidth=1.4, zorder=5)
        ax.scatter([x_b2], [y_a_dash], color="#93c5fd", s=34, zorder=7)
        ax.scatter([x_b1_dash], [y_a], color="#3b82f6", s=34, zorder=7)
        ax.text(x_b2 + 2.2, y_a_dash + 2.0, "b2'", color="#93c5fd", fontsize=8.5, fontweight="bold")
        ax.text(x_b1_dash + 2.2, y_a - 6.2, "b1", color="#60a5fa", fontsize=8.5, fontweight="bold")

    if step_key in ("s_apparent", "s_arcs", "s_final"):
        ax.plot([x_proj_b, x_proj_b], [y_b, y_b_dash], linestyle="--", color="#60a5fa", linewidth=1.2, zorder=3)
        ax.scatter([x_proj_b, x_proj_b], [y_b_dash, y_b], color="#3b82f6", edgecolors="#ffffff", linewidth=0.9, s=52, zorder=7)
        ax.text(x_proj_b - 7.5, y_b_dash + 2.8, "b'", color="#93c5fd", fontweight="bold", fontsize=9.5)
        ax.text(x_proj_b - 7.5, y_b - 7.5, "b", color="#ffffff", fontweight="bold", fontsize=9.5)

        if mode_num == 9:
            mx = x0 + d["x_m"]
            ax.scatter([mx, mx], [d["y_m_fv"], d["y_m_tv"]], color="#60a5fa", edgecolors="#ffffff", linewidth=0.8, s=42, zorder=8)
            ax.text(mx + 1.8, d["y_m_fv"] + 2.2, "m'", color="#93c5fd", fontsize=8.5, fontweight="bold")
            ax.text(mx + 1.8, d["y_m_tv"] - 5.8, "m", color="#ffffff", fontsize=8.5, fontweight="bold")

        if step_key == "s_apparent":
            ax.plot([x0, x_proj_b], [y_a_dash, y_b_dash], color="#3b82f6", linewidth=2.2, zorder=5)
            ax.plot([x0, x_proj_b], [y_a, y_b], color="#ffffff", linewidth=2.0, zorder=5)

    if step_key in ("s_arcs", "s_final") and not is_elementary_no_arcs and d["dx"] > 1e-4:
        _plot_compass_arc_and_extension(
            ax, cx=x0, cy=y_a_dash, rot_x=x_b2, rot_y=y_a_dash,
            app_x=x_proj_b, app_y=y_b_dash, tl_x=x_b2, tl_y=y_b,
            color="#93c5fd", label_txt="Arc 1", dir_sign=1.0,
        )
        _plot_compass_arc_and_extension(
            ax, cx=x0, cy=y_a, rot_x=x_b1_dash, rot_y=y_a,
            app_x=x_proj_b, app_y=y_b, tl_x=x_b1_dash, tl_y=y_b_dash,
            color="#3b82f6", label_txt="Arc 2", dir_sign=-1.0,
        )

    if step_key == "s_final":
        ax.plot([x0, x_proj_b], [y_a_dash, y_b_dash], color="#3b82f6", linewidth=2.6, label=f"FV (a'b' = {d['fv_len']:.1f})", zorder=6)
        ax.plot([x0, x_proj_b], [y_a, y_b], color="#ffffff", linewidth=2.4, label=f"TV (ab = {d['tv_len']:.1f})", zorder=6)
        if not is_elementary_no_arcs:
            ax.plot([x0, x_b1_dash], [y_a_dash, y_b_dash], color="#93c5fd", linestyle="--", linewidth=1.6, label=f"TL (θ={d['theta_deg']:.1f}°)", zorder=5)
            ax.plot([x0, x_b2], [y_a, y_b], color="#60a5fa", linestyle="--", linewidth=1.6, label=f"TL (φ={d['phi_deg']:.1f}°)", zorder=5)

        if d["dx"] > 1e-4:
            _draw_dim_line(
                ax,
                (x0, 0.0),
                (x_proj_b, 0.0),
                f"Δx = {d['dx']:.1f} mm",
                offset=(0.0, 4.5),
                color="#93c5fd",
            )
        ax.text(
            max_x - 3.0,
            min_y + 3.0,
            f"TL={d['tl']:.1f} | FV={d['fv_len']:.1f} | TV={d['tv_len']:.1f} | α={d['alpha_deg']:.1f}° | β={d['beta_deg']:.1f}°",
            color="#93c5fd",
            fontsize=7.6,
            ha="right",
            va="bottom",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#001033", edgecolor="#3b82f6", alpha=0.9),
            zorder=9,
        )

        if d.get("ht_x_off") is not None and abs(d["ht_x_off"]) <= 2.2 * max(d["tl"], 40.0):
            hx = x0 + d["ht_x_off"]
            hy = d["ht_y_val"]
            ax.plot([x0, hx], [y_a_dash, 0.0], color="#60a5fa", linestyle=":", linewidth=1.2, zorder=4)
            ax.plot([hx, hx], [0.0, hy], color="#60a5fa", linestyle=":", linewidth=1.2, zorder=4)
            ax.scatter([hx, hx], [0.0, hy], color="#93c5fd", s=28, zorder=7)
            ax.text(hx - 4.0, 2.2, "h'", color="#93c5fd", fontsize=8, fontweight="bold")
            ax.text(hx + 1.8, hy - 3.5, "HT", color="#93c5fd", fontsize=8.5, fontweight="bold")

        if d.get("vt_x_off") is not None and abs(d["vt_x_off"]) <= 2.2 * max(d["tl"], 40.0):
            vx = x0 + d["vt_x_off"]
            vy = d["vt_y_val"]
            ax.plot([x0, vx], [y_a, 0.0], color="#ffffff", linestyle=":", linewidth=1.2, zorder=4)
            ax.plot([vx, vx], [0.0, vy], color="#ffffff", linestyle=":", linewidth=1.2, zorder=4)
            ax.scatter([vx, vx], [0.0, vy], color="#ffffff", s=28, zorder=7)
            ax.text(vx - 4.0, -5.8, "v", color="#ffffff", fontsize=8, fontweight="bold")
            ax.text(vx + 1.8, vy + 2.2, "VT", color="#ffffff", fontsize=8.5, fontweight="bold")

        leg = ax.legend(loc="upper right", fontsize=7.5, frameon=True)
        leg.get_frame().set_facecolor("#000000")
        leg.get_frame().set_edgecolor("#3b82f6")
        for text in leg.get_texts():
            text.set_color("#ffffff")

    ax.set_xlim(min_x, max_x)
    ax.set_ylim(min_y, max_y)
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_color("#1d4ed8")
    plt.tight_layout(pad=0.8)
    return fig


try:
    sol = solve_eg_problem(
        mode_num,
        {
            "tl_in": tl_in, "tv_in": tv_in, "fv_in": fv_in,
            "theta_in": theta_in, "phi_in": phi_in,
            "h1": h1, "d1": d1, "h2": h2, "d2": d2,
            "proj_dist": proj_dist, "known_true": known_true, "true_ang": true_ang,
            "known_app": known_app, "app_ang": app_ang,
            "h_mid": h_mid, "d_mid": d_mid, "ratio_m": ratio_m, "ratio_n": ratio_n,
            "ht_dist": ht_dist, "vt_dist": vt_dist, "trace_kind": trace_kind,
            "plane_ang": plane_ang, "quadrant": quadrant,
            "l_ab": l_ab, "bear_ab": bear_ab, "slope_ab": slope_ab,
            "l_ac": l_ac, "bear_ac": bear_ac, "slope_ac": slope_ac,
            "dir_ab": dir_ab, "dir_ac": dir_ac,
        },
    )
except ValueError as error:
    st.error(str(error))
    st.stop()
steps = sol["steps"]

if sol.get("feasibility_note"):
    st.info(sol["feasibility_note"])

# ==============================================================================
# 2. STEP-BY-STEP CONSTRUCTION
# ==============================================================================
st.markdown('<span class="section-badge">Section 2 • Step-by-Step Construction</span>', unsafe_allow_html=True)
st.subheader(f"Individual Drafting Steps ({len(steps)} Steps)")

for idx, (s_key, s_title, s_desc, s_guide) in enumerate(steps, start=1):
    with st.container(border=True):
        st.markdown(f"### Step {idx}: {s_title}")
        st.write(s_desc)
        st.markdown(f'<div class="draw-guide"><strong>Drafting Note:</strong> {s_guide}</div>', unsafe_allow_html=True)
        fig_step = make_step_plot(s_key, sol, zoom_factor=1.0)
        st.pyplot(fig_step, use_container_width=True)
        plt.close(fig_step)

# ==============================================================================
# 3. FINAL ANSWERS + OVERVIEW DIAGRAM
# ==============================================================================
st.markdown('<span class="section-badge">Section 3 • Final Answers & Full Overview</span>', unsafe_allow_html=True)
st.subheader("Final Calculated Results & Projection Diagram")

with st.container(border=True):
    m1, m2 = st.columns(2)
    unit = "km" if sol.get("is_q6") else "mm"
    m1.metric("True Length (TL)", f"{sol['tl']:.2f} {unit}")
    m2.metric("Front / Horiz. View", f"{sol['fv_len']:.2f} {unit}")

    m3, m4 = st.columns(2)
    m3.metric("Top / Plan View", f"{sol['tv_len']:.2f} {unit}")
    m4.metric("True Angles (θ, φ)", f"{sol['theta_deg']:.1f}° , {sol['phi_deg']:.1f}°")

    m5, m6 = st.columns(2)
    m5.metric("Apparent / Slope Angle (α)", f"{sol['alpha_deg']:.2f}°")
    m6.metric("Apparent Angle (β)", f"{sol['beta_deg']:.2f}°")

    st.markdown(
        f"""
        <div class="trace-note">
            <strong>Traces & Summary Notes:</strong><br/>
            - <strong>HT / Elevation:</strong> {sol['ht_text']}<br/>
            - <strong>VT / Plan:</strong> {sol['vt_text']}
        </div>
        """,
        unsafe_allow_html=True,
    )

    final_key = "q6_s5" if sol.get("is_q6") else "s_final"
    final_fig = make_step_plot(final_key, sol, zoom_factor=1.0)
    st.pyplot(final_fig, use_container_width=True)
    plt.close(final_fig)


# ==============================================================================
# 4. WHOLE ASSIGNMENT: DRAWING SHEETS
# ==============================================================================
def solve_text(question):
    mode_name, found = parse_eg_problem(question)
    values = dict(found)
    for name in ("tl", "tv", "fv", "theta", "phi"):
        if name in found:
            values[name + "_in"] = found[name]
    return solve_eg_problem(int(mode_name[:2]), values)


def sheet_plot(d, number):
    fig, ax = plt.subplots(figsize=(11.7, 8.3), facecolor="white")

    def line(p, q, lw=0.8, ls="-"):
        ax.plot([p[0], q[0]], [p[1], q[1]], color="#222", lw=lw, ls=ls)

    def name(p, text):
        ax.plot(*p, ".", color="#222", ms=4)
        ax.annotate(text, p, xytext=(4, 4), textcoords="offset points", fontsize=10)

    def arc(c, p, q):
        r = math.dist(c, p)
        t1 = math.atan2(p[1] - c[1], p[0] - c[0])
        t2 = math.atan2(q[1] - c[1], q[0] - c[0])
        t = np.linspace(t1, t2, 60)
        ax.plot(c[0] + r * np.cos(t), c[1] + r * np.sin(t), color="#555", lw=0.6)

    if d.get("is_q6"):
        q = d["q"]
        size = max(q["l_ab"], q["l_ac"])
        a, b, c = (0, -size), (q["xb"], q["yb"] - size), (q["xc"], q["yc"] - size)
        top = size * 1.3
        a1, b1, c1 = (0, top), (q["xb"], top + q["zb"]), (q["xc"], top + q["zc"])
        c2 = (b[0] - q["bc_horiz"], b[1])
        c21 = (c2[0], c1[1])
        for p, r in ((a, b), (a, c), (b, c), (a1, b1), (a1, c1), (b1, c1)):
            line(p, r, 1.3)
        for p, r in ((a, a1), (b, b1), (c, c1), (c2, c21), (c2, b)):
            line(p, r, 0.5, "--")
        line(b1, c21, 1.3)
        arc(b, c, c2)
        for p, t in ((a, "a"), (b, "b"), (c, "c"), (c2, "c2"), (a1, "a'"),
                     (b1, "b'"), (c1, "c'"), (c21, "c2'")):
            name(p, t)
        line((-size, 0), (size * 1.5, 0), 1)
        answer = f"BC = {d['tl']:.2f} km\nSlope = {d['theta_deg']:.1f}°"
    else:
        ya1, ya, yb1, yb = d["y_a_fv"], d["y_a_tv"], d["y_b_fv"], d["y_b_tv"]
        a1, a = (0, ya1), (0, ya)
        b1, b = (d["dx"], yb1), (d["dx"], yb)
        t1, t2 = (d["tv_len"], yb1), (d["fv_len"], yb)
        p1, p2 = (d["tv_len"], ya), (d["fv_len"], ya1)
        right = max(d["tl"], d["fv_len"], d["tv_len"]) + 15
        for y in (ya1, ya, yb1, yb):
            line((-10, y), (right, y), 0.4)
        for p, r in ((a1, a), (b1, b), (t1, p1), (p2, t2)):
            line(p, r, 0.5)
        line(a1, b1, 1.5)
        line(a, b, 1.5)
        line(a1, t1)
        line(a, t2)
        arc(a1, b1, p2)
        arc(a, b, p1)
        for p, t in ((a1, "a'"), (a, "a"), (b1, "b'"), (b, "b"), (t1, "b1'"),
                     (t2, "b2"), (p1, "b1"), (p2, "b2'")):
            name(p, t)
        left = -25
        for x, y, mark, trace, start in (
                (d["ht_x_off"], d["ht_y_val"], "h'", "h (HT)", a1),
                (d["vt_x_off"], d["vt_y_val"], "v", "v' (VT)", a)):
            if x is not None and abs(x) < 3 * d["tl"]:
                line(start, (x, 0), 0.5, ":")
                line(a if start == a1 else a1, (x, y), 0.5, ":")
                line((x, 0), (x, y), 0.5)
                name((x, 0), mark)
                name((x, y), trace)
                left = min(left, x - 15)
        line((left, 0), (right, 0), 1)
        ax.text(left, 2, "X")
        ax.text(right, 2, "Y")
        answer = (f"TL = {d['tl']:.2f} mm\nθ = {d['theta_deg']:.1f}°\nφ = {d['phi_deg']:.1f}°\n"
                  f"α = {d['alpha_deg']:.1f}°\nβ = {d['beta_deg']:.1f}°\n"
                  f"FV = {d['fv_len']:.1f} mm\nTV = {d['tv_len']:.1f} mm")
    ax.text(0.98, 0.04, answer, transform=ax.transAxes, ha="right", va="bottom",
            bbox=dict(fc="white", ec="#222"))
    ax.text(0.02, 0.96, str(number), transform=ax.transAxes, fontsize=14,
            bbox=dict(boxstyle="circle", fc="white", ec="#222"))
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xticks([])
    ax.set_yticks([])
    return fig


questions = st.session_state.get("questions", [])
if len(questions) > 1:
    from matplotlib.backends.backend_pdf import PdfPages
    st.subheader(f"Assignment Solutions ({len(questions)} Questions)")
    pdf_buffer = io.BytesIO()
    with PdfPages(pdf_buffer) as pdf:
        for number, question in enumerate(questions, start=1):
            with st.container(border=True):
                st.markdown(f"### Question {number}")
                st.write(question)
                try:
                    result = solve_text(question)
                    if result["feasibility_note"]:
                        st.info(result["feasibility_note"])
                    sheet = sheet_plot(result, number)
                    st.pyplot(sheet)
                    pdf.savefig(sheet)
                    plt.close(sheet)
                    with st.expander("Step-by-step construction"):
                        for key, title, description, guide in result["steps"]:
                            st.markdown(f"**{title}**: {description} {guide}")
                except Exception as error:
                    st.error(f"Question {number} could not be solved: {error}")
    st.download_button("Download all drawing sheets (PDF)", pdf_buffer.getvalue(),
                       "assignment_solutions.pdf", "application/pdf")
