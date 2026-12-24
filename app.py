import os
from flask import Flask, render_template_string, request, jsonify
from google import genai

app = Flask(__name__)

# Gemini AI setup (Render ke Environment Variable se API key lega)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Nexus-AI</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
        body { background-color: #ffffff; color: #0d0d0d; display: flex; flex-direction: column; height: 100vh; }
        
        /* Top Header */
        .header { padding: 14px 18px; display: flex; justify-content: space-between; align-items: center; font-weight: 600; font-size: 18px; color: #202123; }
        .new-chat-btn { background: none; border: 1px solid #e5e5e5; border-radius: 8px; padding: 6px 10px; font-size: 13px; cursor: pointer; color: #333; }

        /* Chat Area */
        .chat-container { flex: 1; overflow-y: auto; padding: 20px; display: flex; flex-direction: column; max-width: 720px; width: 100%; margin: 0 auto; }
        
        /* Center Welcome Screen */
        .welcome-screen { margin: auto 0; text-align: center; padding-bottom: 40px; }
        .welcome-title { font-size: 26px; font-weight: 600; color: #0d0d0d; margin-bottom: 35px; }
        .suggestions { display: flex; flex-direction: column; gap: 14px; align-items: flex-start; max-width: 260px; margin: 0 auto; }
        .suggestion-item { display: flex; align-items: center; gap: 12px; font-size: 15px; color: #555; cursor: pointer; background: none; border: none; padding: 6px; text-align: left; }
        .suggestion-item:hover { color: #000; }

        /* Messages */
        .message { margin-bottom: 18px; line-height: 1.6; font-size: 15px; max-width: 85%; word-wrap: break-word; }
        .user-msg { align-self: flex-end; background-color: #f4f4f4; color: #0d0d0d; padding: 12px 16px; border-radius: 20px; }
        .ai-msg { align-self: flex-start; color: #0d0d0d; padding: 4px 0; width: 100%; }

        /* Bottom Input Box (ChatGPT Style) */
        .input-wrapper { padding: 12px 16px 20px; background: #ffffff; max-width: 720px; width: 100%; margin: 0 auto; }
        .input-box { background-color: #f4f4f4; border-radius: 26px; padding: 10px 14px; display: flex; flex-direction: column; gap: 8px; }
        .input-box textarea { width: 100%; border: none; background: transparent; resize: none; outline: none; font-size: 16px; max-height: 120px; color: #0d0d0d; }
        .input-actions { display: flex; justify-content: space-between; align-items: center; }
        .plus-btn { background: none; border: none; font-size: 22px; color: #555; cursor: pointer; padding: 0 6px; }
        .send-btn { background-color: #0d0d0d; color: #ffffff; border: none; border-radius: 50%; width: 32px; height: 32px; font-size: 16px; cursor: pointer; display: flex; align-items: center; justify-content: center; }
        .send-btn:disabled { background-color: #d9d9d9; cursor: default; }
    </style>
</head>
<body>

    <div class="header">
        <span>Nexus-AI</span>
        <button class="new-chat-btn" onclick="location.reload()">+ New</button>
    </div>

    <div class="chat-container" id="chatContainer">
        <div class="welcome-screen" id="welcomeScreen">
            <div class="welcome-title">What’s on the agenda today?</div>
            <div class="suggestions">
                <button class="suggestion-item" onclick="usePrompt('Mujhe Python coding ke basics sikhayein')">🎓 Learn something</button>
                <button class="suggestion-item" onclick="usePrompt('Ek professional document ya letter likhne mein madad karein')">✏️ Write or edit</button>
                <button class="suggestion-item" onclick="usePrompt('Kisi topic par ek short note taiyar karein')">📄 Create a note</button>
            </div>
        </div>
    </div>

    <div class="input-wrapper">
        <div class="input-box">
            <textarea id="userInput" rows="1" placeholder="Ask Nexus-AI" oninput="toggleSend()"></textarea>
            <div class="input-actions">
                <button class="plus-btn" title="Attach">+</button>
                <button class="send-btn" id="sendBtn" onclick="sendMessage()" disabled>↑</button>
            </div>
        </div>
    </div>

    <script>
        const input = document.getElementById('userInput');
        const sendBtn = document.getElementById('sendBtn');
        const chatContainer = document.getElementById('chatContainer');
        const welcomeScreen = document.getElementById('welcomeScreen');

        function toggleSend() {
            sendBtn.disabled = input.value.trim() === '';
            input.style.height = 'auto';
            input.style.height = input.scrollHeight + 'px';
        }

        function usePrompt(text) {
            input.value = text;
            toggleSend();
            sendMessage();
        }

        async function sendMessage() {
            const text = input.value.trim();
            if (!text) return;

            if (welcomeScreen) welcomeScreen.style.display = 'none';

            // User message dikhayein
            const userDiv = document.createElement('div');
            userDiv.className = 'message user-msg';
            userDiv.textContent = text;
            chatContainer.appendChild(userDiv);

            input.value = '';
            toggleSend();
            chatContainer.scrollTop = chatContainer.scrollHeight;

            // AI loading message
            const aiDiv = document.createElement('div');
            aiDiv.className = 'message ai-msg';
            aiDiv.textContent = 'Thinking...';
            chatContainer.appendChild(aiDiv);

            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message: text })
                });
                const data = await response.json();
                aiDiv.innerHTML = data.reply.replace(/\\n/g, '<br>');
            } catch (error) {
                aiDiv.textContent = 'Error: Connection mein dikkat aayi.';
            }
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }
    </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "")
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            
            contents=user_message
        )
        return jsonify({"reply": response.text})
    except Exception as e:
        return jsonify({"reply": f"API Error: {str(e)}"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
