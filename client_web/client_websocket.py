import sys
sys.path.insert(0, "../backoffice")

import web_api
from flask_sock import Sock
from flask import render_template

app = web_api.app
sock = Sock(app)
clients = set()


@app.route('/anon-user')
def anon():
    return render_template('index.html')

@sock.route('/chat')
def chat(ws):
    try:
        while True:
            message = ws.receive()

            if message is None:
                break

            ws.send(message)
    finally:
        ws.close()


if __name__ == '__main__':
    app.run(debug=True)