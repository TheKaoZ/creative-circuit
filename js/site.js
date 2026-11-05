/* Abas das duas empresas e áreas que abrem e fecham.
   O endereço (#nos, #hype-lab, #orcamento...) diz qual aba mostrar, então o botão voltar do navegador funciona
   e um link de anúncio pode abrir direto na aba da Hype Lab. */
(function () {
  'use strict';

  var abas = Array.prototype.slice.call(document.querySelectorAll('.aba[role="tab"]'));
  var paineis = abas.map(function (aba) { return document.getElementById(aba.getAttribute('aria-controls')); });

  function mostrar(indice) {
    abas.forEach(function (aba, i) {
      var ativa = i === indice;
      aba.setAttribute('aria-selected', ativa ? 'true' : 'false');
      aba.tabIndex = ativa ? 0 : -1;
      paineis[i].hidden = !ativa;
    });
  }

  function painelDe(el) {
    for (var i = 0; i < paineis.length; i++) {
      if (paineis[i] === el || paineis[i].contains(el)) return i;
    }
    return -1;
  }

  function alvoDoEndereco(hash) {
    var id = hash ? hash.slice(1) : '';
    if (!id) return null;
    try { id = decodeURIComponent(id); } catch (e) { return null; }
    return document.getElementById(id);
  }

  // Mostra a aba do alvo e abre as áreas fechadas em volta dele. Devolve true se trocou de aba.
  function preparar(alvo) {
    var i = painelDe(alvo);
    var trocou = i !== -1 && paineis[i].hidden;
    if (i !== -1) mostrar(i);
    for (var d = alvo; d; d = d.parentElement) {
      if (d.tagName === 'DETAILS') d.open = true;
    }
    return trocou;
  }

  function rolarAte(alvo) {
    if (paineis.indexOf(alvo) !== -1) window.scrollTo({ top: 0, behavior: 'instant' });
    else alvo.scrollIntoView();
  }

  // Clique em link interno: prepara antes de o navegador rolar até o alvo.
  document.addEventListener('click', function (e) {
    var link = e.target.closest ? e.target.closest('a[href^="#"]') : null;
    if (!link) return;
    var alvo = alvoDoEndereco(link.getAttribute('href'));
    if (alvo) preparar(alvo);
  });

  // Voltar e avançar do navegador.
  window.addEventListener('hashchange', function () {
    var alvo = alvoDoEndereco(location.hash);
    if (alvo && preparar(alvo)) rolarAte(alvo);
  });

  // Setas do teclado trocam de aba, como nas abas dos programas.
  abas.forEach(function (aba, i) {
    aba.addEventListener('keydown', function (e) {
      var n = abas.length, j = -1;
      if (e.key === 'ArrowRight') j = (i + 1) % n;
      else if (e.key === 'ArrowLeft') j = (i - 1 + n) % n;
      else if (e.key === 'Home') j = 0;
      else if (e.key === 'End') j = n - 1;
      if (j === -1) return;
      e.preventDefault();
      abas[j].click();
      abas[j].focus(); // depois do clique: a troca do endereço tira o foco da aba
    });
  });

  mostrar(0);
  var inicial = alvoDoEndereco(location.hash);
  if (inicial) {
    preparar(inicial);
    rolarAte(inicial);
  }
})();
