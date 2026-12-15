#!/usr/bin/node

/* Message or chat feature */

const socket = new WebSocket(
    `ws://${location.host}/chat`
);

const messages = document.getElementById('messages');

socket.onmessage = (event) => {
    const p = document.createElement('p', {id: 'response'});
    p.textContent = `${event.data}`;
    const br = document.createElement('br')
    messages.appendChild(p);
    messages.appendChild(br);
    loadMessage();
};

function sendMessage() {
    const input = document.getElementById('message');

    if (socket.readyState === WebSocket.OPEN && input.value.trim()) {
        socket.send(input.value.trim());
        input.value = '';
    };
    startLoading();
};

function loadMessage() {
    document.getElementById("loading").style.display = "none";
    document.getElementById("messages").style.display = "block";
};

function startLoading() {
    document.getElementById("loading").style.display = "block";
    document.getElementById("messages").style.display = "none";
}
