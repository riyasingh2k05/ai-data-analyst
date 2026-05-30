import streamlit as st
from dotenv import load_dotenv
load_dotenv() # Reads the .env file instantly

import base64
from agent import build_agent, run_analysis
from utils import load_dataframe, get_data_summary

st.set_page_config(page_title="AI Data Analyst", layout="wide")
st.title("📊 AI Data Analyst Agent")

# Memory management for chat history
if "messages" not in st.session_state: st.session_state.messages = []
if "agent" not in st.session_state: st.session_state.agent = None

# --- 1. DISPLAY CHAT HISTORY AREA ---
# This renders previous messages. They will scroll smoothly up and down.
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg.get("chart"):
            st.image(base64.b64decode(msg["chart"]))


# --- 2. FIXED BOTTOM CHAT BAR ---
# Using st.container(border=False) keeps everything grouped neatly at the bottom
input_container = st.container()

with input_container:
    st.write("") # Adds a tiny bit of breathing space
    
    # Create the tight horizontal grid for the inline layout
    bar_col1, bar_col2 = st.columns([1, 15])

    with bar_col1:
        # Compact popover menu acting like a "+" attachment icon
        with st.popover("➕", help="Click to attach your CSV or Excel dataset"):
            st.markdown("### Attach Spreadsheet")
            uploaded = st.file_uploader(
                "Choose a file", 
                type=["csv", "xlsx"], 
                label_visibility="collapsed"
            )
            
            # Build the AI brain immediately when a user uploads a new dataset
            if uploaded and st.session_state.agent is None:
                try:
                    df = load_dataframe(uploaded)
                    st.session_state.agent = build_agent(df)
                    summary = get_data_summary(df)
                    st.toast(f"📈 Loaded {summary['rows']} rows successfully!", icon="🚀")
                except Exception as e:
                    st.error(f"Error: {e}")

    with bar_col2:
        # This native chat_input automatically pins itself to the absolute bottom window row
        question = st.chat_input("Message Gemini or ask something about your data...")


# --- 3. TRIGGER RUNTIME LOGIC ---
if question and st.session_state.agent:
    # Save user question and reload the page to display it instantly
    st.session_state.messages.append({"role": "user", "content": question})
    st.rerun()

elif question and not st.session_state.agent:
    st.warning("⚠️ Please click the ➕ button on the bottom-left to attach your spreadsheet before asking a question!")


# Handles background calculations when a prompt is sent
if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
    last_question = st.session_state.messages[-1]["content"]
    
    with st.chat_message("assistant"):
        with st.spinner("Processing your data..."):
            res = run_analysis(st.session_state.agent, last_question)
            
        if res["error"]: 
            st.error(res["error"])
        else:
            st.write(res["answer"])
            if res["chart"]: 
                st.image(base64.b64decode(res["chart"]))
                
            # Keep history saved
            st.session_state.messages.append({
                "role": "assistant",
                "content": res["answer"],
                "chart": res["chart"]
            })
            st.rerun()