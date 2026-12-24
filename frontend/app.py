import os
import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components
from pyvis.network import Network

st.set_page_config(page_title="Money Mule Detector", page_icon="🕸️", layout="wide")
st.title("Follow the money")
st.write("Groups of accounts with transfers the model scored as risky. "
         "The data is synthetic, and a high score is not proof of fraud.")

@st.cache_data(ttl=600, show_spinner="Waking the server, about a minute...")
def api(path):
    r = requests.get(os.environ["API_URL"].rstrip("/") + path,
                     headers={"X-API-Key": st.secrets["API_KEY"]}, timeout=120)
    r.raise_for_status()
    return r.json()

try:
    rings = api("/rings")
except Exception:
    st.error("Could not reach the backend. Check API_URL and API_KEY, then reload.")
    st.stop()
if not rings:
    st.info("No groups with three or more accounts were found.")
    st.stop()

a, b, c = st.columns(3)
a.metric("Suspicious groups", len(rings))
b.metric("Accounts involved", sum(r["accounts"] for r in rings))
c.metric("Largest group", max(r["accounts"] for r in rings))

labels = {f"Group {r['id']}: {r['accounts']} accounts, score {r['risk']:.2f}": r["id"]
          for r in rings}
choice = st.selectbox("Choose a group (highest score first)", labels)
ring = api(f"/rings/{labels[choice]}")
edges = pd.DataFrame(ring["edges"])

net = Network(height="520px", width="100%", directed=True,
              bgcolor="#101b33", font_color="#e8edf7", cdn_resources="in_line")
senders, receivers = set(edges["sender"]), set(edges["receiver"])
for n in senders | receivers:
    if n in senders and n in receivers:
        color, role = "#ff5c6c", "Passes money on"
    elif n in senders:
        color, role = "#ffb547", "Only sends"
    else:
        color, role = "#4fd1c5", "Only receives"
    net.add_node(n, label=n[-6:], title=f"{n}: {role}", color=color)
for e in ring["edges"]:
    net.add_edge(e["sender"], e["receiver"], color="#6f7fa8",
                 title=f"{e['amount']:,.2f} {e['Payment Currency']}, score {e['risk']:.2f}")

components.html(net.generate_html(), height=540)
st.caption("Red passes money on (possible mule), amber only sends, teal only receives.")
st.dataframe(edges.sort_values("risk", ascending=False),
             hide_index=True, use_container_width=True)
