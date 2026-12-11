from flask_sock import Sock
from flask import render_template, Blueprint
import asyncio
from fastmcp import Client
from client_web.response_agent import request_agent

end_user_page = Blueprint('end_user_page', 'HBntory')
sock = Sock(end_user_page)
client = Client("http://127.0.0.1:8000/mcp")


@end_user_page.route('/anon-user')
def anon():
    return render_template('index.html')

async def call_client(message):
    async with client:
        data = await client.call_tool("get_product_list", {"message": message})

        return data

@sock.route('/chat')
def chat(ws):
    try:
        while True:
            message = ws.receive()

            if message is None:
                break

            data = asyncio.run(call_client(message))
            """
            data = {'products' : [
                {'product_id': 1,
                 'name': 'Ducky 75% wireless',
                 'tags': ['keyboard', 'wireless']},
                {'product_id': 2,
                 'name': 'Panda rt 250',
                 'tags': ['monitor']}
            ]}
            """

            constructed = str(message + ": Use the following data to complete the\
                              previous request. If there is not enough data do not\
                              make up data, instead response: Cannot complete request" + str(data))

            response = request_agent(constructed)

            print(response)
            ws.send(response)
    finally:
        ws.close()
