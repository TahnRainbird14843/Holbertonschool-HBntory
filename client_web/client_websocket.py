import sys
#from agent import run_local_agent_async
from flask_sock import Sock
from flask import render_template, Blueprint
import asyncio

end_user_page = Blueprint('end_user_page', 'HBntory', template_folder='../templates')
sock = Sock(end_user_page)
clients = set()


@end_user_page.route('/anon-user')
def anon():
    return render_template('index.html')

@sock.route('/chat')
def chat(ws):
    try:
        while True:
            message = ws.receive()

            if message is None:
                break

            #response = asyncio.run(run_local_agent_async(message))

            ws.send(message)
    finally:
        ws.close()
