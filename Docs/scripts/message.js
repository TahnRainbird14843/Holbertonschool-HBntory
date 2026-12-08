#!/usr/bin/node

/* Message or chat feature */

const socket = new WebSocket(
    `ws://${location.host}/chat`
);

const messages = document.getElementById('messages');

socket.onmessage = (event) => {
    const p = document.getElementById('response');
    p.textContent = event.data;
    messages.appendChild(p);
};

function sendMessage() {
    const input = document.getElementById('message');

    if (socket.readyState === WebSocket.OPEN && input.value.trim()) {
        socket.send(input.value.trim());
        input.value = '';
    }

    const p = document.createElement('p', {id: 'response'});
    p.textContent = "Loading Response...";
    messages.appendChild(p);
}
