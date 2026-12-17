"""
curl http://127.0.0.1:8082/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "nvidia_nim/nvidia/nemotron-3-ultra-550b-a55b",
        "messages": [{"role": "user", "content": "Hello!"}]
    }'
"""

import requests


def request_agent(message: str) -> str:
    """This sends a message to the local AI server and returns the reply.
    Returns None if the request fails.
    It is not being used at the moment.
    """
    url = "http://127.0.0.1:8082/v1/chat/completions"
    header = {"Content-Type": "application/json"}
    data = '{\
            "model": "nvidia_nim/nvidia/nemotron-3-ultra-550b-a55b",\
            "messages": [{"role": "user", "content": "' + message + '"}]\
        }'

    r = requests.post(url, headers=header, data=data)

    if r.status_code != 200:
        return None
    return eval(r.text)["choices"][0]["message"]["content"]