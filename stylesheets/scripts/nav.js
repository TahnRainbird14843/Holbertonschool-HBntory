#!/usr/bin/node

const navigationButton = document.querySelector('.navigation__button');
const navigationMenu = document.querySelector('.nav-list');

navigationButton.addEventListener('click', function () {

    navigationMenu.classList.toggle('active');

    const isExpanded = navigationMenu.classList.contains('active');

    navigationButton.setAttribute('aria-expanded', isExpanded);

});
