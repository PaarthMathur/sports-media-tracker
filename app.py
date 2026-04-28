import os
import time
from datetime import datetime

import streamlit as st
from PIL import Image

from hashing import get_hash, compare_hashes
from watermark import add_watermark
from database import load_database, ensure_dataset

# -----------------------------------------------------------------------------
# Page setup
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="ARIES | Sports Media Protection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------------------
# Global CSS
# -----------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

:root {
    --bg: #07111f;
    --panel: rgba(15, 23, 42, 0.78);
    --panel-solid: #0f172a;
    --panel-2: #111c32;
    --border: rgba(148, 163, 184, 0.18);
    --text: #e5edf8;
    --muted: #8fa3bd;
    --muted-2: #64748b;
    --brand: #38bdf8;
    --brand-2: #8b5cf6;
    --success: #22c55e;
    --danger: #ef4444;
    --warning: #f59e0b;
}

* { font-family: 'Inter', sans-serif !important; }

.stApp {
    background:
        radial-gradient(circle at 18% 8%, rgba(56, 189, 248, 0.18), transparent 30%),
        radial-gradient(circle at 90% 8%, rgba(139, 92, 246, 0.20), transparent 34%),
        linear-gradient(135deg, #050914 0%, #07111f 45%, #0b1020 100%) !important;
    color: var(--text) !important;
}

.block-container {
    max-width: 1240px !important;
    padding: 2.1rem 3.2rem 2.5rem !important;
}

#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none !important; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: rgba(3, 7, 18, 0.96) !important;
    border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] > div { padding: 0.75rem 0.75rem !important; }

