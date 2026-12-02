// Projetos (filtro por tipo) e telas (carrossel de celular).
// Cada bloco confere se o seu elemento existe e sai quieto se não existir.
(function () {
  'use strict';

  var reduzMovimento = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* ---------- Projetos: filtro por tipo ---------- */
  function iniciarFiltro() {
    var raiz = document.getElementById('projetos');
    if (!raiz) return;
    var botoes = raiz.querySelectorAll('.pj-filtro');
    // O cartão de chamada (data-sempre) aparece em todo filtro e não entra na contagem.
    var itens = raiz.querySelectorAll('.pj-item:not([data-sempre])');
    if (!botoes.length || !itens.length) return;
    var status = raiz.querySelector('.pj-status');
    var vazia = raiz.querySelector('.pj-vazia');
    var grade = raiz.querySelector('.pj-grade');
    var chamada = raiz.querySelector('.pj-chamada');
    var mostrados = itens.length;

    // O cartão de chamada ocupa o que sobra da última linha, para ela não ficar com buraco.
    function ajustarChamada() {
      if (!grade || !chamada) return;
      var colunas = window.getComputedStyle(grade).gridTemplateColumns.split(' ').length || 1;
      var span = colunas - (mostrados % colunas);
      chamada.style.gridColumn = 'span ' + span;
      chamada.classList.toggle('larga', span > 1);
    }

    function entrar(item) {
      if (reduzMovimento.matches) return;
      item.classList.add('entrando');
      item.addEventListener('animationend', function fim() {
        item.classList.remove('entrando');
        item.removeEventListener('animationend', fim);
      });
    }

    function aplicar(filtro) {
      mostrados = 0;
      Array.prototype.forEach.call(itens, function (item) {
        var categorias = (item.getAttribute('data-categoria') || '').split(/\s+/);
        var mostrar = filtro === 'todos' || categorias.indexOf(filtro) !== -1;
        var estavaOculto = item.hidden;
        item.hidden = !mostrar;
        if (mostrar) {
          mostrados++;
          if (estavaOculto) entrar(item);
        }
      });
      Array.prototype.forEach.call(botoes, function (botao) {
        botao.setAttribute('aria-pressed', botao.getAttribute('data-filtro') === filtro ? 'true' : 'false');
      });
      if (vazia) vazia.hidden = mostrados !== 0;
      if (status) status.textContent = 'Mostrando ' + mostrados + ' de ' + itens.length + ' projetos';
      ajustarChamada();
    }

    Array.prototype.forEach.call(botoes, function (botao) {
      botao.addEventListener('click', function () { aplicar(botao.getAttribute('data-filtro')); });
    });

    // Links "Ver exemplos" dos serviços: levam à grade já filtrada pelo tipo do serviço.
    Array.prototype.forEach.call(document.querySelectorAll('[data-ir-filtro]'), function (link) {
      link.addEventListener('click', function () { aplicar(link.getAttribute('data-ir-filtro')); });
    });

    window.addEventListener('resize', ajustarChamada);
    ajustarChamada();
  }

  /* ---------- Telas: botões e barra de progresso do carrossel ---------- */
  function iniciarCarrossel() {
    var raiz = document.getElementById('telas');
    if (!raiz) return;
    var pista = raiz.querySelector('.pf-pista');
    if (!pista || !pista.children.length) return;

    var cartoes = Array.prototype.slice.call(pista.children);
    var anterior = raiz.querySelector('.pf-anterior');
    var proximo = raiz.querySelector('.pf-proximo');
    var marca = raiz.querySelector('.pf-barra-marca');
    var agendado = false;

    // Passo de uma tela: largura dela mais o espaço entre as duas.
    function passo() {
      return cartoes.length > 1 ? cartoes[1].offsetLeft - cartoes[0].offsetLeft : pista.clientWidth;
    }

    function ir(sentido) {
      pista.scrollBy({ left: sentido * passo(), behavior: reduzMovimento.matches ? 'auto' : 'smooth' });
    }

    function atualizar() {
      agendado = false;
      var max = pista.scrollWidth - pista.clientWidth;
      var noInicio = pista.scrollLeft <= 1;
      var noFim = pista.scrollLeft >= max - 1;
      if (marca) {
        var total = pista.scrollWidth || 1;
        marca.style.width = Math.min(100, pista.clientWidth / total * 100) + '%';
        marca.style.left = (max > 0 ? pista.scrollLeft / total * 100 : 0) + '%';
      }
      // aria-disabled em vez de disabled: o foco do teclado não se perde ao chegar na ponta.
      if (anterior) anterior.setAttribute('aria-disabled', noInicio ? 'true' : 'false');
      if (proximo) proximo.setAttribute('aria-disabled', noFim ? 'true' : 'false');
    }

    function agendar() {
      if (agendado) return;
      agendado = true;
      window.requestAnimationFrame(atualizar);
    }

    function clicar(botao, sentido) {
      if (!botao) return;
      botao.addEventListener('click', function () {
        if (botao.getAttribute('aria-disabled') === 'true') return;
        ir(sentido);
      });
    }
    clicar(anterior, -1);
    clicar(proximo, 1);

    // Teclado: setas, Home e End na pista.
    pista.addEventListener('keydown', function (e) {
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      if (e.key === 'ArrowRight') { e.preventDefault(); ir(1); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); ir(-1); }
      else if (e.key === 'Home') { e.preventDefault(); pista.scrollTo({ left: 0, behavior: reduzMovimento.matches ? 'auto' : 'smooth' }); }
      else if (e.key === 'End') { e.preventDefault(); pista.scrollTo({ left: pista.scrollWidth, behavior: reduzMovimento.matches ? 'auto' : 'smooth' }); }
    });

    pista.addEventListener('scroll', agendar, { passive: true });
    window.addEventListener('resize', agendar);
    // As imagens carregam depois (loading="lazy") e mudam a largura da pista: recalcula quando cada uma chega.
    Array.prototype.forEach.call(pista.querySelectorAll('img'), function (img) {
      if (!img.complete) img.addEventListener('load', agendar);
    });
    atualizar();
  }

  iniciarFiltro();
  iniciarCarrossel();
})();
