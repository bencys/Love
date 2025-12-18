import streamlit as st
import os
import json
from datetime import datetime, date
import uuid

# ----------------------------
# Page setup
# ----------------------------
st.set_page_config(page_title="Couple Diary — Aneesh R L", layout="wide")

# ----------------------------
# 💗 Background hearts + UI styling
# ----------------------------
st.markdown(
    """
    <style>
    .stApp {
        background-image: 
            radial-gradient(circle at 10% 20%, rgba(255,182,193,0.4) 0%, transparent 40%),
            radial-gradient(circle at 80% 30%, rgba(255,105,180,0.35) 0%, transparent 45%),
            radial-gradient(circle at 50% 80%, rgba(255,192,203,0.35) 0%, transparent 40%);
        background-size: cover;
        background-attachment: fixed;
    }

    .stButton>button {
        font-size: 18px;
        padding: 12px 18px;
        border-radius: 12px;
    }

    .stTextInput>div>div>input,
    .stTextArea textarea {
        font-size: 16px;
        border-radius: 10px;
    }

    .block-container {
        padding-top: 1rem;
        padding-bottom: 2rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------
# 🎉 Celebration on first open
# ----------------------------
if "celebrated" not in st.session_state:
    st.session_state.celebrated = True
    st.balloons()

# ----------------------------
# Constants & storage paths
# ----------------------------
DATA_FILE = "data.json"
UPLOAD_DIR = "uploads"
MARRIAGE_DATE = "2025-07-07"

os.makedirs(UPLOAD_DIR, exist_ok=True)

# ----------------------------
# Data helpers
# ----------------------------
def load_data():
    if not os.path.exists(DATA_FILE):
        return {"memories": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {"memories": []}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_memory(data, text, photo_file, memory_date):
    entry = {
        "id": str(uuid.uuid4()),
        "text": text.strip(),
        "photo": None,
        "memory_date": memory_date.isoformat(),
        "created_at": datetime.now().isoformat(timespec="seconds")
    }
    if photo_file:
        filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{photo_file.name}"
        filepath = os.path.join(UPLOAD_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(photo_file.getbuffer())
        entry["photo"] = filepath

    data["memories"].append(entry)
    save_data(data)

def update_memory(data, mem_id, text, photo, mdate, remove_photo=False):
    for m in data["memories"]:
        if m["id"] == mem_id:
            m["text"] = text.strip()
            m["memory_date"] = mdate.isoformat()
            if remove_photo:
                m["photo"] = None
            if photo:
                filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{photo.name}"
                path = os.path.join(UPLOAD_DIR, filename)
                with open(path, "wb") as f:
                    f.write(photo.getbuffer())
                m["photo"] = path
            save_data(data)

def delete_memory(data, mem_id):
    data["memories"] = [m for m in data["memories"] if m["id"] != mem_id]
    save_data(data)

# ----------------------------
# Load data
# ----------------------------
data = load_data()

# ----------------------------
# Header
# ----------------------------
st.title("💕 Couple Diary for Akkusuttu and Bendi")
st.caption(f"💍 Marriage date: {MARRIAGE_DATE}")

if st.button("😊 Click me for happiness"):
    st.success("Ente Swantham akkusuttu, Ente Maatram akkusuttu, Enik venam Akkusuttu,Enik umma terum akkusuttu, Enik paapam terum akkusuttu, enik venama akkusuttu, enik ente akkusuttu. Stay happy together forever! 💖")

# ----------------------------
# Add memory
# ----------------------------
st.header("Add a memory")
with st.form("add_form", clear_on_submit=True):
    text = st.text_area("Write something special 💌", height=120)
    photo = st.file_uploader("Upload a photo 📸", type=["jpg", "jpeg", "png"])
    memory_date = st.date_input("Memory date", value=date.today())
    submit = st.form_submit_button("Save memory")

    if submit:
        if not text.strip() and not photo:
            st.warning("Please add text or a photo.")
        else:
            add_memory(data, text, photo, memory_date)
            st.success("Memory saved 💖")
            st.rerun()

# ----------------------------
# Show memories
# ----------------------------
st.header("Our memories")

memories = sorted(
    data["memories"],
    key=lambda x: x["created_at"],
    reverse=True
)

if not memories:
    st.info("No memories yet. Start your love story 💕")

for mem in memories:
    with st.expander(f"{mem['memory_date']} 💞"):
        st.write(mem["text"])
        if mem["photo"]:
            st.image(mem["photo"], width=360)

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("Edit ✏️", key=f"edit_{mem['id']}"):
                st.session_state[mem["id"]] = True

        with col2:
            if st.button("Delete 🗑️", key=f"del_{mem['id']}"):
                delete_memory(data, mem["id"])
                st.success("Deleted 💔")
                st.rerun()

        with col3:
            if mem["photo"]:
                if st.button("Remove photo ❌", key=f"rm_{mem['id']}"):
                    update_memory(data, mem["id"], mem["text"], None, date.fromisoformat(mem["memory_date"]), True)
                    st.rerun()
