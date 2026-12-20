// Remember only the current chapter and result in this browser.
(() => {
  const anchors = [...document.querySelectorAll('main [id]')].filter(
    x => /^(?:result|check)-\d+-[1-5]$/.test(x.id)
  );
  if (!anchors.length) return;
  let selected = null;
  for (const anchor of anchors.filter(x => x.id.startsWith('check-'))) {
    const link = document.createElement('a');
    link.href = './index.html';
    link.textContent = 'Save this check and return to the index';
    link.style.fontSize = '0.9em';
    link.addEventListener('click', () => { selected = anchor; save(); });
    anchor.after(link);
  }
  function save() {
    const threshold = Math.min(230, window.innerHeight * 0.35);
    const seen = anchors.filter(x => x.getBoundingClientRect().top <= threshold);
    const a = selected || seen[seen.length-1] || anchors[0];
    const [kind, n, j] = a.id.split('-');
    try {
      localStorage.setItem('ftd.position.v1', JSON.stringify({
        n: Number(n), j: Number(j), check: kind === 'check'
      }));
    } catch {}
  }
  window.addEventListener('pagehide', save);
  window.addEventListener('pageshow', () => { selected = null; });
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') save();
  });
})();
