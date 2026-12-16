(() => {
  const first = document.getElementById('consultative-first');
  const reviewed = document.getElementById('consultative-reviewed');
  const result = document.getElementById('consultative-result');
  if (!first || !reviewed || !result) return;
  function render(advanced) {
    first.setAttribute('aria-pressed', String(!advanced));
    reviewed.setAttribute('aria-pressed', String(advanced));
    result.replaceChildren();
    const title = document.createElement('h3');
    title.textContent = advanced ? 'Comparar opções e combinar uma decisão' : 'Apresentar e descobrir';
    const body = document.createElement('p');
    body.textContent = advanced
      ? 'Reutilizar o diagnóstico revisado, comparar alternativas e limitações. Próximo passo fictício: o responsável pelo processo revisará o escopo em 20/01/2027 para decidir sobre uma avaliação. Reaproveitar a tarefa existente, sem criar proposta.'
      : 'Apresentação breve, exemplos documentados e perguntas sobre as prioridades. Sem proposta automática.';
    result.append(title, body);
  }
  first.addEventListener('click', () => render(false));
  reviewed.addEventListener('click', () => render(true));
})();
