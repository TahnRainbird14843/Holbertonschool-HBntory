#!/usr/bin/node

const dashboard = document.querySelector('.dashboard');
const USER_ID = Number(dashboard.dataset.userId);

function showResult(text) {
    const result = document.getElementById('result');
    if (result) {
        result.textContent = text;
    }
}

async function changeStock(event) {
    event.preventDefault();
    const form = event.target;
    const response = await fetch(form.getAttribute('action'), {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            user_id: USER_ID,
            stock_id: Number(form.stock_id.value),
            amount: Number(form.amount.value)
        })
    });
    const data = await response.json();
    if (response.ok) {
        sessionStorage.setItem('result', data.message + ' New quantity: ' + data.new_quantity);
        location.reload();
    } else {
        showResult(data.message);
    }
}

async function checkQuantity(event) {
    event.preventDefault();
    const productId = event.target.product_id.value.trim();
    const response = await fetch('/stock/quantity/' + USER_ID + '/' + encodeURIComponent(productId));
    const data = await response.json();
    if (response.ok) {
        showResult(data.product_id + ' quantity: ' + data.quantity);
    } else {
        showResult(data.message);
    }
}

const addForm = document.getElementById('add-form');
const removeForm = document.getElementById('remove-form');
const checkForm = document.getElementById('check-form');

if (addForm) {
    addForm.addEventListener('submit', changeStock);
}
if (removeForm) {
    removeForm.addEventListener('submit', changeStock);
}
if (checkForm) {
    checkForm.addEventListener('submit', checkQuantity);
}

const saved = sessionStorage.getItem('result');
if (saved) {
    showResult(saved);
    sessionStorage.removeItem('result');
}