.brand-box {
    padding: 22px 18px 18px;
    border: 1px solid rgba(56, 189, 248, 0.18);
    border-radius: 20px;
    background: linear-gradient(135deg, rgba(56,189,248,0.10), rgba(139,92,246,0.10));
    margin: 10px 4px 18px;
}
.brand-kicker { color: var(--brand); font-size: 11px; font-weight: 800; letter-spacing: 1.8px; text-transform: uppercase; }
.brand-title { color: #ffffff; font-size: 29px; font-weight: 900; letter-spacing: 2px; line-height: 1.1; margin-top: 6px; }
.brand-sub { color: var(--muted); font-size: 12px; line-height: 1.5; margin-top: 8px; }
.sidebar-mini-card {
    margin: 14px 4px 10px;
    padding: 14px;
    border-radius: 16px;
    border: 1px solid var(--border);
    background: rgba(15, 23, 42, 0.70);
}
.sidebar-mini-card div:first-child { color: var(--muted-2); font-size: 11px; text-transform: uppercase; letter-spacing: 1px; font-weight: 800; }
.sidebar-mini-card div:last-child { color: #fff; font-size: 18px; font-weight: 900; margin-top: 4px; }

section[data-testid="stSidebar"] .stButton > button {
    width: 100% !important;
    min-height: 44px !important;
    background: transparent !important;
    color: #b7c7db !important;
    border: 1px solid transparent !important;
    border-radius: 14px !important;
    padding: 0.72rem 1rem !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    text-align: left !important;
    transition: all 0.18s ease !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(56, 189, 248, 0.10) !important;
    border-color: rgba(56, 189, 248, 0.22) !important;
    color: #ffffff !important;
    transform: translateX(2px);
}

/* Buttons */
.stButton > button {
    min-height: 40px !important;
    background: linear-gradient(135deg, #0284c7, #7c3aed) !important;
    color: white !important;
    border: 0 !important;
    border-radius: 12px !important;
    padding: 0.5rem 1rem !important;
    font-weight: 800 !important;
    box-shadow: 0 10px 20px rgba(2, 132, 199, 0.15) !important;
    transition: all 0.16s ease !important;
    white-space: nowrap !important;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 14px 28px rgba(124, 58, 237, 0.20) !important;
}

/* Text inputs and uploader */
.stTextInput label, [data-testid="stFileUploader"] label {
    color: #e5edf8 !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    margin-bottom: 6px !important;
}
.stTextInput input {
    background: rgba(15, 23, 42, 0.86) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 12px !important;
    min-height: 42px !important;
}
[data-testid="stFileUploader"] {
    background: rgba(15, 23, 42, 0.72) !important;
    border: 1px dashed rgba(56, 189, 248, 0.35) !important;
    border-radius: 16px !important;
    padding: 10px !important;
}
[data-testid="stFileUploader"] section {
    background: transparent !important;
    border: 0 !important;
    padding: 10px !important;
}
[data-testid="stFileUploader"] button {
    background: rgba(56,189,248,0.14) !important;
    border: 1px solid rgba(56,189,248,0.32) !important;
    color: #dff7ff !important;
}

/* Typography */
.hero {
    padding: 38px;
    border-radius: 28px;
    border: 1px solid var(--border);
    background:
        linear-gradient(135deg, rgba(15, 23, 42, 0.82), rgba(15, 23, 42, 0.48)),
        radial-gradient(circle at 85% 18%, rgba(56, 189, 248, 0.20), transparent 30%);
    box-shadow: 0 24px 70px rgba(0,0,0,0.28);
    margin-bottom: 24px;
}
.hero-badge {
    display: inline-flex;
    gap: 8px;
    align-items: center;
    color: #bae6fd;
    background: rgba(14, 165, 233, 0.12);
    border: 1px solid rgba(14, 165, 233, 0.24);
    padding: 8px 12px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 900;
    letter-spacing: 0.8px;
    text-transform: uppercase;
}
.hero-title {
    margin-top: 16px;
    color: #ffffff;
    font-size: clamp(38px, 5vw, 68px);
    line-height: 0.98;
    letter-spacing: -2.4px;
    font-weight: 900;
}
.hero-title span {
    background: linear-gradient(90deg, #38bdf8, #a78bfa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero-copy {
    max-width: 820px;
    color: #b7c7db;
    font-size: 17px;
    line-height: 1.75;
    margin-top: 18px;
}
.page-title { color: #fff; font-size: 36px; font-weight: 900; letter-spacing: -1px; margin-bottom: 4px; }
.page-sub { color: var(--muted); font-size: 15px; margin-bottom: 24px; }
.section-title { color: #fff; font-size: 18px; font-weight: 900; margin-bottom: 9px; }
.small-label { color: var(--muted-2); font-size: 11px; font-weight: 900; letter-spacing: 1.1px; text-transform: uppercase; margin-bottom: 7px; }

/* Cards */
.glass-card {
    border: 1px solid var(--border);
    background: var(--panel);
    border-radius: 22px;
    padding: 22px;
    box-shadow: 0 18px 48px rgba(0,0,0,0.20);
    margin-bottom: 18px;
}
.feature-card {
    height: 100%;
    border: 1px solid var(--border);
    background: rgba(15, 23, 42, 0.60);
    border-radius: 20px;
    padding: 20px;
}
.feature-icon { font-size: 24px; margin-bottom: 10px; }
.feature-title { color: #fff; font-size: 16px; font-weight: 900; margin-bottom: 8px; }
.feature-copy { color: var(--muted); font-size: 13px; line-height: 1.6; }
.metric-card {
    border: 1px solid var(--border);
    background: rgba(15, 23, 42, 0.72);
    border-radius: 20px;
    padding: 20px;
    min-height: 120px;
}
.metric-value { color: #fff; font-size: 28px; font-weight: 900; line-height: 1; white-space: nowrap; }
.metric-label { color: var(--muted-2); font-size: 11px; font-weight: 900; letter-spacing: 0.5px; text-transform: uppercase; margin-top: 10px; white-space: nowrap; }
.metric-note { color: var(--muted); font-size: 12px; margin-top: 8px; }

/* Alerts */
.alert {
    border-radius: 16px;
    padding: 15px 16px;
    font-size: 14px;
    line-height: 1.55;
    margin: 12px 0;
}
.alert.info { background: rgba(56, 189, 248, 0.10); border: 1px solid rgba(56, 189, 248, 0.22); color: #c7f0ff; }
.alert.ok { background: rgba(34, 197, 94, 0.10); border: 1px solid rgba(34, 197, 94, 0.22); color: #bbf7d0; }
.alert.danger { background: rgba(239, 68, 68, 0.10); border: 1px solid rgba(239, 68, 68, 0.24); color: #fecaca; }
.alert.warn { background: rgba(245, 158, 11, 0.10); border: 1px solid rgba(245, 158, 11, 0.24); color: #fde68a; }

.hash-box {
    background: rgba(2, 6, 23, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 14px;
    padding: 12px 14px;
    color: #a5b4fc;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace !important;
    font-size: 12px;
    line-height: 1.55;
    word-break: break-all;
}
.registry-row {
    border: 1px solid var(--border);
    background: rgba(15, 23, 42, 0.62);
    border-radius: 18px;
    padding: 14px 16px;
    margin-bottom: 12px;
}
.asset-name { color: #fff; font-weight: 900; font-size: 15px; margin-bottom: 4px; }
.asset-meta { color: var(--muted-2); font-size: 12px; }
.preview-wrap {
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 14px;
    background: rgba(2, 6, 23, 0.40);
    margin: 10px 0 20px;
}
.pill {
    display:inline-block;
    border:1px solid rgba(148,163,184,0.18);
    color:#cbd5e1;
    background:rgba(15,23,42,0.70);
    border-radius:999px;
    padding:6px 10px;
    font-size:12px;
    font-weight:800;
    margin: 4px 6px 4px 0;
}
.footer-custom {
    text-align: center;
    color: #64748b;
    font-size: 12px;
    padding: 28px 0 8px;
}
</style>
""",
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------
def set_page(page_name: str) -> None:
    st.session_state.section = page_name
    st.session_state.preview_asset = None


def safe_open_image(path: str):
    try:
        return Image.open(path).convert("RGB")
    except Exception:
        return None


def asset_count_text(count: int) -> str:
    return "asset" if count == 1 else "assets"


# -----------------------------------------------------------------------------
# State and data
# -----------------------------------------------------------------------------
if "section" not in st.session_state:
    st.session_state.section = "dashboard"
if "preview_asset" not in st.session_state:
    st.session_state.preview_asset = None

ensure_dataset()
db = load_database()

# -----------------------------------------------------------------------------
# Sidebar
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="brand-box">
            <div class="brand-kicker">Hackathon Prototype</div>
            <div class="brand-title">ARIES</div>
            <div class="brand-sub"><b>Automated Rights Intelligence for Event Sports</b><br/>Fingerprint, watermark, verify.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    nav_items = [
        ("dashboard", "Dashboard"),
        ("upload", "Register Content"),
        ("checker", "Verify Content"),
        ("stored", "Asset Registry"),
        ("phash", "How pHash Works"),
    ]
    for key, label in nav_items:
        prefix = "● " if st.session_state.section == key else ""
        if st.button(prefix + label, key=f"nav_{key}"):
            set_page(key)

    st.markdown(
        f"""
        <div class="sidebar-mini-card">
            <div>Protected Assets</div>
            <div>{len(db)}</div>
        </div>
        <div class="sidebar-mini-card">
            <div>Detection Engine</div>
            <div>pHash</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# -----------------------------------------------------------------------------
# Dashboard
# -----------------------------------------------------------------------------
if st.session_state.section == "dashboard":
    st.markdown(
        """
        <div class="hero">
            <div class="hero-badge">Live Prototype • Sports IP Protection</div>
            <div class="hero-title">Protect sports media from <span>unauthorized reuse.</span></div>
            <div class="hero-copy">
                ARIES registers original sports images with watermarking and perceptual hashing, then verifies suspected content against the protected registry. Built for fast ownership proof, duplicate detection, and scalable media monitoring.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"<div class='metric-card'><div class='metric-value'>{len(db)}</div><div class='metric-label'>Protected Assets</div><div class='metric-note'>Stored in local registry</div></div>", unsafe_allow_html=True)
    with m2:
        st.markdown("<div class='metric-card'><div class='metric-value'>pHash</div><div class='metric-label'>Fingerprint Engine</div><div class='metric-note'>Detects visual similarity</div></div>", unsafe_allow_html=True)
    with m3:
        st.markdown("<div class='metric-card'><div class='metric-value'>3-Step</div><div class='metric-label'>Workflow</div><div class='metric-note'>Upload → Hash → Verify</div></div>", unsafe_allow_html=True)
    with m4:
        st.markdown("<div class='metric-card'><div class='metric-value' style='color:#22c55e;'>Active</div><div class='metric-label'>System Status</div><div class='metric-note'>Ready for demo</div></div>", unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    cta1, cta2, cta3 = st.columns([1.2, 1.2, 2.1])
    with cta1:
        if st.button("Register New Asset", key="dash_register"):
            set_page("upload")
            st.rerun()
    with cta2:
        if st.button("View Asset Registry", key="dash_registry"):
            set_page("stored")
            st.rerun()
    with cta3:
        if st.button("Open pHash Explanation", key="dash_phash"):
            set_page("phash")
            st.rerun()

    st.markdown("<br/>", unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">01</div>
            <div class="feature-title">Ownership Registration</div>
            <div class="feature-copy">Upload original sports media, apply ownership watermark, and generate a compact unique visual fingerprint.</div>
        </div>
        """, unsafe_allow_html=True)
    with f2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">02</div>
            <div class="feature-title">Similarity Detection</div>
            <div class="feature-copy">Compare suspected images with registered assets, even after minor edits, compression, or resizing.</div>
        </div>
        """, unsafe_allow_html=True)
    with f3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">03</div>
            <div class="feature-title">Evidence Dashboard</div>
            <div class="feature-copy">Show matched asset, confidence, fingerprint, and proof-ready details in a clean registry view.</div>
        </div>
        """, unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Register Content
# -----------------------------------------------------------------------------
elif st.session_state.section == "upload":
    st.markdown('<div class="page-title">Register Content</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Upload original media, apply ownership watermark, generate fingerprint, and store it in one clean flow.</div>', unsafe_allow_html=True)

    left, right = st.columns([1.05, 1])
    with left:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Asset Details</div>', unsafe_allow_html=True)
        owner = st.text_input("Owner / Organization Name", placeholder="Example: Jaipur Sports Media")
        file = st.file_uploader("Upload original image", type=["jpg", "jpeg", "png"])
        st.markdown(
            "<div class='alert info'>Tip: for best demo impact, use a clear sports/event image. ARIES will create a protected copy with embedded ownership text.</div>",
            unsafe_allow_html=True,
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">What happens after upload?</div>', unsafe_allow_html=True)
        st.markdown("""
        <span class="pill">Watermarking</span>
        <span class="pill">pHash generation</span>
        <span class="pill">Local registry storage</span>
        <span class="pill">Duplicate verification ready</span>
        <div class="alert ok">This keeps the demo simple, understandable, and judge-friendly.</div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    if file:
        original = Image.open(file).convert("RGB")
        wm_text = owner.strip() if owner.strip() else "ARIES PROTECTED"
        protected = add_watermark(original.copy(), text=wm_text)
        hash_val = get_hash(protected)

        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Protection Preview</div>', unsafe_allow_html=True)
        p1, p2, p3 = st.columns([1, 1, 1.15])
        with p1:
            st.markdown('<div class="small-label">Original Image</div>', unsafe_allow_html=True)
            st.image(original, width=250)
        with p2:
            st.markdown('<div class="small-label">Watermarked Output</div>', unsafe_allow_html=True)
            st.image(protected, width=250)
        with p3:
            st.markdown('<div class="small-label">Generated Fingerprint</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="hash-box">{hash_val}</div>', unsafe_allow_html=True)
            st.caption("This fingerprint is used later to detect matching or modified versions.")
            if st.button("Register Protected Asset", key="register_asset_btn"):
                with st.spinner("Creating protected asset..."):
                    time.sleep(0.35)
                    safe_name = os.path.basename(file.name)
                    protected.save(os.path.join("dataset", safe_name))
                st.success("Asset registered successfully. Open Asset Registry to preview it.")
        st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Verify Content
# -----------------------------------------------------------------------------
elif st.session_state.section == "checker":
    st.markdown('<div class="page-title">Verify Content</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Upload suspected content and compare it with the protected media registry.</div>', unsafe_allow_html=True)

    check_file = st.file_uploader("Upload suspected image", type=["jpg", "jpeg", "png"], key="checker_file")

    if not check_file:
        st.markdown("<div class='glass-card'><div class='alert info'>Upload an image to start scanning. The system will generate its pHash and compare it against registered assets.</div></div>", unsafe_allow_html=True)
    else:
        check_img = Image.open(check_file).convert("RGB")
        check_hash = get_hash(check_img)

        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        c1, c2 = st.columns([1, 1.5])
        with c1:
            st.markdown('<div class="small-label">Suspected Content</div>', unsafe_allow_html=True)
            st.image(check_img, width=280)
        with c2:
            st.markdown('<div class="small-label">Query Fingerprint</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="hash-box">{check_hash}</div>', unsafe_allow_html=True)

            if len(db) == 0:
                st.markdown("<div class='alert warn'>Registry is empty. Register original media first.</div>", unsafe_allow_html=True)
            else:
                best_match = None
                best_diff = 999
                with st.spinner("Scanning protected registry..."):
                    time.sleep(0.45)
                    for fname, data in db.items():
                        is_match, diff = compare_hashes(check_hash, data["hash"], threshold=5)
                        if diff < best_diff:
                            best_diff = diff
                            best_match = (fname, data, is_match, diff)

                fname, data, is_match, diff = best_match
                confidence = max(0, min(100, 100 - diff * 10))

                if is_match:
                    st.markdown(
                        f"""
                        <div class="alert danger">
                            <b>Unauthorized usage likely detected.</b><br/>
                            Matched asset: <b>{fname}</b><br/>
                            Similarity confidence: <b>{confidence}%</b> | Hash difference: <b>{diff}</b>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f"""
                        <div class="alert ok">
                            <b>No protected match found.</b><br/>
                            Closest asset: <b>{fname}</b><br/>
                            Similarity confidence: <b>{confidence}%</b> | Hash difference: <b>{diff}</b>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
        st.markdown('</div>', unsafe_allow_html=True)

        if len(db) > 0 and best_match:
            matched_img = safe_open_image(best_match[1]["path"])
            if matched_img:
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                st.markdown('<div class="section-title">Closest Registry Asset</div>', unsafe_allow_html=True)
                st.image(matched_img, width=300)
                st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Asset Registry
# -----------------------------------------------------------------------------
elif st.session_state.section == "stored":
    st.markdown('<div class="page-title">Asset Registry</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-sub">{len(db)} protected {asset_count_text(len(db))} stored for verification.</div>', unsafe_allow_html=True)

    if len(db) == 0:
        st.markdown("<div class='glass-card'><div class='alert info'>No protected assets yet. Register your first asset to make the registry live.</div></div>", unsafe_allow_html=True)
        if st.button("Register First Asset", key="empty_register"):
            set_page("upload")
            st.rerun()
    else:
        for idx, (fname, data) in enumerate(db.items(), start=1):
            st.markdown('<div class="registry-row">', unsafe_allow_html=True)
            r1, r2, r3 = st.columns([0.6, 3.4, 4.8])
            with r1:
                st.markdown(f"<div class='asset-name'>#{idx}</div>", unsafe_allow_html=True)
            with r2:
                st.markdown(f"<div class='asset-name'>{fname}</div><div class='asset-meta'>Protected media asset</div>", unsafe_allow_html=True)
            with r3:
                st.markdown(f"<div class='hash-box'>{data['hash']}</div>", unsafe_allow_html=True)
            b1, b2, _ = st.columns([1.6, 2.0, 4.4])
            with b1:
                if st.button("Preview", key=f"preview_{fname}_{idx}"):
                    st.session_state.preview_asset = None if st.session_state.preview_asset == fname else fname
            with b2:
                if st.button("Explain pHash", key=f"explain_{fname}_{idx}"):
                    set_page("phash")
                    st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

            if st.session_state.preview_asset == fname:
                img = safe_open_image(data["path"])
                st.markdown('<div class="preview-wrap">', unsafe_allow_html=True)
                if img:
                    st.image(img, width=320)
                else:
                    st.warning("Preview unavailable for this asset path.")
                st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# pHash explanation page
# -----------------------------------------------------------------------------
elif st.session_state.section == "phash":
    st.markdown('<div class="page-title">How pHash Works</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">A judge-friendly explanation of the fingerprinting logic behind ARIES.</div>', unsafe_allow_html=True)

    st.markdown(
        """
        <div class="glass-card">
            <div class="section-title">Core Idea</div>
            <div class="alert info">
                A normal file hash changes completely if one pixel changes. Perceptual hashing is different: it creates a fingerprint based on how the image visually looks. That makes it useful for detecting reposts, resized copies, compressed images, and slightly edited versions.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    s1, s2, s3, s4 = st.columns(4)
    with s1:
        st.markdown("<div class='feature-card'><div class='feature-icon'>1</div><div class='feature-title'>Normalize</div><div class='feature-copy'>Image is converted into a simpler standard form for fair comparison.</div></div>", unsafe_allow_html=True)
    with s2:
        st.markdown("<div class='feature-card'><div class='feature-icon'>2</div><div class='feature-title'>Fingerprint</div><div class='feature-copy'>A compact perceptual hash is generated from visual patterns.</div></div>", unsafe_allow_html=True)
    with s3:
        st.markdown("<div class='feature-card'><div class='feature-icon'>3</div><div class='feature-title'>Compare</div><div class='feature-copy'>The suspected image hash is compared with stored protected hashes.</div></div>", unsafe_allow_html=True)
    with s4:
        st.markdown("<div class='feature-card'><div class='feature-icon'>4</div><div class='feature-title'>Flag</div><div class='feature-copy'>Low hash difference means the content is visually similar and may be unauthorized.</div></div>", unsafe_allow_html=True)

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Prototype Workflow</div>', unsafe_allow_html=True)
    st.code(
        """Owner uploads original image
        ↓
ARIES adds watermark
        ↓
ARIES generates perceptual hash
        ↓
Hash + image path stored in registry
        ↓
Suspected image uploaded
        ↓
New pHash generated and compared
        ↓
Match result + confidence shown""",
        language="text",
    )
    st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Footer
# -----------------------------------------------------------------------------
st.markdown(
    f"<div class='footer-custom'>ARIES — Automated Rights Intelligence for Event Sports • Demo build generated {datetime.now().strftime('%d %b %Y')}</div>",
    unsafe_allow_html=True,
)
