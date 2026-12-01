// Progressive enhancement: all terms remain readable when JavaScript is off.
(() => {
  const input = document.querySelector('#glossary-query');
  if (!input) return;
  const rows = [...document.querySelectorAll('[data-glossary-row]')];
  const count = document.querySelector('#glossary-count');
  const empty = document.querySelector('#glossary-empty');
  const normalize = text => text.normalize('NFKC').toLocaleLowerCase().trim();
  const update = () => {
    const words = normalize(input.value).split(/\s+/).filter(Boolean);
    let shown = 0;
    rows.forEach(row => {
      row.hidden = !words.every(word => normalize(row.dataset.search).includes(word));
      if (!row.hidden) shown++;
    });
    count.textContent = count.dataset.template.replace('{shown}', shown).replace('{total}', rows.length);
    empty.hidden = shown !== 0;
  };
  input.addEventListener('input', update);
  document.querySelector('.glossary-search').hidden = false;
  update();
})();
