(function () {
  const catalogue = Array.isArray(window.ORION_CATALOGUE) ? window.ORION_CATALOGUE : [];
  const areas = ['Todos', 'Produção', 'Armazém', 'Expedição', 'Equipe'];
  const scenarioKeys = ['standard', 'low-cash', 'people-disabled', 'line-b-disabled', 'round-closed', 'read-only', 'empty', 'loading', 'error'];
  const requestedScenario = new URLSearchParams(window.location.search).get('state');
  const initialScenario = scenarioKeys.includes(requestedScenario) ? requestedScenario : 'standard';
  const baselineStates = {
    troca_rapida: 'Ativo',
    armazenagem: 'Ativo',
    rotas: 'Em implantação',
    manutencao: 'Indisponível',
  };
  const moduleRequirements = {
    producao: 'infrastructure',
    baia_mp: 'infrastructure',
    armazenagem: 'infrastructure',
    frete: 'infrastructure',
    capacitacao_tecnica: 'people',
    ergonomia: 'people',
    valorizacao: 'people',
  };
  const scopeDefinitions = {
    troca_rapida: { kind: 'line', text: 'Uma linha de produção habilitada, escolhida para esta demonstração.' },
    dosagem_inteligente: { kind: 'line', text: 'Uma linha habilitada. A redução de consumo é proposta e não é calculada.' },
    manutencao: { kind: 'line', text: 'Uma linha habilitada com eventos estendidos; não representa prevenção de bloqueio total.' },
    producao: { text: 'Capacidade nominal geral das linhas de produção habilitadas.' },
    armazenagem_regional: { kind: 'place', text: 'Estoque elegível de A e C em uma praça habilitada.' },
    baia_mp: { text: 'Insumos elegíveis na infraestrutura habilitada, observado o limite descrito na ficha.' },
    inventario: { text: 'Estoque na fábrica, condicionado ao evento de quebra; não inclui perdas por vencimento.' },
    armazenagem: { text: 'Estoque interno elegível de A e C, conforme a capacidade descrita no catálogo.' },
    consolidacao: { text: 'Remessas de produtos destinadas à mesma praça.' },
    rotas: { text: 'Produtos e insumos afetados por eventos de retenção.' },
    docas: { text: 'Viagens de produtos com distância positiva.' },
    frete: { text: 'Transporte de insumos e produtos, por viagem.' },
    capacitacao_tecnica: { text: 'Módulo Pessoas; treinamento avulso, se a proposta for ratificada.' },
    ergonomia: { text: 'Módulo Pessoas, condicionado a sobrecarga.' },
    valorizacao: { text: 'Módulo Pessoas, somente nas condições propostas ainda não implementadas.' },
  };
  const $ = (selector, root) => (root || document).querySelector(selector);
  const formatMoney = (amount) => new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL', maximumFractionDigits: 0 }).format(amount);
  const escapeHTML = (value) => String(value ?? '').replace(/[&<>"']/g, (character) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[character]);
  const normalise = (value) => String(value ?? '').toLocaleLowerCase('pt-BR').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  const catalogTotal = catalogue.reduce((sum, item) => sum + Number(item.valor || 0), 0);
  const catalogCount = catalogue.length;
  let selectedItem = null;
  let toastTimer;

  function createDemoState(scenario) {
    const state = {
      scenario,
      cash: scenario === 'low-cash' ? 6500 : 184250,
      roundOpen: !['round-closed', 'read-only'].includes(scenario),
      readOnly: scenario === 'read-only',
      catalogView: ['empty', 'loading', 'error'].includes(scenario) ? scenario : 'ready',
      modules: { people: scenario !== 'people-disabled', infrastructure: true },
      lines: [
        { id: 'A', label: 'Linha A · Produto A', enabled: true },
        { id: 'B', label: 'Linha B · Produto B', enabled: scenario !== 'line-b-disabled' },
        { id: 'C', label: 'Linha C · Produto C', enabled: true },
      ],
      places: ['Recife', 'Natal', 'João Pessoa', 'Fortaleza'],
      states: { ...baselineStates },
      newlyAcquired: new Set(),
    };
    return state;
  }

  const demo = createDemoState(initialScenario);

  function getItem(id) {
    return catalogue.find((item) => item.id === id);
  }

  function getRequiredModule(item) {
    return moduleRequirements[item.id];
  }

  function getOperationalState(item) {
    const required = getRequiredModule(item);
    if (required === 'people' && !demo.modules.people) return 'Indisponível';
    if (required === 'infrastructure' && !demo.modules.infrastructure) return 'Indisponível';
    if (['troca_rapida', 'dosagem_inteligente', 'manutencao'].includes(item.id) && demo.lines.every((line) => !line.enabled)) return 'Indisponível';
    if (item.id === 'armazenagem_regional' && demo.places.length === 0) return 'Indisponível';
    return demo.states[item.id] || 'Disponível';
  }

  function isProposal(item) {
    return Boolean(item.proposta);
  }

  function getScenarioMessage() {
    const messages = {
      standard: 'Protótipo visual · nenhuma contratação real',
      'low-cash': 'Cenário simulado · saldo insuficiente para alguns itens',
      'people-disabled': 'Cenário simulado · módulo Pessoas desabilitado',
      'line-b-disabled': 'Cenário simulado · opções de linha vêm da configuração',
      'round-closed': 'Cenário simulado · rodada encerrada, decisões bloqueadas',
      'read-only': 'Histórico demonstrativo · somente leitura',
      empty: 'Estado visual · catálogo sem resultados',
      loading: 'Estado visual · carregamento simulado, sem consulta de rede',
      error: 'Estado visual · falha simulada, sem consulta de rede',
    };
    return messages[demo.scenario] || messages.standard;
  }

  function updateSummary() {
    const active = catalogue.filter((item) => getOperationalState(item) === 'Ativo');
    const implementing = catalogue.filter((item) => getOperationalState(item) === 'Em implantação');
    const committed = catalogue.filter((item) => ['Ativo', 'Em implantação'].includes(getOperationalState(item)));
    const recurring = committed.reduce((sum, item) => sum + (item.id === 'armazenagem' && getOperationalState(item) === 'Ativo' ? 1000 : 0), 0);
    $('[data-cash]').textContent = formatMoney(demo.cash);
    $('[data-committed]').textContent = formatMoney(committed.reduce((sum, item) => sum + Number(item.valor), 0));
    $('[data-active]').textContent = `${active.length} / ${catalogCount}`;
    $('[data-pending]').textContent = String(implementing.length);
    $('[data-catalog-total]').textContent = formatMoney(catalogTotal);
    $('[data-round-state]').textContent = getScenarioMessage();
    $('[data-round-number]').textContent = demo.roundOpen ? '5 de 8' : demo.scenario === 'read-only' ? '4 · encerrada' : '5 · encerrada';
    const summaryNote = $('.summary-note');
    summaryNote.innerHTML = `Aquisição hipotética dos ${catalogCount} itens: <strong>${formatMoney(catalogTotal)}</strong>. Total sem manutenção, folha ou treinamentos${recurring ? ` · manutenção ativa na demonstração: ${formatMoney(recurring)} por rodada` : ''}.`;
  }

  function renderAreaTabs() {
    const filter = $('#area-filter');
    const currentArea = filter.value || 'Todos';
    filter.innerHTML = areas.map((area) => {
      const count = area === 'Todos' ? catalogCount : catalogue.filter((item) => item.area === area).length;
      return `<option value="${escapeHTML(area)}">${escapeHTML(area)} (${count})</option>`;
    }).join('');
    filter.value = areas.includes(currentArea) ? currentArea : 'Todos';
  }

  function cardMatches(item) {
    const query = normalise($('#search').value);
    const statusFilter = $('#status-filter').value;
    const selectedArea = $('#area-filter').value;
    const areaMatches = selectedArea === 'Todos' || item.area === selectedArea;
    const textMatches = normalise(`${item.nome} ${item.beneficio} ${item.descricao}`).includes(query);
    const state = getOperationalState(item);
    const statusMatches = statusFilter === 'all' || (statusFilter === 'Proposta v2' ? isProposal(item) : state === statusFilter && (!isProposal(item) || statusFilter === 'Indisponível'));
    return areaMatches && textMatches && statusMatches;
  }

  function renderCard(item) {
    const status = getOperationalState(item);
    const statusClass = status === 'Ativo' ? 'tag--active' : status === 'Em implantação' ? 'tag--pending' : '';
    const tags = [
      `<span class="tag">${escapeHTML(item.area)}</span>`,
      isProposal(item) ? '<span class="tag tag--proposal">Proposta v2</span>' : `<span class="tag ${statusClass}">${escapeHTML(status)}</span>`,
    ];
    if (isProposal(item) && status === 'Indisponível') tags.push('<span class="tag">Módulo indisponível</span>');
    const imageName = String(item.imagem || '').split('/').pop();
    return `<article class="card">
      <img src="./assets/${escapeHTML(imageName)}" alt="Arte provisória de ${escapeHTML(item.nome)}" width="960" height="540" loading="lazy">
      <div class="card-body">
        <div class="card-tags">${tags.join('')}</div>
        <h2>${escapeHTML(item.nome)}</h2>
        <p class="benefit">${escapeHTML(item.beneficio)}</p>
        <p class="description">${escapeHTML(item.descricao)}</p>
        <div class="card-bottom"><div><small>Aquisição</small><strong class="price">${formatMoney(Number(item.valor))}</strong></div><button type="button" class="button quiet" data-open-item="${escapeHTML(item.id)}">Ver ficha</button></div>
      </div>
    </article>`;
  }

  function renderCards() {
    const container = $('[data-cards]');
    const count = $('[data-catalog-count]');
    if (demo.catalogView === 'loading') {
      count.textContent = 'Carregamento de demonstração';
      container.innerHTML = '<div class="state-card"><strong>Carregando catálogo…</strong><p>Estado visual ilustrativo. Nenhuma requisição está em andamento.</p><progress aria-label="Carregamento de demonstração"></progress></div>';
      return;
    }
    if (demo.catalogView === 'error') {
      count.textContent = 'Catálogo indisponível neste cenário';
      container.innerHTML = '<div class="state-card" role="alert"><strong>Não foi possível exibir o catálogo</strong><p>Erro de demonstração para revisão do estado de falha. Nenhuma API foi chamada. Selecione “Padrão” no menu de cenários para retomar a consulta local.</p></div>';
      return;
    }
    if (demo.catalogView === 'empty') {
      count.textContent = '0 aprimoramentos';
      container.innerHTML = '<div class="state-card"><strong>Nenhum aprimoramento disponível</strong><p>Estado vazio simulado. Selecione “Padrão” no menu de cenários para voltar a consultar o catálogo local.</p></div>';
      return;
    }
    const filtered = catalogue.filter(cardMatches);
    count.textContent = `${filtered.length} de ${catalogCount} aprimoramento${filtered.length === 1 ? '' : 's'}`;
    container.innerHTML = filtered.length ? filtered.map(renderCard).join('') : '<div class="state-card"><strong>Nenhum resultado para estes filtros</strong><p>Revise a pesquisa ou limpe os filtros para voltar a ver o catálogo.</p><button type="button" class="button secondary" data-clear-filters>Limpar filtros</button></div>';
  }

  function render() {
    updateSummary();
    renderAreaTabs();
    renderCards();
  }

  function requiredScope(item) {
    return scopeDefinitions[item.id] || { text: 'Operação conforme a condição descrita na ficha.' };
  }

  function renderScopeControl(item) {
    const scope = requiredScope(item);
    if (scope.kind === 'line') {
      const enabledLines = demo.lines.filter((line) => line.enabled);
      return `<div class="scope-picker field"><label for="scope-selection">Linha habilitada</label><select id="scope-selection" required aria-invalid="true" aria-describedby="scope-guidance scope-validation"><option value="">Selecione uma linha</option>${enabledLines.map((line) => `<option value="${escapeHTML(line.id)}">${escapeHTML(line.label)}</option>`).join('')}</select><p class="scenario-hint" id="scope-guidance">As opções refletem a configuração deste cenário; linhas desabilitadas não aparecem.</p></div>`;
    }
    if (scope.kind === 'place') {
      return `<div class="scope-picker field"><label for="scope-selection">Praça habilitada</label><select id="scope-selection" required aria-invalid="true" aria-describedby="scope-validation"><option value="">Selecione uma praça</option>${demo.places.map((place) => `<option value="${escapeHTML(place)}">${escapeHTML(place)}</option>`).join('')}</select></div>`;
    }
    return `<p class="scope-text"><strong>Escopo:</strong> ${escapeHTML(scope.text)}</p>`;
  }

  function getBlockReason(item) {
    const required = getRequiredModule(item);
    if (required === 'people' && !demo.modules.people) return 'Módulo Pessoas desabilitado neste cenário de demonstração.';
    if (required === 'infrastructure' && !demo.modules.infrastructure) return 'Módulo Infraestrutura desabilitado neste cenário de demonstração.';
    if (['troca_rapida', 'dosagem_inteligente', 'manutencao'].includes(item.id) && demo.lines.every((line) => !line.enabled)) return 'Nenhuma linha de produção está habilitada neste cenário.';
    if (item.id === 'armazenagem_regional' && demo.places.length === 0) return 'Nenhuma praça está habilitada neste cenário.';
    const status = demo.states[item.id] || 'Disponível';
    if (!isProposal(item) && status !== 'Disponível') return status === 'Indisponível' ? 'Este projeto está indisponível neste cenário.' : 'Este projeto já está ativo ou em implantação na demonstração.';
    if (demo.readOnly) return 'O histórico está em modo somente leitura.';
    if (!demo.roundOpen) return 'A rodada demonstrativa está encerrada.';
    return '';
  }

  function canReview(item) {
    return !getBlockReason(item);
  }

  function selectedScope(item) {
    const scope = requiredScope(item);
    if (!scope.kind) return scope.text;
    return $('#scope-selection')?.value || '';
  }

  function renderDetail(item) {
    selectedItem = item;
    const state = getOperationalState(item);
    const scope = requiredScope(item);
    const blocked = getBlockReason(item);
    const showPurchase = isProposal(item) || state === 'Disponível';
    const actionLabel = isProposal(item) ? 'Revisar demonstração' : 'Simular aquisição';
    const imageName = String(item.imagem || '').split('/').pop();
    const descriptionId = 'dialog-description';
    const statusBadge = isProposal(item) ? '<span class="tag tag--proposal">Proposta v2 · não implementada</span>' : `<span class="tag">${escapeHTML(state)}</span>`;
    const indicatorNote = isProposal(item) ? 'Efeito proposto, não implementado nem calculado neste protótipo.' : 'Indicador de referência do catálogo; o protótipo não recalcula resultados de partida.';
    $('[data-dialog-content]').innerHTML = `<div class="dialog-head"><div><p>${escapeHTML(item.area)} · ficha do projeto</p><div class="card-tags" style="margin:5px 0 0">${statusBadge}</div></div><button class="icon-button" type="button" data-close-dialog aria-label="Fechar ficha">×</button></div>
      <img class="detail-image" src="./assets/${escapeHTML(imageName)}" alt="Arte provisória de ${escapeHTML(item.nome)}" width="960" height="540">
      <div class="dialog-content"><h2 id="dialog-title">${escapeHTML(item.nome)}</h2><p id="${descriptionId}" class="benefit">${escapeHTML(item.beneficio)}</p><p>${escapeHTML(item.descricao)}</p>
        <dl class="detail-grid"><div class="detail-cell"><dt>Valor de aquisição</dt><dd>${formatMoney(Number(item.valor))}</dd></div><div class="detail-cell"><dt>Custo recorrente</dt><dd>${escapeHTML(item.custo_recorrente)}</dd></div><div class="detail-cell"><dt>Ativação de referência</dt><dd>${escapeHTML(item.ativacao)}</dd></div><div class="detail-cell"><dt>Condições do catálogo</dt><dd>${escapeHTML(item.condicoes)}</dd></div></dl>
        <h3>Escopo</h3><p class="scope-text">${escapeHTML(scope.text)}</p>${scope.kind ? renderScopeControl(item) : ''}
        <h3>Indicador associado</h3><ul class="detail-list"><li>${escapeHTML(item.beneficio)}</li><li>${escapeHTML(indicatorNote)}</li></ul>
        <h3>Histórico ilustrativo</h3><div class="history-row"><strong>Rodada 5 · estado de demonstração</strong><p>${escapeHTML(state)} · dado simulado para revisão visual. Nenhum registro ou resultado de partida real foi carregado.</p></div>
        ${isProposal(item) ? '<div class="notice notice--review" style="margin-top:14px"><strong>Proposta v2 · regra pendente</strong><p>A confirmação seguinte é apenas demonstrativa: não debita saldo, não altera estado e não ativa o projeto.</p></div>' : ''}
        ${blocked ? `<div class="notice notice--review" style="margin-top:14px"><strong>Ação bloqueada neste cenário</strong><p>${escapeHTML(blocked)}</p></div>` : ''}
        <p class="validation" id="scope-validation" data-validation role="alert" aria-live="polite" hidden></p>
        <div class="actions"><button type="button" class="button secondary" data-close-dialog>Fechar ficha</button>${showPurchase ? `<button type="button" class="button" data-review-purchase ${blocked ? 'disabled' : ''}>${escapeHTML(actionLabel)}</button>` : ''}</div>
      </div>`;
    const dialog = $('#project-dialog');
    if (!dialog.open) dialog.showModal();
    const scopeSelect = $('#scope-selection', dialog);
    if (scopeSelect) scopeSelect.addEventListener('change', updateDetailAction);
    if (scope.kind) updateDetailAction();
  }

  function updateDetailAction() {
    const button = $('[data-review-purchase]');
    const validation = $('[data-validation]');
    if (!button || !selectedItem) return;
    const scope = requiredScope(selectedItem);
    const value = scope.kind ? selectedScope(selectedItem) : scope.text;
    const blockReason = getBlockReason(selectedItem);
    const missingScope = Boolean(scope.kind && !value);
    const scopeSelect = $('#scope-selection');
    button.disabled = Boolean(blockReason || missingScope);
    if (scopeSelect) scopeSelect.setAttribute('aria-invalid', String(missingScope));
    if (validation) {
      validation.textContent = missingScope ? 'Selecione um escopo habilitado para continuar.' : '';
      validation.hidden = !missingScope;
    }
  }

  function openPurchaseReview() {
    if (!selectedItem) return;
    const scope = requiredScope(selectedItem);
    const scopeValue = selectedScope(selectedItem);
    if (scope.kind && !scopeValue) {
      const validation = $('[data-validation]');
      const scopeSelect = $('#scope-selection');
      if (validation) {
        validation.textContent = 'Selecione um escopo habilitado para continuar.';
        validation.hidden = false;
      }
      scopeSelect?.setAttribute('aria-invalid', 'true');
      scopeSelect?.focus();
      return;
    }
    const item = selectedItem;
    const proposal = isProposal(item);
    const enoughCash = demo.cash >= Number(item.valor);
    const remaining = demo.cash - Number(item.valor);
    const canConfirm = !getBlockReason(item) && enoughCash;
    const activation = proposal ? 'Referência: rodada seguinte, somente se a proposta for ratificada e implementada.' : 'Rodada seguinte · demonstração visual.';
    const balance = proposal ? `${formatMoney(demo.cash)} · saldo permanece inalterado` : enoughCash ? formatMoney(remaining) : 'Não aplicável · saldo insuficiente';
    $('[data-dialog-content]').innerHTML = `<div class="dialog-head"><div><p>Revisão antes de confirmar</p><div class="card-tags" style="margin:5px 0 0">${proposal ? '<span class="tag tag--proposal">Proposta v2</span>' : '<span class="tag">Regra atual · demonstração</span>'}</div></div><button class="icon-button" type="button" data-close-dialog aria-label="Fechar confirmação">×</button></div>
      <div class="dialog-content"><h2 id="dialog-title">Confirmar simulação?</h2><p id="dialog-description">Nenhuma contratação real será enviada. Revise valor, saldo, escopo e ativação.</p>
        <dl class="detail-grid"><div class="detail-cell"><dt>Projeto</dt><dd>${escapeHTML(item.nome)}</dd></div><div class="detail-cell"><dt>${proposal ? 'Valor candidato' : 'Aquisição'}</dt><dd>${formatMoney(Number(item.valor))}</dd></div><div class="detail-cell"><dt>Escopo</dt><dd>${escapeHTML(scopeValue)}</dd></div><div class="detail-cell"><dt>Saldo demonstrativo resultante</dt><dd>${escapeHTML(balance)}</dd></div><div class="detail-cell"><dt>Ativação</dt><dd>${escapeHTML(activation)}</dd></div></dl>
        ${!enoughCash ? `<div class="notice notice--review" role="alert"><strong>Saldo insuficiente</strong><p>Faltam ${formatMoney(Number(item.valor) - demo.cash)} para esta aquisição demonstrativa. A confirmação está desabilitada.</p></div>` : ''}
        ${proposal ? '<div class="notice notice--review" role="note"><strong>Proposta não implementada</strong><p>Esta demonstração não debita o valor, não muda o estado do projeto e não executa regra de negócio.</p></div>' : '<div class="notice" role="note"><strong>Somente estado local da página</strong><p>Confirmar altera apenas esta demonstração em memória; nenhum POST, endpoint ou persistência é utilizado.</p></div>'}
        <div class="actions"><button type="button" class="button secondary" data-back-detail>Voltar à ficha</button><button type="button" class="button secondary" data-close-dialog>Cancelar</button><button type="button" class="button" data-confirm-demo ${canConfirm ? '' : 'disabled'}>Confirmar demonstração</button></div>
      </div>`;
  }

  function showToast(message) {
    const toast = $('[data-toast]');
    toast.textContent = message;
    toast.hidden = false;
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => { toast.hidden = true; }, 5200);
  }

  function clearFilters() {
    $('#search').value = '';
    $('#status-filter').value = 'all';
    $('#area-filter').value = 'Todos';
    render();
  }

  function installEvents() {
    $('#search').addEventListener('input', renderCards);
    $('#area-filter').addEventListener('change', renderCards);
    $('#status-filter').addEventListener('change', renderCards);
    $('#scenario').value = demo.scenario;
    $('#scenario').addEventListener('change', (event) => {
      const nextUrl = new URL(window.location.href);
      if (event.target.value === 'standard') nextUrl.searchParams.delete('state');
      else nextUrl.searchParams.set('state', event.target.value);
      window.location.assign(nextUrl);
    });
    $('[data-cards]').addEventListener('click', (event) => {
      const button = event.target.closest('[data-open-item]');
      if (!button) return;
      const item = getItem(button.dataset.openItem);
      if (item) renderDetail(item);
    });
    $('#project-dialog').addEventListener('click', (event) => {
      if (event.target.closest('[data-close-dialog]')) {
        $('#project-dialog').close();
        return;
      }
      if (event.target.closest('[data-review-purchase]')) {
        if (!event.target.closest('[data-review-purchase]').disabled) openPurchaseReview();
        return;
      }
      if (event.target.closest('[data-back-detail]')) {
        renderDetail(selectedItem);
        return;
      }
      if (event.target.closest('[data-confirm-demo]')) {
        const button = event.target.closest('[data-confirm-demo]');
        if (button.disabled || !selectedItem) return;
        if (!isProposal(selectedItem)) {
          demo.cash -= Number(selectedItem.valor);
          demo.states[selectedItem.id] = 'Em implantação';
          demo.newlyAcquired.add(selectedItem.id);
        }
        const message = isProposal(selectedItem)
          ? 'Demonstração concluída. A proposta permanece sem contratação, débito ou ativação.'
          : 'Simulação local concluída. Saldo e estado mudaram apenas nesta página; nenhum POST foi enviado.';
        $('#project-dialog').close();
        render();
        showToast(message);
      }
    });
    $('[data-cards]').addEventListener('click', (event) => {
      if (event.target.closest('[data-clear-filters]')) clearFilters();
    });
    const themeToggle = $('[data-theme-toggle]');
    themeToggle.addEventListener('click', () => {
      const light = document.documentElement.dataset.theme !== 'light';
      document.documentElement.dataset.theme = light ? 'light' : 'dark';
      themeToggle.setAttribute('aria-pressed', String(light));
      themeToggle.textContent = light ? 'Tema escuro' : 'Tema claro';
    });
    const sidebar = $('[data-sidebar]');
    const menuToggle = $('[data-menu-toggle]');
    menuToggle.addEventListener('click', () => {
      const isOpen = sidebar.dataset.open === 'true';
      sidebar.dataset.open = String(!isOpen);
      menuToggle.setAttribute('aria-expanded', String(!isOpen));
    });
    sidebar.querySelectorAll('.nav a').forEach((link) => link.addEventListener('click', () => {
      sidebar.dataset.open = 'false';
      menuToggle.setAttribute('aria-expanded', 'false');
    }));
  }

  if (!catalogue.length) {
    $('[data-cards]').innerHTML = '<div class="state-card" role="alert"><strong>Catálogo não carregado</strong><p>Confira os arquivos locais da revisão.</p></div>';
    return;
  }
  installEvents();
  render();
})();
