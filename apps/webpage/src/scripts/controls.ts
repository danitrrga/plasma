// The line under the bar, the tabs of the systems, and the copy buttons.
import { visitorSystem } from '../systems';
import { all, one } from './dom';

export function controls() {
  const bar = one('.bar');
  const line = () => bar.classList.toggle('down', scrollY > 8);
  addEventListener('scroll', line, { passive: true });
  line();

  const tabs = all<HTMLButtonElement>('.os button');
  const pick = (tab: HTMLButtonElement) => {
    for (const other of tabs) {
      other.setAttribute('aria-selected', String(other === tab));
      other.tabIndex = other === tab ? 0 : -1;
    }
    for (const part of all('[data-os]')) part.hidden = !part.dataset.os?.split(' ').includes(tab.value);
  };
  tabs.forEach((tab, k) => {
    tab.addEventListener('click', () => pick(tab));
    tab.addEventListener('keydown', (event) => {
      const step = event.key === 'ArrowRight' ? 1 : event.key === 'ArrowLeft' ? -1 : 0;
      const next = tabs[(k + step + tabs.length) % tabs.length];
      if (!step || !next) return;
      pick(next);
      next.focus();
    });
  });
  const mine = tabs.find((tab) => tab.value === visitorSystem());
  if (mine) pick(mine);

  const said = one('#said');
  for (const box of all('.cmd')) {
    const code = one('[data-command]', box);
    one<HTMLButtonElement>('button', box).addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(code.textContent ?? '');
      } catch {
        getSelection()?.selectAllChildren(code); // no clipboard: leave it selected
        return;
      }
      box.classList.add('done');
      said.textContent = 'Copied';
      setTimeout(() => {
        box.classList.remove('done');
        said.textContent = '';
      }, 1400);
    });
  }
}
