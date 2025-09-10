import streamlit as st
from transformers import pipeline
from ibm_watson import TextToSpeechV1
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
import tempfile

st.set_page_config(page_title="EchoVerse Audiobook", page_icon="🎧", layout="wide")
st.title("🎧 EchoVerse - Next-Gen AI Audiobook")

# ---- IBM Watson TTS Setup ----
API_KEY = "your-ibm-api-key"       # Replace with IBM Cloud API Key
SERVICE_URL = "your-service-url"   # Replace with IBM TTS service URL

authenticator = IAMAuthenticator(API_KEY)
tts = TextToSpeechV1(authenticator=authenticator)
tts.set_service_url(SERVICE_URL)

# ---- Upload Book ----
uploaded_file = st.file_uploader("📂 Upload your book (TXT for demo)", type=["txt"])

# ---- Narration Settings ----
st.sidebar.header("🎙️ Narration Settings")
voice_choice = st.sidebar.selectbox("Select Narrator Voice", 
                                    ["en-US_AllisonV3Voice", "en-US_MichaelV3Voice", "en-GB_KateV3Voice"])
style = st.sidebar.selectbox("Narration Style", ["Default", "Dramatic", "Calm", "Excited"])
target_lang = st.sidebar.selectbox("Convert Language", ["None", "English", "Spanish", "French", "German"])

# ---- Processing ----
if uploaded_file:
    text = uploaded_file.read().decode("utf-8")
    st.text_area("📖 Preview", text[:1000], height=200)

    if st.button("🎙️ Generate Audiobook"):
        # (Optional) Translation
        if target_lang != "None" and target_lang != "English":
            translator = pipeline("translation", model="Helsinki-NLP/opus-mt-en-es")  # example English->Spanish
            text = translator(text[:500])[0]['translation_text']

        # ---- TTS Conversion ----
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            audio = tts.synthesize(
                text[:1000],  # first 1000 chars for demo
                voice=voice_choice,
                accept="audio/mp3"
            ).get_result().content
            fp.write(audio)
            st.audio(fp.name, format="audio/mp3")
            st.success("✅ Audiobook generated!")
