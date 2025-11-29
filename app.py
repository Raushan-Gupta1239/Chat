import streamlit as st
import requests
import time

# --- CONFIGURATION ---
BACKEND_URL = "https://cortez-heaviest-askance.ngrok-free.dev"

st.set_page_config(
    page_title="SecureChat", 
    page_icon="🔐", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS ---
st.markdown("""
<style>
    /* Fix Sidebar Button Visibility */
    [data-testid="stHeader"] { background-color: rgba(0,0,0,0); }
    [data-testid="stDecoration"] { display: none; }
    
    /* Layout Adjustments */
    .block-container { padding-top: 2rem; padding-bottom: 5rem; }
    footer { visibility: hidden; }
    
    /* Input Styling */
    .stTextInput input {
        border-radius: 8px;
        border: 1px solid #444;
        padding: 10px;
    }
    
    /* Headers */
    .global-header { color: #4da6ff; border-bottom: 2px solid #4da6ff; margin-bottom: 20px; }
    .private-header { color: #ff5c5c; border-bottom: 2px solid #ff5c5c; margin-bottom: 20px; }
    .secure-badge { background: #ff4b4b; color: white; padding: 4px 8px; border-radius: 4px; font-size: 0.7em; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE ---
if "user" not in st.session_state:
    st.session_state["user"] = None
if "current_room" not in st.session_state:
    st.session_state["current_room"] = "Global"

# --- LOGIN CALLBACK ---
def connect_to_server():
    username = st.session_state.login_input
    if username:
        try:
            requests.post(f"{BACKEND_URL}/login", json={"username": username})
            st.session_state["user"] = username
            st.toast("Connected!", icon="🟢")
        except:
            st.error("Server Offline. Run main.py")
    else:
        st.toast("Please enter a username", icon="⚠️")

# ==========================================
# VIEW 1: LOGIN
# ==========================================
if not st.session_state["user"]:
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.markdown("<br><br><br>", unsafe_allow_html=True)
        st.markdown("<h1 style='text-align: center;'>🔐 SecureChat</h1>", unsafe_allow_html=True)
        
        with st.container(border=True):
            st.text_input(
                "Choose Alias", 
                placeholder="e.g. Neo...", 
                key="login_input", 
                on_change=connect_to_server
            )
            st.button(
                "Enter Network", 
                type="primary", 
                use_container_width=True, 
                on_click=connect_to_server
            )

# ==========================================
# VIEW 2: APPLICATION
# ==========================================
else:
    # --- SIDEBAR ---
    with st.sidebar:
        st.title(f"👤 {st.session_state['user']}")
        st.caption("Status: Encrypted")
        st.divider()

        if st.session_state["current_room"] == "Global":
            st.subheader("🌐 Global Menu")
            
            # --- CREATE ROOM FORM ---
            with st.popover("➕ Create Private Room"):
                with st.form("create_form"):
                    new_pass = st.text_input("Set Password", type="password")
                    # Form Submit Button
                    submitted = st.form_submit_button("Create & Join", type="primary")
                    
                    if submitted:
                        try:
                            res = requests.post(f"{BACKEND_URL}/create_room", json={"password": new_pass})
                            code = res.json()["room_code"]
                            st.session_state["current_room"] = code
                            st.rerun()
                        except:
                            st.error("Error creating room")

            # --- JOIN ROOM FORM (FIXED) ---
            with st.popover("🔑 Join Private Room"):
                with st.form("join_form"):
                    c = st.text_input("Code")
                    p = st.text_input("Password", type="password")
                    # Form Submit Button
                    submitted = st.form_submit_button("Join Room", type="primary")
                    
                    if submitted:
                        try:
                            res = requests.post(f"{BACKEND_URL}/join_room", json={"room_code": c, "password": p})
                            data = res.json()
                            if data["success"]:
                                st.session_state["current_room"] = c
                                st.rerun()
                            else:
                                st.error("Invalid Code or Password")
                        except:
                            st.error("Server connection failed")
            
            st.divider()
            if st.button("Log Out"):
                st.session_state.clear()
                st.rerun()

        else:
            # PRIVATE ROOM SIDEBAR
            st.subheader("🔒 Secure Menu")
            st.info(f"Room Code: **{st.session_state['current_room']}**")
            if st.button("🚪 Exit to Global", type="primary", use_container_width=True):
                st.session_state["current_room"] = "Global"
                st.rerun()

    # --- CHAT AREA ---
    if st.session_state["current_room"] == "Global":
        st.markdown('<h2 class="global-header">🌍 Global Channel</h2>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="secure-badge">ENCRYPTED</div>', unsafe_allow_html=True)
        st.markdown(f'<h2 class="private-header">🔒 Private Room</h2>', unsafe_allow_html=True)

    # Fetch Messages
    try:
        res = requests.get(f"{BACKEND_URL}/get_messages", params={"room": st.session_state["current_room"]})
        messages = res.json() if res.status_code == 200 else []
    except:
        messages = []

    # Display Messages
    with st.container():
        if not messages:
            st.caption("No messages yet.")
        
        for msg in messages:
            if msg['user'] == st.session_state["user"]:
                with st.chat_message("user", avatar="🧑‍💻"):
                    st.write(msg['text'])
                    st.caption(f"You • {msg['time']}")
            else:
                with st.chat_message("assistant", avatar="🕵️"):
                    st.write(msg['text'])
                    st.caption(f"{msg['user']} • {msg['time']}")

    # Send Message
    if prompt := st.chat_input("Message..."):
        requests.post(f"{BACKEND_URL}/send", json={
            "room": st.session_state["current_room"],
            "user": st.session_state["user"],
            "text": prompt
        })
        st.rerun()

    # Refresh Loop
    time.sleep(2)
    st.rerun()