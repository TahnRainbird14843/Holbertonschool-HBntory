from flask_sock import Sock
from flask import render_template, Blueprint
import asyncio
from fastmcp import Client
from time import sleep
from client_web.root_agent import run_local_agent_async

end_user_page = Blueprint('end_user_page', 'HBntory')
sock = Sock(end_user_page)
client = Client('http://127.0.0.1:8000/mcp')


@end_user_page.route('/anon-user')
def anon():
    """This shows the chat page, the user does not need to log in"""
    return render_template('index.html')


async def get_client_async(message):
    """This gets the product list without using the AI.
    It is not being used at the moment.
    """
    async with client:
        response = await client.call_tool("get_product_list", {"message": message})

        return response


@sock.route('/chat')
def chat(ws):
    """This receives a message from the user and replies using the AI.
    It keeps going until the user leaves the page.
    """
    try:
        while True:
            message = ws.receive()

            if message is None:
                break

            response = asyncio.run(run_local_agent_async(message))


            if isinstance(response, str):
                ws.send(response)
            elif response and response.content:
                ws.send(response.content[0].text)
            else:
                ws.send("Your request could not be processed")
    finally:
        ws.close()
