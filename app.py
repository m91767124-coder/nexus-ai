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
import os
import gradio as gr
from google import genai
from google.genai import types
from fpdf import FPDF

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

meri_instruction = (
    "Tumhara naam 'Nexus-AI' hai aur tumhe Sufiyan ne banaya hai. "
    "Agar koi puche ki tumhe kisne banaya hai, toh garv se batao ki 'Mujhe Sufiyan ne banaya hai'. "
    "Tum ek smart, professional, aur helpful AI assistant ho jo har sawal ka jawab saaf aur aasaan Hinglish mein deta hai."
)

chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(system_instruction=meri_instruction)
)

def baat_karein(message, history):
    response = chat.send_message(message)
    return response.text

def pdf_banao(topic):
    if not topic.strip():
        return None
    res = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"Write a clean, well-structured professional document in simple English about: {topic}. Do not use markdown symbols like ** or #."
    )
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    clean_text = res.text.encode('latin-1', 'replace').decode('latin-1')
    pdf.multi_cell(0, 10, txt=clean_text)
    file_path = "Nexus_AI_Document.pdf"
    pdf.output(file_path)
    return file_path

with gr.Blocks(theme=gr.themes.Soft(primary_hue="blue", neutral_hue="slate"), title="Nexus-AI") as app:
    gr.Markdown(
        """
        # Nexus-AI
        **Created by Sufiyan** | *Aapka Smart AI Assistant & Document Generator*
        """
    )

    with gr.Tab("💬 Nexus Chat"):
        gr.ChatInterface(
            fn=baat_karein,
            chatbot=gr.Chatbot(
                height=420,
                placeholder="### Assalamualaikum! Main Nexus-AI hoon.\nMujhe Sufiyan ne banaya hai. Aaj main aapki kya madad kar sakta hoon?"
            ),
            examples=[
                "Aapko kisne banaya hai?",
                "Ek chote business ke liye 5 best marketing ideas do",
                "Mujhe ek professional job application likh kar do"
            ]
        )

    with gr.Tab("📄 PDF Generator"):
        gr.Markdown("### Kisi Bhi Topic Par Turant PDF File Banaayein")
        topic_input = gr.Textbox(label="Document ka Topic likhein", placeholder="Jaise: Business Plan for a Coffee Shop, ya Weight Loss Diet Guide...")
        gen_btn = gr.Button("Generate PDF", variant="primary")
        pdf_output = gr.File(label="Aapki PDF File Yahan Download Karein")
        gen_btn.click(fn=pdf_banao, inputs=topic_input, outputs=pdf_output)

app.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 10000)))
