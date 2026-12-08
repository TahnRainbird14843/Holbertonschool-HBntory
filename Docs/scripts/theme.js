#!/usr/bin/node

/* Dark & Light Mode */

const htmlElement = document.documentElement;
const themeButton = document.querySelector('#theme-toggle');

/* Load the saved theme */
const savedTheme = localStorage.getItem('theme');

/* Set the initial theme */
const currentTheme =
    savedTheme === 'dark' ? 'dark' : 'light';

htmlElement.setAttribute('data-theme', currentTheme);

/* Update appearance with the button */
function updateThemeButton() {

    if (!themeButton) {
        return;
    }

    const isDark = htmlElement.getAttribute('data-theme') === 'dark';

    themeButton.setAttribute(
        'aria-label',
        isDark ? 'Switch to light mode' : 'Switch to dark mode'
    );

    themeButton.setAttribute('aria-pressed', isDark);
}

/* Change theme when clicked */
if (themeButton) {

    themeButton.addEventListener('click', function () {

        const currentTheme = htmlElement.getAttribute('data-theme');

        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

        htmlElement.setAttribute('data-theme', newTheme);

        localStorage.setItem('theme', newTheme);

        updateThemeButton();

    });

}

updateThemeButton();
