"""Streamlit page for the live Week 1 /ask API.

Run:
  streamlit run streamlit_app.py
"""

import json

import httpx
import streamlit as st

DEFAULT_API_URL = "https://ai-internship-aifx.onrender.com"
DEFAULT_QUESTION = "Explain AI agents in simple terms."
MODELS = ["gpt-4o", "gpt-4o-mini", "o3-mini"]


def build_payload(question: str, model: str | None, force_bad: bool) -> dict:
    payload: dict = {"question": question}
    if model:
        payload["model"] = model
    if force_bad:
        payload["force_bad"] = True
    return payload


def call_ask(base_url: str, payload: dict) -> tuple[int, dict | str]:
    try:
        response = httpx.post(
            f"{base_url.rstrip('/')}/ask",
            json=payload,
            timeout=120.0,
        )
    except httpx.ConnectError:
        return 0, {"error": f"Cannot reach {base_url}."}
    except httpx.HTTPError as exc:
        return 0, {"error": str(exc)}

    try:
        return response.status_code, response.json()
    except json.JSONDecodeError:
        return response.status_code, response.text


st.set_page_config(page_title="Week 1 /ask", layout="wide")
st.title("Week 1 — Ask")
st.caption("Sends a question to the live Render API and shows the structured response.")

api_url = st.sidebar.text_input("API base URL", DEFAULT_API_URL)
model = st.sidebar.selectbox("Model", ["(default)"] + MODELS)
force_bad = st.sidebar.checkbox("force_bad (break schema on attempt 1)", value=False)

question = st.text_area("Question", DEFAULT_QUESTION, height=100)
selected_model = None if model == "(default)" else model
payload = build_payload(question.strip(), selected_model, force_bad)

st.code(
    "curl -s -X POST "
    f"{api_url.rstrip('/')}/ask "
    '-H "Content-Type: application/json" '
    f"-d '{json.dumps(payload)}'",
    language="bash",
)

if st.button("Ask", type="primary", disabled=not question.strip()):
    with st.spinner("Calling /ask..."):
        status, data = call_ask(api_url, payload)
    if status:
        st.markdown(f"**HTTP {status}**")
    if isinstance(data, dict) and isinstance(data.get("answer"), dict):
        answer = data["answer"]
        st.subheader("Answer")
        st.write(answer.get("answer", ""))
        cols = st.columns(4)
        cols[0].metric("Confidence", answer.get("confidence", "—"))
        cols[1].metric("Tokens", data.get("tokens_used", "—"))
        cols[2].metric("Latency (ms)", data.get("latency_ms", "—"))
        cols[3].metric("Cost (USD)", data.get("cost_usd", "—"))
    st.subheader("Response JSON")
    st.json(data)
