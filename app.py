import streamlit as st
import json
import os
from fpdf import FPDF

# --- 1. SETUP & DATA PERSISTENCE ---
st.set_page_config(page_title="My Master Resume", layout="wide")
DATA_FILE = "resume_master_data.json"
IMAGE_DIR = "saved_images"
IMAGE_PATH = os.path.join(IMAGE_DIR, "profile_pic.png")

# Password - CHANGE THIS to whatever you want!
ADMIN_PASSWORD = "twin" 

if not os.path.exists(IMAGE_DIR):
    os.makedirs(IMAGE_DIR)

sections = ["Education", "Work Experience", "Extra-Curricular", "Volunteer Experience", "Skills", "Achievements", "Certifications", "Hobbies", "References"]

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_data():
    data_to_save = {
        "profile": st.session_state.profile,
        "lists": {sec: st.session_state[f"list_{sec}"] for sec in sections}
    }
    with open(DATA_FILE, "w") as f:
        json.dump(data_to_save, f)

saved_info = load_data()

if "profile" not in st.session_state:
    st.session_state.profile = saved_info.get("profile", {
        "first": "", "last": "", "email": "", "phone": "", 
        "address": "", "city": "", "prov": "", "zip": "", "obj": ""
    })

for sec in sections:
    if f"list_{sec}" not in st.session_state:
        st.session_state[f"list_{sec}"] = saved_info.get("lists", {}).get(sec, [])

# --- 2. PDF ENGINE ---
def create_pdf():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, f"{st.session_state.profile['first']} {st.session_state.profile['last']}".upper(), ln=True, align='C')
    pdf.set_font("Arial", size=10)
    pdf.cell(0, 5, f"{st.session_state.profile['email']} | {st.session_state.profile['phone']}", ln=True, align='C')
    pdf.cell(0, 5, f"{st.session_state.profile['address']}, {st.session_state.profile['city']}, {st.session_state.profile['prov']}", ln=True, align='C')
    pdf.ln(10)
    
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "OBJECTIVE", ln=True)
    pdf.set_font("Arial", size=11)
    pdf.multi_cell(0, 5, st.session_state.profile['obj'])
    pdf.ln(5)

    for sec in sections:
        if st.session_state[f"list_{sec}"]:
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(0, 10, sec.upper(), ln=True)
            for item in st.session_state[f"list_{sec}"]:
                pdf.set_font("Arial", 'B', 10)
                pdf.cell(0, 5, f"• {item['name']}", ln=True)
                pdf.set_font("Arial", size=10)
                pdf.multi_cell(0, 5, item['desc'])
                pdf.ln(2)
    return pdf.output(dest="S").encode("latin-1")

# --- 3. SIDEBAR (The Locked Editor) ---
with st.sidebar:
    st.title("🔒 Admin Login")
    pwd_input = st.text_input("Enter Password to Edit", type="password")
    
    if pwd_input == ADMIN_PASSWORD:
        st.success("Welcome back, Twin!")
        st.divider()
        st.title("📝 Resume Editor")
        
        img_file = st.file_uploader("Upload Profile Picture", type=['jpg', 'png'])
        if img_file:
            with open(IMAGE_PATH, "wb") as f:
                f.write(img_file.getbuffer())
            st.success("Photo saved!")
        
        with st.expander("👤 Contact Information"):
            st.session_state.profile['first'] = st.text_input("First Name", st.session_state.profile['first'])
            st.session_state.profile['last'] = st.text_input("Last Name", st.session_state.profile['last'])
            st.session_state.profile['email'] = st.text_input("Email", st.session_state.profile['email'])
            st.session_state.profile['phone'] = st.text_input("Phone Number", st.session_state.profile['phone'])
            st.session_state.profile['address'] = st.text_input("Street Address", st.session_state.profile['address'])
            st.session_state.profile['city'] = st.text_input("City", st.session_state.profile['city'])
            st.session_state.profile['prov'] = st.text_input("Province", st.session_state.profile['prov'])
            st.session_state.profile['zip'] = st.text_input("Postal Code", st.session_state.profile['zip'])
            if st.button("Save Contact Info"):
                save_data()
                st.success("Contact Saved!")

        with st.expander("🎯 Objective"):
            st.session_state.profile['obj'] = st.text_area("Your Objective", st.session_state.profile['obj'])
            if st.button("Save Objective"):
                save_data()

        for sec in sections:
            with st.expander(f"➕ {sec}"):
                item_name = st.text_input(f"{sec} Title/Place", key=f"n_{sec}")
                item_desc = st.text_area(f"{sec} Description", key=f"d_{sec}")
                if st.button(f"Add to {sec}"):
                    st.session_state[f"list_{sec}"].append({"name": item_name, "desc": item_desc})
                    save_data()
                    st.rerun()
                if st.button(f"Clear All {sec}"):
                    st.session_state[f"list_{sec}"] = []
                    save_data()
                    st.rerun()

        st.divider()
        if st.button("Prepare PDF"):
            pdf_bytes = create_pdf()
            st.download_button("📥 Download PDF Now", data=pdf_bytes, file_name="My_Resume.pdf", mime="application/pdf")
    else:
        if pwd_input != "":
            st.error("Wrong password!")
        st.info("Editing is locked. Enter password to unlock admin tools.")

# --- 4. MAIN PAGE PREVIEW (Visible to Everyone) ---
col1, col2 = st.columns([1, 3])

with col1:
    if os.path.exists(IMAGE_PATH):
        st.image(IMAGE_PATH, width=200)
    else:
        st.info("No photo uploaded")

with col2:
    st.title(f"{st.session_state.profile['first']} {st.session_state.profile['last']}")
    st.subheader("Contact Information")
    st.write(f"📧 {st.session_state.profile['email']} | 📞 {st.session_state.profile['phone']}")
    st.write(f"🏠 {st.session_state.profile['address']}, {st.session_state.profile['city']}, {st.session_state.profile['prov']} {st.session_state.profile['zip']}")

st.divider()
st.header("Objective")
st.write(st.session_state.profile['obj'])

for sec in sections:
    if st.session_state[f"list_{sec}"]:
        st.header(sec)
        for item in st.session_state[f"list_{sec}"]:
            st.write(f"**{item['name']}**")
            st.write(item['desc'])
            st.write("")

st.divider()
st.write("Built with ❤️ using Python and Streamlit")
if st.button("Click for a Surprise!"):
    st.balloons()
    st.snow()
    st.success("Thanks for checking out my work!")