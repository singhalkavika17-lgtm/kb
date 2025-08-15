import os
from datetime import datetime
import gradio as gr
import streamlit as st
from dotenv import load_dotenv
from mistralai import Mistral
import threading

port= int(os.environ.get("PORT", 7860))
    
# --- Load API key ---
if os.path.exists(".env"):
    load_dotenv()
API_KEY = os.getenv("MISTRAL_API_KEY") or st.secrets.get("MISTRAL_API_KEY")

if not API_KEY:
    raise ValueError("No MISTRAL_API_KEY found. Please set it in .env or Streamlit secrets.")

# --- Initialize Mistral client ---
client = Mistral(api_key=API_KEY)

LOG_FILE = "chat_logs.txt"

def save_chat_log(user, bot):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        timestamp = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
        f.write(f"{timestamp} USER: {user}\n")
        f.write(f"{timestamp} BOT: {bot}\n\n")

def respond(message, chat_history):
    messages = [{
        "role": "system",
        "content": (
            "You are a calm empathetic listener. Do not be too empathetic or kind, "
            "act like a friend for the user. Keep responses short and ask one open-ended question."
        )
    }]

    for user, bot in chat_history:
        messages.append({"role": "user", "content": user})
        messages.append({"role": "assistant", "content": bot})
    messages.append({"role": "user", "content": message})

    response = client.chat.complete(
        model="mistral-large-latest",
        messages=messages,
        temperature=0.7,
        max_tokens=300
    )

    reply = response.choices[0].message.content
    chat_history.append((message, reply))
    save_chat_log(message, reply)
    return "", chat_history

# --- Build Gradio UI ---
with gr.Blocks() as demo:
    gr.Markdown("## Empathetic Chatbot (Mistral)")
    chatbot = gr.Chatbot(height=420)
    msg = gr.Textbox(placeholder="Type your message and press Enter", label="Your Message")

    with gr.Row():
        done_btn = gr.Button("✅ Send")
        clear_btn = gr.Button("🗑️ Clear")

    msg.submit(respond, [msg, chatbot], [msg, chatbot])
    done_btn.click(respond, [msg, chatbot], [msg, chatbot])
    clear_btn.click(lambda: [], outputs=chatbot)

# --- Embed Gradio inside Streamlit ---
def run_gradio():
    demo.launch(server_name="0.0.0.0", server_port=port, share=False)

threading.Thread(target=run_gradio, daemon=True).start()

st.components.v1.iframe(f"http://localhost:{port}", height=600)

st.title("Empathetic Chatbot (Mistral)")
st.markdown("This is your chatbot running inside Streamlit Cloud.")
st.components.v1.iframe("http://localhost:7860", height=600)
