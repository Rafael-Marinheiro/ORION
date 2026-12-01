(function () {
    "use strict";

    const guia = document.querySelector("[data-guia-distribuicao]");
    const dados = document.getElementById("orion-guia-distribuicao");
    if (!guia || !dados) return;

    const form = guia.querySelector("[data-form-oferta]");
    if (!form) return;
    const cidade = form.elements.cidade;
    const produto = form.elements.produto;
    const quantidade = form.elements.quantidade;
    const preco = form.elements.preco_unitario;
    const { cidades, origem, produtos_kg, custos_produto, codigos_produto, caminhao_kg } = JSON.parse(dados.textContent);
    const mapa = guia.querySelector("[data-mapa-distribuicao]");
    const numero = new Intl.NumberFormat("pt-BR");
    const moeda = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
    const botoes = new Map();
    const pesquisa = guia.querySelector("[data-pesquisa-mercado]");
    const compra = pesquisa?.querySelector("[data-comprar-pesquisa]");
    const comparacao = pesquisa?.querySelector("[data-comparacao-pracas]");
    const outrasPracas = Array.from(comparacao?.querySelectorAll("select") || []);
    const camada = guia.querySelector("[data-mapa-camada]");
    const escala = guia.querySelector("[data-mapa-escala]");
    const alertaMargem = guia.querySelector("[data-margem-negativa]");
    const simulacao = pesquisa?.querySelector("[data-simulacao-pesquisa]");
    const participacao = simulacao?.querySelector("input");
    const faixaOferta = guia.querySelector("[data-faixa-oferta]");
    const limparFaixa = guia.querySelector("[data-limpar-faixa]");
    let faixaAplicada = null;
    const relatorios = new Map(
        Array.from(guia.querySelectorAll("[data-relatorio-praca]"), relatorio => [
            relatorio.dataset.relatorioPraca, relatorio,
        ]),
    );

    function svg(tag, atributos) {
        const elemento = document.createElementNS("http://www.w3.org/2000/svg", tag);
        for (const [chave, valor] of Object.entries(atributos)) elemento.setAttribute(chave, valor);
        return elemento;
    }

    const desenho = svg("svg", { viewBox: "0 0 680 480", "aria-hidden": "true" });
    const trajeto = svg("line", { x1: origem[0], y1: origem[1], class: "o-guia-mercado__trajeto" });
    desenho.append(trajeto);
    const sede = svg("text", { x: origem[0] - 9, y: origem[1], "text-anchor": "end" });
    sede.textContent = "◆ Natal";
    desenho.append(sede);
    mapa.append(desenho);

    for (const praca of cidades) {
        if (!praca.ponto || !praca.rotulo) continue;
        const [x, y, compacto] = praca.rotulo;
        const [px, py] = praca.ponto;
        const botao = document.createElement("button");
        const nome = document.createElement("span");
        const abreviacao = document.createElement("span");
        botao.type = "button";
        botao.className = "o-guia-mercado__pin";
        botao.style.left = x / 680 * 100 + "%";
        botao.style.top = y / 480 * 100 + "%";
        nome.className = "o-guia-mercado__nome";
        const pesquisada = relatorios.has(String(praca.id));
        nome.textContent = praca.nome + (pesquisada ? " ✓" : "");
        abreviacao.className = "o-guia-mercado__abreviacao";
        abreviacao.textContent = compacto + (pesquisada ? " ✓" : "");
        botao.append(nome, abreviacao);
        botao.setAttribute("aria-label", "Selecionar " + praca.nome + (pesquisada ? ", pesquisa contratada" : ""));
        botao.addEventListener("click", () => {
            cidade.value = String(praca.id);
            cidade.dispatchEvent(new Event("change", { bubbles: true }));
        });
        const guiaDaPraca = svg("line", { x1: px, y1: py, x2: x, y2: y });
        desenho.append(guiaDaPraca, svg("circle", { cx: px, cy: py, r: 3 }));
        mapa.append(botao);
        botoes.set(praca.id, botao);
    }

    function faixaPesquisada(id) {
        const relatorio = relatorios.get(String(id));
        return Array.from(relatorio?.querySelectorAll("[data-pesquisa-produto]") || [])
            .find(linha => linha.dataset.pesquisaProduto === codigos_produto[produto.value]);
    }

    function atualizarCamada() {
        const valores = cidades.map(praca => {
            if (camada.value === "frete") return praca.frete_viagem;
            if (camada.value === "demanda") return produto.value ? praca.limites[produto.value] ?? praca.demanda : null;
            const faixa = faixaPesquisada(praca.id);
            return faixa ? Math.floor((Number(faixa.dataset.minimo) + Number(faixa.dataset.maximo)) / 2) : null;
        });
        const maximo = Math.max(0, ...valores);
        const formatar = camada.value === "frete" ? moeda.format : numero.format;
        const mensagem = maximo > 0
            ? "Tons mais claros indicam valores maiores, até " + formatar(maximo) + (camada.value === "frete" ? "." : " un.")
            : "Selecione um produto com dados para destacar as praças.";
        if (escala.textContent !== mensagem) escala.textContent = mensagem;
        cidades.forEach((praca, i) => {
            const botao = botoes.get(praca.id);
            if (!botao) return;
            const valor = valores[i];
            botao.dataset.intensidade = maximo > 0 && valor !== null ? String(Math.min(3, Math.ceil(valor / maximo * 3))) : "";
            botao.title = valor === null ? praca.nome : praca.nome + " · " + formatar(valor);
        });
    }

    function atualizarPesquisa(praca, viagens) {
        if (!pesquisa) return;
        const selecionada = String(praca?.id || "");
        const pesquisada = relatorios.has(selecionada);
        if (compra) {
            compra.hidden = !praca || pesquisada;
            compra.elements.cidade.value = selecionada;
        }
        if (comparacao) {
            comparacao.hidden = !praca;
            const ids = new Set([selecionada]);
            for (const campo of outrasPracas) {
                if (ids.has(campo.value)) campo.value = "";
                if (campo.value) ids.add(campo.value);
            }
            for (const campo of outrasPracas) {
                for (const opcao of campo.options) {
                    opcao.disabled = opcao.value !== campo.value && ids.has(opcao.value);
                }
            }
            const itens = [praca, ...cidades.filter(item => ids.has(String(item.id)) && item !== praca)]
                .filter(Boolean).map(item => {
                    const li = document.createElement("li");
                    const nome = document.createElement("strong");
                    nome.textContent = item.nome;
                    const teto = produto.value ? numero.format(item.limites[produto.value] ?? item.demanda) + " un." : "selecione o produto";
                    const frete = viagens ? moeda.format(viagens * item.frete_viagem) + " pelo lote" : moeda.format(item.frete_viagem) + " por viagem";
                    const faixa = faixaPesquisada(item.id);
                    let descricao = numero.format(item.distancia) + " km · teto " + teto + " · " + frete;
                    if (faixa) descricao += " · estudo: " + faixa.dataset.minimo + " a " + faixa.dataset.maximo + " un.";
                    const detalhes = document.createElement("span");
                    detalhes.textContent = descricao;
                    li.append(nome, detalhes);
                    return li;
                });
            comparacao.querySelector("[data-comparacao-dados]").replaceChildren(...itens);
        }
        for (const [pracaId, relatorio] of relatorios) {
            relatorio.hidden = pracaId !== selecionada;
        }
        const status = pesquisa.querySelector("[data-pesquisa-status]");
        const mensagem = !praca ? "Selecione uma praça para consultar a pesquisa."
            : pesquisada ? "Pesquisa contratada para " + praca.nome + "."
            : "Sem pesquisa contratada para " + praca.nome + ".";
        if (status.textContent !== mensagem) status.textContent = mensagem;
    }

    function pesoPreco(valor, media) {
        if (valor <= media * .8) return 5;
        if (valor <= media * .9) return 3;
        if (valor <= media) return 2;
        if (valor <= media * 1.1) return 1;
        return .5;
    }

    function atualizarDisputa(praca, unidades, viagens, custo) {
        const area = guia.querySelector("[data-disputa-resultados]");
        const ajuda = guia.querySelector("[data-disputa-ajuda]");
        const precoUnit = preco.valueAsNumber;
        if (faixaAplicada && (faixaAplicada.praca !== praca?.id || faixaAplicada.produto !== produto.value)) faixaAplicada = null;
        if (limparFaixa) limparFaixa.hidden = !faixaAplicada;
        area.hidden = !praca || !viagens || !(precoUnit > 0);
        ajuda.hidden = !area.hidden;
        if (area.hidden) return;

        let demanda = praca.limites[produto.value] ?? praca.demanda;
        const faixa = faixaPesquisada(praca.id);
        if (faixaAplicada && faixa) {
            const baixo = Number(faixa.dataset.minimo);
            const alto = Number(faixa.dataset.maximo);
            demanda = [baixo, Math.floor((baixo + alto) / 2), alto][faixaAplicada.indice];
        }
        const precos = [precoUnit, custo > 0 ? custo * 1.5 : precoUnit, custo > 0 ? custo * 1.7 : precoUnit];
        const media = precos.reduce((soma, valor) => soma + valor, 0) / precos.length;
        const pesos = precos.map(valor => pesoPreco(valor, media));
        const vendas = [0, 0, 0];
        let restante = Math.min(demanda, unidades * 3);
        // Distribui demanda proporcionalmente e realoca o excedente às ofertas com saldo.
        for (let rodada = 0; rodada < vendas.length && restante > 0; rodada++) {
            const abertos = pesos.map((peso, i) => vendas[i] < unidades ? peso : 0);
            const totalPeso = abertos.reduce((soma, peso) => soma + peso, 0);
            const alocacoes = abertos.map((peso, i) => Math.min(unidades - vendas[i], Math.floor(restante * peso / totalPeso)));
            for (const [i, qtd] of alocacoes.entries()) {
                vendas[i] += qtd;
            }
            restante -= alocacoes.reduce((soma, qtd) => soma + qtd, 0);
        }
        // Os arredondamentos da simulação podem deixar poucas unidades por alocar.
        const vendidas = vendas[0];
        const total = vendas.reduce((soma, venda) => soma + venda, 0);
        area.querySelector("[data-disputa-barra]").style.setProperty("--o-fill", (total ? vendidas * 100 / total : 0) + "%");
        const valores = {
            vendas: numero.format(vendidas) + " un.",
            participacao: total ? numero.format(Math.round(vendidas / total * 100)) + "%" : "0%",
            contribuicao: moeda.format(vendidas * (precoUnit - custo) - viagens * praca.frete_viagem),
            demanda: numero.format(demanda) + " un. · " + (faixaAplicada ? "pesquisa" : "teto público"),
            media: moeda.format(media),
            peso: numero.format(pesos[0]),
        };
        for (const [chave, valor] of Object.entries(valores)) {
            const campo = area.querySelector('[data-disputa="' + chave + '"]');
            if (campo.textContent !== valor) campo.textContent = valor;
        }
    }

    function atualizarSimulacao(praca, unidades, viagens) {
        if (!simulacao) return;
        const relatorio = relatorios.get(String(praca?.id));
        simulacao.hidden = !relatorio;
        if (!relatorio) return;

        const faixa = faixaPesquisada(praca.id);
        const precoOfertado = preco?.valueAsNumber;
        const fracao = participacao.valueAsNumber / 100;
        const resultados = simulacao.querySelector("[data-simulacao-resultados]");
        const mensagem = simulacao.querySelector("[data-simulacao-mensagem]");
        const dadosValidos = faixa && viagens && precoOfertado > 0;
        const participacaoValida = Number.isFinite(fracao) && fracao >= 0 && fracao <= 1;
        resultados.hidden = !dadosValidos || !participacaoValida;
        mensagem.hidden = !resultados.hidden;
        if (resultados.hidden) {
            mensagem.textContent = dadosValidos ? "Informe uma participação entre 0% e 100%."
                : "Preencha o produto, a quantidade e o preço no formulário de envio.";
            return;
        }

        const minimo = Number(faixa.dataset.minimo);
        const maximo = Number(faixa.dataset.maximo);
        const desembolso = viagens * praca.frete_viagem + Number(relatorio.dataset.valorPesquisa);
        const vendas = resultados.querySelectorAll("[data-simulacao-vendas]");
        const saldos = resultados.querySelectorAll("[data-simulacao-saldo]");
        [minimo, Math.floor((minimo + maximo) / 2), maximo].forEach((demanda, i) => {
            const vendidas = Math.min(unidades, Math.floor(demanda * fracao));
            vendas[i].textContent = numero.format(vendidas) + " un.";
            saldos[i].textContent = moeda.format(vendidas * (precoOfertado - custos_produto[produto.value]) - desembolso);
        });
    }

    function atualizar() {
        const praca = cidades.find(item => String(item.id) === cidade.value);
        const ponto = praca && praca.ponto;
        trajeto.style.display = ponto ? "" : "none";
        if (ponto) {
            trajeto.setAttribute("x2", ponto[0]);
            trajeto.setAttribute("y2", ponto[1]);
        }
        for (const [id, botao] of botoes) {
            botao.setAttribute("aria-pressed", String(id === praca?.id));
        }
        const peso = produtos_kg[produto.value];
        const custo = custos_produto[produto.value];
        alertaMargem.hidden = !(preco.valueAsNumber > 0 && preco.valueAsNumber < custo);
        const unidades = quantidade.valueAsNumber;
        const viagens = Number.isInteger(unidades) && unidades > 0 && peso > 0
            ? Math.ceil(peso * unidades / caminhao_kg) : null;
        const valores = {
            "praca-escolhida": praca?.nome || "Selecione a praça de destino",
            "distancia": praca ? numero.format(praca.distancia) + " km" : "—",
            "demanda": praca && produto.value ? numero.format(praca.limites[produto.value] ?? praca.demanda) + " un." : "Selecione o produto",
            "custo-unitario": custo === undefined ? "Selecione o produto" : moeda.format(custo),
            "frete-viagem": praca ? moeda.format(praca.frete_viagem) : "—",
            "frete-lote": praca && viagens ? moeda.format(praca.frete_viagem * viagens) + " · " + viagens + (viagens === 1 ? " viagem" : " viagens") : "—",
        };
        for (const [campo, valor] of Object.entries(valores)) {
            const destino = guia.querySelector("[data-" + campo + "]");
            if (destino.textContent !== valor) destino.textContent = valor;
        }
        atualizarCamada();
        atualizarPesquisa(praca, viagens);
        atualizarSimulacao(praca, unidades, viagens);
        atualizarDisputa(praca, unidades, viagens, custo);
    }

    form.addEventListener("change", atualizar);
    quantidade.addEventListener("input", atualizar);
    preco?.addEventListener("input", atualizar);
    for (const campo of outrasPracas) campo.addEventListener("change", atualizar);
    camada.addEventListener("change", atualizar);
    participacao?.addEventListener("input", atualizar);
    guia.querySelector("[data-usar-faixa]")?.addEventListener("click", () => {
        faixaAplicada = { praca: Number(cidade.value), produto: produto.value, indice: Number(faixaOferta.value) };
        atualizar();
    });
    limparFaixa?.addEventListener("click", () => {
        faixaAplicada = null;
        atualizar();
    });
    const pracaRetorno = new URLSearchParams(window.location.search).get("praca");
    if (pracaRetorno && cidades.some(praca => String(praca.id) === pracaRetorno)) {
        cidade.value = pracaRetorno;
    }
    atualizar();
    guia.hidden = false;
})();
