import os
import gradio as gr
from google import genai
from google.genai import types

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

meri_instruction = "Tumhara naam 'Nexus-AI' hai. Tum ek smart, helpful, aur professional AI assistant ho jo har sawal ka jawab saaf aur aasaan Hinglish mein deta hai."

chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(system_instruction=meri_instruction)
)

def baat_karein(message, history):
    response = chat.send_message(message)
    return response.text

app = gr.ChatInterface(fn=baat_karein, title="Nexus-AI")
app.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 10000)))
