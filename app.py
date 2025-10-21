from flask import Flask, request, jsonify
import requests
import base64
from io import BytesIO
from PIL import Image
import os

app = Flask(__name__)

# --- GREEN API CREDENTIALS ---
GREEN_API_INSTANCE = "7107351312"
GREEN_API_TOKEN = "2ec565d6f7134a719bfe3b8d4416a11d1eb109bcdb854427a8"

# --- MAIN URL ---
API_URL = f"https://api.green-api.com/waInstance{GREEN_API_INSTANCE}/"


# ---------- HELPER FUNCTIONS ----------
def send_message(chat_id, message):
    url = f"{API_URL}sendMessage/{GREEN_API_TOKEN}"
    payload = {
        "chatId": chat_id,
        "message": message
    }
    requests.post(url, json=payload)


def send_sticker(chat_id, image_url):
    """Converts an image to WebP and sends as sticker."""
    try:
        img_data = requests.get(image_url).content
        img = Image.open(BytesIO(img_data)).convert("RGBA")
        output = BytesIO()
        img.save(output, format="WEBP")
        output.seek(0)
        sticker_b64 = base64.b64encode(output.read()).decode("utf-8")

        url = f"{API_URL}sendFileByBase64/{GREEN_API_TOKEN}"
        payload = {
            "chatId": chat_id,
            "body": sticker_b64,
            "fileName": "sticker.webp",
            "caption": "Here’s your sticker!",
        }
        requests.post(url, json=payload)
    except Exception as e:
        send_message(chat_id, f"⚠️ Error creating sticker: {e}")


# ---------- WEBHOOK ----------
@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.get_json()
    if not data:
        return jsonify({"error": "no data"}), 400

    try:
        message = data["body"]["messageData"]["textMessageData"]["textMessage"]
        sender = data["body"]["senderData"]["chatId"]
        chat_type = data["body"]["senderData"]["senderName"]

        if not message.startswith('.'):
            return jsonify({"status": "ignored"}), 200

        # --- Handle commands ---
        cmd = message.lower().split(' ')[0]

        if cmd == '.help':
            help_text = (
                "🤖 *WhatsApp Bot Commands:*\n"
                ".help → Show this message\n"
                ".sticker <image_url> → Make a sticker from image\n"
                ".play <song_name> → (coming soon)\n"
            )
            send_message(sender, help_text)

        elif cmd == '.sticker':
            parts = message.split(' ')
            if len(parts) < 2:
                send_message(sender, "❌ Please provide an image URL.")
            else:
                img_url = parts[1]
                send_sticker(sender, img_url)

        elif cmd == '.play':
            song_name = message.replace('.play', '').strip()
            send_message(sender, f"🎵 Searching for *{song_name}*... (Feature coming soon)")

        else:
            send_message(sender, "❌ Unknown command. Type .help for list.")

        return jsonify({"status": "success"}), 200

    except Exception as e:
        print("Error:", e)
        return jsonify({"error": str(e)}), 500


@app.route('/')
def home():
    return "✅ WhatsApp Bot Running via Render!", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
