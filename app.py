from flask import Flask, send_from_directory, jsonify
import os
import sys
import random
from pathlib import Path

app = Flask(__name__)

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

@app.route('/')
def index():
    return send_from_directory(Path(__file__).resolve().parent, 'test_index.html')

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    host = os.getenv('PREVIEW_SERVER_HOST', '127.0.0.1')
    port = os.getenv('PREVIEW_SERVER_PORT', os.getenv('PORT', random.randint(1024, 65535)))
    
    try:
        port = int(port)
    except ValueError:
        print("Invalid port number. Falling back to a random port.")
        port = random.randint(1024, 65535)

    app.run(host=host, port=port, debug=False)