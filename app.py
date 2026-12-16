
import streamlit as st
import requests
import json
import time
from datetime import datetime

st.set_page_config(
    page_title="PulseAPI",
    page_icon="⚡",
    layout="wide"
)

# ---------- DESIGN ----------
st.markdown("""
<style>
.stApp {
    background: #090d18;
    color: #f1f5f9;
}
[data-testid="stSidebar"] {
    background: #111827;
}
h1, h2, h3 {
    color: #ffffff;
}
div.stButton > button {
    background: #7657ff;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}
div.stButton > button:hover {
    background: #927aff;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ---------- SESSION STATE ----------
if "history" not in st.session_state:
    st.session_state.history = []

if "response" not in st.session_state:
    st.session_state.response = None

# ---------- HEADER ----------
st.title("⚡ PulseAPI")
st.caption("Send requests. Inspect responses. Understand APIs.")

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("## 🧪 API Workspace")
    st.markdown("---")
    st.markdown("### Quick Guide")
    st.write("1. Choose an HTTP method.")
    st.write("2. Enter an API endpoint.")
    st.write("3. Add headers or JSON body.")
    st.write("4. Send and inspect the response.")
    st.markdown("---")
    st.caption("PulseAPI | Developer Toolkit")

# ---------- REQUEST BUILDER ----------
st.markdown("## 🔌 Request Builder")

col1, col2 = st.columns([1, 4])

with col1:
    method = st.selectbox(
        "HTTP Method",
        ["GET", "POST", "PUT", "PATCH", "DELETE"]
    )

with col2:
    url = st.text_input(
        "API Endpoint",
        placeholder="https://jsonplaceholder.typicode.com/posts"
    )

with st.expander("⚙️ Advanced Request Settings", expanded=True):
    headers_text = st.text_area(
        "Request Headers (JSON)",
        value='{\n  "Accept": "application/json"\n}',
        height=100
    )

    body_text = ""
    if method in ["POST", "PUT", "PATCH"]:
        body_text = st.text_area(
            "JSON Request Body",
            value='{\n  "title": "Hello PulseAPI",\n  "body": "Testing an API request",\n  "userId": 1\n}',
            height=150
        )

    timeout = st.slider(
        "Request Timeout (seconds)",
        min_value=5,
        max_value=60,
        value=15
    )

# ---------- SEND REQUEST ----------
if st.button("🚀 Send Request", use_container_width=True):

    if not url.strip():
        st.warning("Please enter an API endpoint.")

    elif not url.strip().lower().startswith(("https://", "http://")):
        st.warning("Enter a valid HTTP or HTTPS URL.")

    else:
        try:
            headers = json.loads(headers_text)

            if not isinstance(headers, dict):
                raise ValueError("Headers must be a JSON object.")

            body = None

            if method in ["POST", "PUT", "PATCH"]:
                body = json.loads(body_text)

            with st.spinner("Sending your API request..."):
                start = time.perf_counter()

                response = requests.request(
                    method=method,
                    url=url.strip(),
                    headers=headers,
                    json=body,
                    timeout=timeout
                )

                elapsed = (time.perf_counter() - start) * 1000

            try:
                response_data = response.json()
                formatted_response = json.dumps(
                    response_data,
                    indent=4,
                    ensure_ascii=False
                )
                is_json = True
            except ValueError:
                formatted_response = response.text
                is_json = False

            st.session_state.response = {
                "method": method,
                "url": url.strip(),
                "status": response.status_code,
                "time": round(elapsed, 2),
                "size": len(response.content),
                "body": formatted_response,
                "is_json": is_json,
                "headers": dict(response.headers)
            }

            st.session_state.history.insert(0, {
                "Time": datetime.now().strftime("%H:%M:%S"),
                "Method": method,
                "URL": url.strip(),
                "Status": response.status_code,
                "Time (ms)": round(elapsed, 2)
            })

            st.success("Request completed!")

        except json.JSONDecodeError:
            st.error("Invalid JSON. Check your headers or request body.")

        except requests.exceptions.Timeout:
            st.error("Request timed out. Try increasing the timeout.")

        except requests.exceptions.RequestException as e:
            st.error(f"Request failed: {e}")

        except (ValueError, TypeError) as e:
            st.error(f"Invalid request settings: {e}")

# ---------- RESPONSE INSPECTOR ----------
if st.session_state.response:

    data = st.session_state.response

    st.markdown("---")
    st.markdown("## 📡 Response Inspector")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Status Code", data["status"])
    c2.metric("Response Time", f'{data["time"]} ms')
    c3.metric("Response Size", f'{data["size"]:,} bytes')
    c4.metric("Method", data["method"])

    if 200 <= data["status"] < 300:
        st.success("Request successful!")
    elif data["status"] >= 400:
        st.error("The server returned an error response.")
    else:
        st.info("Response received.")

    response_tab, headers_tab = st.tabs([
        "📄 Response Body",
        "📋 Response Headers"
    ])

    with response_tab:
        st.code(data["body"], language="json" if data["is_json"] else "text")

        st.download_button(
            "⬇️ Download Response",
            data["body"],
            file_name="pulseapi_response.json" if data["is_json"] else "pulseapi_response.txt"
        )

    with headers_tab:
        st.json(data["headers"])

# ---------- REQUEST HISTORY ----------
st.markdown("---")
st.markdown("## 🕘 Request History")

if st.session_state.history:

    st.dataframe(
        st.session_state.history,
        use_container_width=True,
        hide_index=True
    )

    history_json = json.dumps(
        st.session_state.history,
        indent=4
    )

    st.download_button(
        "⬇️ Export History",
        history_json,
        file_name="pulseapi_history.json",
        mime="application/json"
    )

    if st.button("🗑️ Clear History"):
        st.session_state.history = []
        st.rerun()

else:
    st.info("No requests yet. Send your first API request!")

# ---------- FOOTER ----------
st.markdown("---")
st.caption("PulseAPI • Built for developers.")
