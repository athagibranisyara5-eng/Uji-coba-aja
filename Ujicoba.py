from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import asyncio
import json
import random
from telethon import TelegramClient
from telethon.tl.functions.messages import SendReactionRequest

app = Flask(__name__)
CORS(app)

# Daftar akun (isi dengan akun mu sendiri)
# Format: (api_id, api_hash, session_name)
ACCOUNTS = [
    (123456, "your_api_hash_1", "session_1"),
    (654321, "your_api_hash_2", "session_2"),
]

@app.route('/api/accounts', methods=['GET'])
def get_accounts():
    return jsonify({"accounts": [{"id": i} for i in range(len(ACCOUNTS))]})

async def send_reaction(account, chat_id, msg_id, emoji, delay):
    await asyncio.sleep(delay)
    api_id, api_hash, session = account
    client = TelegramClient(session, api_id, api_hash)
    await client.start()
    try:
        await client(SendReactionRequest(peer=chat_id, msg_id=msg_id, reaction=emoji))
        return True
    except Exception as e:
        return str(e)
    finally:
        await client.disconnect()

@app.route('/api/start', methods=['POST'])
def start_mass_react():
    data = request.json
    chat_link = data.get('chat_link')
    msg_id = int(data.get('message_id'))
    emoji = data.get('emoji')
    total_target = int(data.get('total_target'))

    async def generate():
        # Konversi chat_link ke entity
        # Sederhana: asumsikan langsung chat id atau username
        from telethon.tl.types import PeerChannel, PeerChat
        # Untuk demo, kita butuh entity. Sebaiknya parsing dulu
        # Tapi biar simple, kita anggap user input chat ID integer
        try:
            chat_id = int(chat_link)
        except:
            chat_id = chat_link  # untuk username seperti @dukcapil

        used_accounts = ACCOUNTS * ((total_target // len(ACCOUNTS)) + 1)
        used_accounts = used_accounts[:total_target]

        for idx, acc in enumerate(used_accounts):
            delay = random.uniform(1, 4)
            success = await send_reaction(acc, chat_id, msg_id, emoji, delay)
            yield json.dumps({"account": f"acc_{idx}", "success": success if success is True else False, "error": success if not isinstance(success, bool) else None}) + "\n"
            await asyncio.sleep(0.5)

    return Response(asyncio.run(generate()), mimetype='text/event-stream')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
