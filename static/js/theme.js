/* ORION - tema, navegacao e contagem regressiva da rodada.
   Sem dependencias. Tudo degrada para o HTML servido pelo Django. */

(function () {
    'use strict';

    /* --- tema ---------------------------------------------------------- */
    var root = document.documentElement;
    var select = document.querySelector('[data-theme-select]');

    function store(key, value) {
        try { localStorage.setItem(key, value); } catch (e) { /* storage bloqueado */ }
    }

    if (select) {
        select.value = root.dataset.theme === 'light' ? 'light' : 'dark';
        select.addEventListener('change', function () {
            root.dataset.theme = select.value;
            store('orion-theme', select.value);
        });
    }

    /* --- navegacao movel ----------------------------------------------- */
    var navToggle = document.querySelector('[data-nav-toggle]');
    var navLinks = document.querySelector('[data-nav-links]');

    if (navToggle && navLinks) {
        navToggle.addEventListener('click', function () {
            var open = navLinks.dataset.open === 'true';
            navLinks.dataset.open = open ? 'false' : 'true';
            navToggle.setAttribute('aria-expanded', open ? 'false' : 'true');
        });
    }

    /* --- fluxo de decisao ---------------------------------------------- */
    var flow = document.querySelector('[data-decision-flow]');

    if (flow) {
        var steps = Array.prototype.slice.call(flow.querySelectorAll('[data-flow-target]'));
        var panels = Array.prototype.slice.call(document.querySelectorAll('[data-flow-panel]'));
        var flowStatus = flow.querySelector('[data-flow-status]');
        var navegacao = flow.querySelector('[data-flow-navigation]');
        var anterior = flow.querySelector('[data-flow-previous]');
        var proxima = flow.querySelector('[data-flow-next]');
        var atual = 0;

        function showStep(target, focusStep) {
            atual = steps.findIndex(function (step) { return step.dataset.flowTarget === target; });
            steps.forEach(function (step) {
                var selected = step.dataset.flowTarget === target;
                step.setAttribute('aria-selected', selected ? 'true' : 'false');
                step.tabIndex = selected ? 0 : -1;
                step.classList.toggle('is-active', selected);
                if (selected && focusStep) { step.focus(); }
            });
            panels.forEach(function (panel) {
                panel.hidden = panel.dataset.flowPanel !== target;
            });
            flow.dataset.ready = 'true';
            if (navegacao) {
                navegacao.hidden = false;
                anterior.disabled = atual === 0;
                proxima.disabled = atual === steps.length - 1;
            }
            if (flowStatus) {
                var current = steps.filter(function (step) { return step.dataset.flowTarget === target; })[0];
                flowStatus.textContent = current ? 'Etapa ' + current.querySelector('span').textContent + ' · ' + current.querySelector('b').textContent + '.' : '';
            }
        }

        steps.forEach(function (step, index) {
            step.addEventListener('click', function () { showStep(step.dataset.flowTarget, false); });
            step.addEventListener('keydown', function (event) {
                if (event.key !== 'ArrowRight' && event.key !== 'ArrowLeft') { return; }
                event.preventDefault();
                var next = event.key === 'ArrowRight' ? (index + 1) % steps.length : (index - 1 + steps.length) % steps.length;
                showStep(steps[next].dataset.flowTarget, true);
            });
        });
        function abrirEtapaDaAncora() {
            var alvo = document.getElementById(window.location.hash.slice(1));
            var etapa = alvo && alvo.closest('[data-flow-panel]');
            if (etapa) showStep(etapa.dataset.flowPanel, false);
            return etapa;
        }
        if (navegacao) {
            anterior.addEventListener('click', function () { if (atual > 0) showStep(steps[atual - 1].dataset.flowTarget, true); });
            proxima.addEventListener('click', function () { if (atual < steps.length - 1) showStep(steps[atual + 1].dataset.flowTarget, true); });
        }
        if (!abrirEtapaDaAncora()) showStep('compra', false);
        window.addEventListener('hashchange', abrirEtapaDaAncora);
    }

    var seletorAreas = document.querySelector('[data-area-switcher]');
    if (seletorAreas) {
        var areas = Array.from(document.querySelectorAll('[data-area-panel]'));
        var atalhos = Array.from(seletorAreas.querySelectorAll('a[href^="#"]'));
        var mostrarArea = function () {
            var id = window.location.hash.slice(1);
            var ativa = areas.find(function (area) { return area.id === id; }) || areas[0];
            areas.forEach(function (area) { area.hidden = area !== ativa; });
            atalhos.forEach(function (atalho) {
                if (atalho.hash === '#' + ativa.id) atalho.setAttribute('aria-current', 'location');
                else atalho.removeAttribute('aria-current');
            });
        };
        window.addEventListener('hashchange', mostrarArea);
        mostrarArea();
    }

    document.querySelectorAll('[data-faixas-pesquisa]').forEach(function (lista) {
        var itens = Array.from(lista.querySelectorAll('[data-pesquisa-produto]'));
        var teto = Math.max(1, ...itens.map(function (item) { return Number(item.dataset.maximo); }));
        itens.forEach(function (item) {
            var minimo = Number(item.dataset.minimo);
            var maximo = Number(item.dataset.maximo);
            item.style.setProperty('--faixa-inicio', minimo * 100 / teto + '%');
            item.style.setProperty('--faixa-tamanho', (maximo - minimo) * 100 / teto + '%');
        });
    });

    /* --- menu de gestao ------------------------------------------------- */
    /* O menu do professor tem mais de um grupo (10.4): abrir um fecha o
       outro, senao os dois paineis se sobrepoem. */
    var menuToggles = document.querySelectorAll('[data-menu-toggle]');

    function fecharMenus(exceto) {
        for (var i = 0; i < menuToggles.length; i++) {
            if (menuToggles[i] !== exceto) {
                menuToggles[i].setAttribute('aria-expanded', 'false');
            }
        }
    }

    for (var m = 0; m < menuToggles.length; m++) {
        (function (menuToggle) {
            menuToggle.addEventListener('click', function (event) {
                event.stopPropagation();
                var open = menuToggle.getAttribute('aria-expanded') === 'true';
                fecharMenus(menuToggle);
                menuToggle.setAttribute('aria-expanded', open ? 'false' : 'true');
            });
        }(menuToggles[m]));
    }

    if (menuToggles.length) {
        document.addEventListener('click', function () { fecharMenus(null); });
        document.addEventListener('keydown', function (event) {
            if (event.key === 'Escape') { fecharMenus(null); }
        });
    }

    /* --- boletim da rodada ---------------------------------------------- */
    /* A noticia chega uma vez. Reanimar a cada navegacao transformaria a
       manchete em ruido, e o aluno passaria a ignora-la -- que e o oposto
       do que ela existe para fazer. */
    var boletim = document.querySelector('[data-boletim]');

    if (boletim) {
        var rodada = boletim.dataset.rodada || '0';
        var chave = 'orion-boletim-visto';
        var visto = null;
        try { visto = localStorage.getItem(chave); } catch (e) { /* storage bloqueado */ }

        if (visto !== rodada) {
            boletim.dataset.novo = 'true';
            store(chave, rodada);
        }
    }

    /* --- contagem regressiva da rodada ---------------------------------- */
    /* O servidor ja entrega a data de fechamento formatada. Isto so a
       transforma em tempo restante e marca urgencia visual. */
    var clock = document.querySelector('[data-deadline]');
    var output = clock && clock.querySelector('[data-countdown]');
    var status = document.querySelector('[data-countdown-status]');

    if (clock && output) {
        var deadline = new Date(clock.dataset.deadline);

        if (!isNaN(deadline.getTime())) {
            var lastAnnounced = null;

            var tick = function () {
                var restante = deadline - new Date();

                if (restante <= 0) {
                    clock.dataset.state = 'expired';
                    clock.firstElementChild.textContent = 'Fechada em';
                    output.textContent = deadline.toLocaleString('pt-BR', {
                        day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit'
                    });
                    if (status) { status.textContent = 'A rodada foi fechada.'; }
                    return;
                }

                var totalMin = Math.floor(restante / 60000);
                var h = Math.floor(totalMin / 60);
                var m = totalMin % 60;
                var s = Math.floor((restante % 60000) / 1000);

                output.textContent = h > 0
                    ? h + 'h ' + String(m).padStart(2, '0') + 'min'
                    : String(m).padStart(2, '0') + ':' + String(s).padStart(2, '0');

                var estado = totalMin < 60 ? 'urgent' : 'normal';
                /* A virada para a ultima hora e o unico momento em que a
                   interface se move sozinha. Uma vez so, nao a cada tick. */
                if (estado === 'urgent' && clock.dataset.state !== 'urgent') {
                    clock.dataset.virada = '';
                    setTimeout(function () { delete clock.dataset.virada; }, 400);
                }
                clock.dataset.state = estado;

                /* anuncia so nas viradas que importam, nao a cada segundo */
                if (status) {
                    var marco = null;
                    if (totalMin === 60) { marco = 'Falta 1 hora para o fechamento da rodada.'; }
                    else if (totalMin === 15) { marco = 'Faltam 15 minutos para o fechamento da rodada.'; }
                    else if (totalMin === 5) { marco = 'Faltam 5 minutos para o fechamento da rodada.'; }
                    if (marco && marco !== lastAnnounced) {
                        status.textContent = marco;
                        lastAnnounced = marco;
                    }
                }

                window.setTimeout(tick, totalMin >= 60 ? 30000 : 1000);
            };

            tick();
        }
    }

    /* --- realce da praca sob o cursor ----------------------------------- */
    /* Mapa e lista mostram a mesma praca em dois lugares. Apontar para uma
       delas acende as duas e apaga as outras. Sem este script os dois
       seguem legiveis: o realce e acrescimo, nao suporte. */
    var pracas = document.querySelector('[data-pracas]');

    if (pracas) {
        var alvos = pracas.querySelectorAll('[data-praca]');

        var realcar = function (nome) {
            for (var i = 0; i < alvos.length; i++) {
                var alvo = alvos[i];
                var igual = alvo.dataset.praca === nome;
                alvo.classList.toggle('is-realce', nome !== null && igual);
                alvo.classList.toggle('is-apagado', nome !== null && !igual);
            }
        };

        var daPraca = function (evento) {
            var alvo = evento.target.closest && evento.target.closest('[data-praca]');
            return alvo ? alvo.dataset.praca : null;
        };

        pracas.addEventListener('pointerover', function (evento) {
            var nome = daPraca(evento);
            if (nome) { realcar(nome); }
        });
        pracas.addEventListener('focusin', function (evento) {
            var nome = daPraca(evento);
            if (nome) { realcar(nome); }
        });
        pracas.addEventListener('pointerleave', function () { realcar(null); });
        pracas.addEventListener('focusout', function () { realcar(null); });
    }

    document.querySelectorAll('[data-submit-confirm]').forEach(function (form) {
        form.addEventListener('submit', function (event) {
            var vazio = form.dataset.emptySubmission === 'true';
            var mensagem = vazio
                ? 'Nenhuma decisão foi registrada. Confirma o envio de uma rodada sem alterações? A edição será encerrada.'
                : 'Confirma o envio? Depois disso, a rodada ficará bloqueada para alterações.';
            if (!window.confirm(mensagem)) { event.preventDefault(); }
        });
    });
}());
