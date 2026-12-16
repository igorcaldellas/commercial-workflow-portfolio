(() => {
  // Static links work without JavaScript. Preserve the section when switching.
  document.querySelectorAll('[data-language-switch]').forEach(link => {
    const base = link.getAttribute('href').split('#')[0];
    const update = () => link.setAttribute('href', base + location.hash);
    update();
    window.addEventListener('hashchange', update);
  });
})();
