// Dark mode switch: follows the system setting until the visitor picks one.
{
  const root = document.documentElement;
  const button = document.querySelector('.theme-switch');
  const system = matchMedia('(prefers-color-scheme: dark)');
  const isDark = () => root.dataset.theme ? root.dataset.theme === 'dark' : system.matches;
  const update = () => button.setAttribute('aria-checked', isDark());

  button.addEventListener('click', () => {
    root.dataset.theme = isDark() ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch {}
    update();
  });
  system.addEventListener('change', update);
  update();
  button.hidden = false;
}
