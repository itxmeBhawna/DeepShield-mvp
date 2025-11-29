import streamlit as st
from PIL import Image, ImageChops, ImageEnhance
import io
import numpy as np
import datetime

# ---------- Basic Deepfake-Heuristic using ELA (Error Level Analysis) ----------
def perform_ela(pil_img, quality=90):
    img_rgb = pil_img.convert("RGB")
    buffer = io.BytesIO()
    img_rgb.save(buffer, "JPEG", quality=quality)
    buffer.seek(0)
    resaved = Image.open(buffer)

    ela_image = ImageChops.difference(img_rgb, resaved)
    extrema = ela_image.getextrema()
    max_diff = max([e[1] for e in extrema])
    if max_diff == 0:
        max_diff = 1

    scale = 255.0 / max_diff
    ela_image = ImageEnhance.Brightness(ela_image).enhance(scale)
    score = max_diff / 255.0
    return ela_image, float(score)


# ---------- Result Interpretation (Improved wording) ----------
def interpret_score(score: float):
    if score < 0.15:
        label = "Low manipulation traces"
        desc = (
            "The ELA analysis did not find strong tampering marks. "
            "NOTE: Fully AI-generated images may also appear clean in this test. "
            "Human verification and advanced AI models are still required."
        )
        level = "LOW RISK (for manipulation only)"
    elif score < 0.30:
        label = "Suspicious - possible manipulation"
        desc = (
            "Moderate editing signatures detected. "
            "Requires expert review and validation with victim sources."
        )
        level = "MEDIUM RISK"
    else:
        label = "High manipulation risk"
        desc = (
            "Strong manipulation signatures detected. "
            "Prioritize for urgent investigation."
        )
        level = "HIGH RISK"
    return label, desc, level


# ---------- Streamlit UI ----------
st.set_page_config(
    page_title="DeepShield – AI Forensic Prototype",
    layout="wide",
    page_icon="🛡️",
)

st.title("🛡️ DeepShield Prototype")
st.subheader("AI-Powered Protection Against Deepfake Abuse (Early Version)")

st.markdown(
    """
This **working prototype** demonstrates a forensic check to assist women facing deepfake abuse.

**Current capabilities:**
- Upload an image → Forensic analysis for *manipulation*
- Risk level output
- Auto-generated incident report for escalation

⚠️ **Disclaimer:**
This prototype does **not yet** reliably detect *fully AI-generated faces*.
It focuses only on **editing detection** in real victim images.
More advanced deepfake detection will be added in future versions.
"""
)

st.sidebar.title("About DeepShield")
st.sidebar.markdown(
"""
**Version:** Prototype 1.0  
**Focus:** Detecting tampering on real photos  
**Limitation:** AI-generated faces may appear genuine

---

### Roadmap:
- GAN-based deepfake detection (faces & voices)
- Video forensics support  
- Social platform auto-reporting
- Legal & mental health support integration  
- Database for repeat offenders

---

### Vision:
Protect women from cyber harm by using the power of AI for good.  
"""
)

uploaded_file = st.file_uploader(
    "Upload an image (JPG/PNG)", type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    pil_img = Image.open(uploaded_file)
    st.image(pil_img, caption="Uploaded Image", use_column_width=True)

    st.divider()
    st.markdown("### 🔍 AI Forensic Test")

    with st.spinner("Analyzing image..."):
        ela_img, score = perform_ela(pil_img)
        label, desc, level = interpret_score(score)

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Manipulation Score (0-1)", f"{score:.2f}")
        st.markdown(f"**Risk Level:** `{level}`")
        st.markdown(f"**AI Observation:** {label}")
        st.info(desc)

    with col2:
        st.markdown("**ELA Artifact Map (Visualization)**")
        st.image(ela_img, caption="Bright spots indicate possible edits", use_column_width=True)

    st.warning(
        "Low manipulation score does **not** guarantee the image is real. "
        "This is only a **first-step check**."
    )

    st.divider()
    st.markdown("### 📝 Auto Incident Report")

    colr1, colr2 = st.columns(2)
    with colr1:
        reporter_name = st.text_input("Victim / Reporter Name", value="Anonymous")
        platform = st.selectbox("Platform", ["Instagram", "WhatsApp", "Telegram", "X (Twitter)", "Facebook", "Other"])
    with colr2:
        contact = st.text_input("Contact Email / Phone", value="")
        content_link = st.text_input("Content Link (optional)", value="")

    description = st.text_area("Brief Incident Description", value="Someone has shared a suspected deepfake image without consent.")

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    report_text = f"""
DeepShield – Forensic Check Report (Prototype)
Generated: {now}

Reporter/Victim: {reporter_name}
Contact: {contact}
Platform: {platform}
Link: {content_link}

Manipulation Score: {score:.2f}
Risk Level: {level}
Observation: {label}

Summary:
{desc}

Incident Details:
{description}

---------------------
DISCLAIMER:
This system currently performs only *forensic manipulation checks*.
AI-generated images may appear genuine in this test.
Further expert validation is required before legal action.
"""

    st.download_button(
        label="⬇️ Download Report (TXT)",
        data=report_text.encode("utf-8"),
        file_name="DeepShield_Report.txt",
        mime="text/plain",
    )

    st.success("Report ready to download. This is a functioning MVP! 💪")
else:
    st.info("Upload an image above to begin analysis.")

