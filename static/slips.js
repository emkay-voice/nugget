/* Shows a link's slip when a mouse rests on it or the keyboard reaches it. A click opens the link, as always. */
{
  let open = null, timer = 0;
  const later = (what, ms) => { clearTimeout(timer); timer = setTimeout(what, ms); };
  const close = () => { clearTimeout(timer); if (open) open.hidden = true; open = null; };
  const show = (link, x) => {
    const slip = document.getElementById(link.dataset.slip);
    if (!slip || slip === open) return;
    close();
    slip.hidden = false;
    const lines = [...link.getClientRects()], line = lines.find(r => x >= r.left && x <= r.right) || lines[0];
    const w = slip.offsetWidth, h = slip.offsetHeight, above = line.top > h + 12;
    slip.style.left = Math.max(8, Math.min(line.left + line.width / 2 - w / 2, document.documentElement.clientWidth - w - 8)) + 'px';
    slip.style.top = (above ? line.top - h - 6 : Math.min(line.bottom + 6, innerHeight - h - 8)) + 'px';
    open = slip;
  };
  for (const link of document.querySelectorAll('a[data-slip]')) {
    link.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') later(() => show(link, e.clientX), 160); });
    link.addEventListener('pointerleave', () => later(close, 220));
    link.addEventListener('focus', () => { if (link.matches(':focus-visible')) show(link); });
    link.addEventListener('blur', close);
  }
  for (const slip of document.querySelectorAll('.slip')) {
    slip.addEventListener('pointerenter', () => clearTimeout(timer));
    slip.addEventListener('pointerleave', () => later(close, 220));
  }
  addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  addEventListener('scroll', close, { passive: true });
}
