import streamlit as st
from agent import run_agent

st.set_page_config(page_title="AgroPilot", page_icon="🌾", layout="wide")

st.title("🌾 AgroPilot")
st.caption("Your AI Farming Assistant | Aap ke khet ka AI Rahnuma")

for key, default in [("messages", []), ("last_tools", []), ("pending", None)]:
    if key not in st.session_state:
        st.session_state[key] = default

EXAMPLES = [
    "Gehun ko pani kab dun?",
    "Kapas ke patte mur rahe hain, kya karun?",
    "Chawal lagane ka behtareen waqt kya hai?",
]

with st.sidebar:
    st.header("📍 Aap ka shehar")
    city = st.text_input("Shehar (English mein likhein)", value="Multan")

    st.header("📷 Patte ki photo")
    uploaded = st.file_uploader("Photo upload karein", type=["jpg", "jpeg", "png"])
    if uploaded:
        st.image(uploaded, caption="Aap ki photo", use_container_width=True)

    st.header("🛠️ Agent ne kya use kiya")
    if st.session_state.last_tools:
        for t in st.session_state.last_tools:
            st.success(t)
    else:
        st.write("Abhi koi tool use nahi hua")

    if st.button("🗑️ Chat clear karein"):
        st.session_state.messages = []
        st.session_state.last_tools = []
        st.rerun()

    st.caption("⚠️ Ye sirf rehnumai hai. Dawai ki miqdaar aur akhiri faisle ke liye apne ilaqe ke agriculture officer se mashwara karein.")

if not st.session_state.messages:
    st.write("Misaal ke sawal (click karein):")
    cols = st.columns(len(EXAMPLES))
    for col, ex in zip(cols, EXAMPLES):
        if col.button(ex, use_container_width=True):
            st.session_state.pending = ex
            st.rerun()

for m in st.session_state.messages:
    st.chat_message(m["role"]).write(m["content"])

typed = st.chat_input("Apna sawal likhein...")
prompt = typed or st.session_state.pending
st.session_state.pending = None

if prompt:
    st.chat_message("user").write(prompt)

    full_prompt = prompt
    if city.strip():
        full_prompt += f"\n(Farmer's city: {city.strip()})"

    image_bytes = uploaded.getvalue() if uploaded else None
    mime_type = uploaded.type if uploaded else None

    with st.spinner("AgroPilot soch raha hai..."):
        answer, used = run_agent(
            full_prompt, image_bytes, mime_type,
            history=st.session_state.messages,
        )

    st.session_state.messages += [
        {"role": "user", "content": prompt},
        {"role": "assistant", "content": answer},
    ]
    st.session_state.last_tools = used
    st.rerun()