import streamlit as st
import fitz  # PyMuPDF
from PIL import Image
import io
import os

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="🖨️ Fit to Paper",
    page_icon="🖨️",
    layout="centered",
)

st.markdown("""
<style>
    .info-box {
        background: #f0f4ff;
        border-left: 4px solid #4f6ef7;
        padding: 10px 16px;
        border-radius: 6px;
        margin: 8px 0;
        font-size: 0.95rem;
    }
    .scale-good  { color: #1a7a4a; font-weight: 700; }
    .scale-large { color: #b06000; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────────────────
MM_PER_INCH = 25.4
PT_PER_MM   = 72 / MM_PER_INCH

PAPER_SIZES_MM = {
    "A0  (841 × 1189 mm)": (841,  1189),
    "A1  (594 × 841 mm)":  (594,   841),
    "A2  (420 × 594 mm)":  (420,   594),
    "A3  (297 × 420 mm)":  (297,   420),
    "A4  (210 × 297 mm)":  (210,   297),
    "A5  (148 × 210 mm)":  (148,   210),
    "100 × 70 cm":         (1000,  700),
    "90 × 60 cm":          (900,   600),
    "70 × 50 cm":          (700,   500),
    "60 × 40 cm":          (600,   400),
    "מותאם אישית ✏️":       None,
}

# ── Helpers ───────────────────────────────────────────────────────────────────

def to_mm(value: float, unit: str) -> float:
    if unit == "מ\"מ (mm)":   return value
    if unit == "ס\"מ (cm)":   return value * 10
    if unit == "אינץ' (in)":  return value * MM_PER_INCH
    return value


def mm_to_pt(mm: float) -> float:
    return mm * PT_PER_MM


def get_src_size_mm(file_bytes, is_pdf, dpi=96):
    if is_pdf:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        r = doc[0].rect
        return r.width / PT_PER_MM, r.height / PT_PER_MM, len(doc)
    else:
        img = Image.open(io.BytesIO(file_bytes))
        dpi_info = img.info.get("dpi", (dpi, dpi))
        d = float(dpi_info[0]) if hasattr(dpi_info, '__getitem__') else float(dpi)
        return img.width / d * MM_PER_INCH, img.height / d * MM_PER_INCH, 1


def scale_to_fit(sw, sh, tw, th, orientation):
    if orientation == "אוטומטי 🔄":
        sp = min(tw / sw, th / sh)
        sl = min(th / sw, tw / sh)
        if sl > sp:
            tw, th = th, tw
        scale = min(tw / sw, th / sh)
    elif orientation == "לרוחב 🖼️":
        if tw < th: tw, th = th, tw
        scale = min(tw / sw, th / sh)
    else:  # לאורך
        if tw > th: tw, th = th, tw
        scale = min(tw / sw, th / sh)
    return tw, th, scale


def build_pdf(file_bytes, is_pdf, tw_mm, th_mm, orientation, center, dpi=96):
    src_w, src_h, _ = get_src_size_mm(file_bytes, is_pdf, dpi)
    pw, ph, scale   = scale_to_fit(src_w, src_h, tw_mm, th_mm, orientation)

    out   = fitz.open()
    pw_pt = mm_to_pt(pw)
    ph_pt = mm_to_pt(ph)
    iw_pt = mm_to_pt(src_w * scale)
    ih_pt = mm_to_pt(src_h * scale)
    x0    = (pw_pt - iw_pt) / 2 if center else 0
    y0    = (ph_pt - ih_pt) / 2 if center else 0
    rect  = fitz.Rect(x0, y0, x0 + iw_pt, y0 + ih_pt)

    if is_pdf:
        src = fitz.open(stream=file_bytes, filetype="pdf")
        for i in range(len(src)):
            pg = out.new_page(width=pw_pt, height=ph_pt)
            pg.show_pdf_page(rect, src, i)
    else:
        img = Image.open(io.BytesIO(file_bytes))
        buf = io.BytesIO()
        fmt = "PNG" if img.mode in ("RGBA", "LA", "P") else "JPEG"
        if img.mode == "P":
            img = img.convert("RGBA")
        img.save(buf, format=fmt)
        buf.seek(0)
        pg = out.new_page(width=pw_pt, height=ph_pt)
        pg.insert_image(rect, stream=buf.read())

    out_buf = io.BytesIO()
    out.save(out_buf)
    out_buf.seek(0)
    return out_buf.read(), pw, ph, scale


# ── UI ────────────────────────────────────────────────────────────────────────
st.title("🖨️ Fit to Paper")
st.caption("העלה קובץ, בחר גודל נייר יעד — קבל PDF מוכן להדפסה.")
st.divider()

# ── STEP 1: Upload ─────────────────────────────────────────────────────────────
st.subheader("1️⃣  העלאת קובץ")
uploaded = st.file_uploader(
    "PDF או תמונה",
    type=["pdf", "png", "jpg", "jpeg", "webp", "tiff", "bmp"],
    label_visibility="collapsed",
)

dpi = 96
if uploaded:
    file_bytes = uploaded.read()
    is_pdf     = uploaded.name.lower().endswith(".pdf")

    if not is_pdf:
        dpi = st.number_input(
            "🔍 DPI של התמונה (ברירת מחדל 96)",
            min_value=72, max_value=600, value=96, step=1,
        )

    sw, sh, pages = get_src_size_mm(file_bytes, is_pdf, dpi)
    label = (
        f"{'📄 PDF' if is_pdf else '🖼️ תמונה'}: <b>{uploaded.name}</b>  |  "
        f"גודל: <b>{sw:.1f} × {sh:.1f} מ\"מ</b>"
    )
    if is_pdf and pages > 1:
        label += f"  |  {pages} עמודים"
    st.markdown(f'<div class="info-box">{label}</div>', unsafe_allow_html=True)

    st.divider()

    # ── STEP 2: Target size ────────────────────────────────────────────────────
    st.subheader("2️⃣  גודל נייר יעד")
    paper_choice = st.selectbox("בחר גודל נייר", list(PAPER_SIZES_MM.keys()), label_visibility="collapsed")

    if PAPER_SIZES_MM[paper_choice] is not None:
        tw_mm, th_mm = PAPER_SIZES_MM[paper_choice]
        st.caption(f"גודל: {tw_mm} × {th_mm} מ\"מ")
    else:
        unit = st.radio(
            "יחידות מידה",
            ["מ\"מ (mm)", "ס\"מ (cm)", "אינץ' (in)"],
            horizontal=True,
        )
        col_a, col_b = st.columns(2)
        defaults = {
            "מ\"מ (mm)":   (1000, 700),
            "ס\"מ (cm)":   (100,  70),
            "אינץ' (in)":  (39.4, 27.6),
        }
        dw, dh = defaults[unit]
        unit_label = unit.split()[0]
        w_in = col_a.number_input(f"רוחב ({unit_label})", min_value=0.1, value=float(dw), step=1.0)
        h_in = col_b.number_input(f"גובה ({unit_label})",  min_value=0.1, value=float(dh), step=1.0)
        tw_mm = to_mm(w_in, unit)
        th_mm = to_mm(h_in, unit)

    st.divider()

    # ── STEP 3: Options ────────────────────────────────────────────────────────
    st.subheader("3️⃣  הגדרות")
    col1, col2 = st.columns(2)
    orientation = col1.selectbox("כיוון הדף", ["אוטומטי 🔄", "לאורך 📄", "לרוחב 🖼️"])
    center      = col2.checkbox("מרכז תוכן על הדף", value=True)

    _, _, scale = scale_to_fit(sw, sh, tw_mm, th_mm, orientation)
    pct  = scale * 100
    css  = "scale-good" if pct <= 100 else "scale-large"
    word = "מוגדל ⬆️" if pct > 101 else ("מוקטן ⬇️" if pct < 99 else "1:1 ✅")
    st.markdown(
        f'<div class="info-box">📏 קנה מידה: <span class="{css}">{pct:.1f}%</span>  '
        f'({sw:.0f}×{sh:.0f} מ\"מ → {sw*scale:.0f}×{sh*scale:.0f} מ\"מ) — {word}</div>',
        unsafe_allow_html=True,
    )

    st.divider()

    # ── STEP 4: Convert & Download ─────────────────────────────────────────────
    if st.button("⚡ המר והורד PDF", type="primary", use_container_width=True):
        with st.spinner("ממיר..."):
            try:
                result, pw, ph, s = build_pdf(
                    file_bytes, is_pdf, tw_mm, th_mm, orientation, center, dpi
                )
                out_name = os.path.splitext(uploaded.name)[0] + "_scaled.pdf"
                st.success(
                    f"✅ הקובץ מוכן!  |  נייר: {pw:.0f}×{ph:.0f} מ\"מ  |  קנה מידה: {s*100:.1f}%"
                )
                st.download_button(
                    label="⬇️ הורד PDF",
                    data=result,
                    file_name=out_name,
                    mime="application/pdf",
                    use_container_width=True,
                )
            except Exception as e:
                st.error(f"שגיאה בעיבוד: {e}")

else:
    st.markdown("""
    #### כיצד זה עובד?
    1. **העלה** — PDF או תמונה (PNG, JPG, WEBP, TIFF…)
    2. **בחר גודל** — A0–A5, גדלים מיוחדים, או הזן ב-מ"מ / ס"מ / אינץ'
    3. **המר** — הקובץ מותאם לנייר בדיוק כמו *Fit to Paper*
    4. **הורד** — PDF מוכן להדפסה ישירות
    """)
