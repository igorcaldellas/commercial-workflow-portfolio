(() => {
  const en = document.documentElement.lang.startsWith('en');
  const t = (pt, eng) => en ? eng : pt;
  const first = document.getElementById('consultative-first');
  const reviewed = document.getElementById('consultative-reviewed');
  const result = document.getElementById('consultative-result');
  if (!first || !reviewed || !result) return;
  function render(advanced) {
    first.setAttribute('aria-pressed', String(!advanced));
    reviewed.setAttribute('aria-pressed', String(advanced));
    result.replaceChildren();
    const title = document.createElement('h3');
    title.textContent = advanced ? t("Comparar opções e combinar uma decisão","Compare options and agree a decision") : t("Apresentar e descobrir","Introduce and discover");
    const body = document.createElement('p');
    body.textContent = advanced
      ? t("Reutilizar o diagnóstico revisado, comparar alternativas e limitações. Próximo passo fictício: o responsável pelo processo revisará o escopo em 20/01/2027 para decidir sobre uma avaliação. Reaproveitar a tarefa existente, sem criar proposta.","Reuse the reviewed diagnosis and compare alternatives and limitations. Fictional next step: the process owner will review the scope on 20 January 2027 to decide on an evaluation. Reuse the existing task without creating a proposal.")
      : t("Apresentação breve, exemplos documentados e perguntas sobre as prioridades. Sem proposta automática.","A short introduction, documented examples and questions about priorities. No automatic proposal.");
    result.append(title, body);
  }
  first.addEventListener('click', () => render(false));
  reviewed.addEventListener('click', () => render(true));
})();
