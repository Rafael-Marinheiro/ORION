(function () {
    "use strict";

    const guia = document.querySelector("[data-guia-distribuicao]");
    const dados = document.getElementById("orion-guia-distribuicao");
    if (!guia || !dados) return;

    const form = guia.closest("[data-flow-panel]").querySelector("form");
    const cidade = form.elements.cidade;
    const produto = form.elements.produto;
    const quantidade = form.elements.quantidade;
    const { cidades, origem, produtos_kg, caminhao_kg } = JSON.parse(dados.textContent);
    const mapa = guia.querySelector("[data-mapa-distribuicao]");
    const numero = new Intl.NumberFormat("pt-BR");
    const moeda = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
    const botoes = new Map();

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
        nome.textContent = praca.nome;
        abreviacao.className = "o-guia-mercado__abreviacao";
        abreviacao.textContent = compacto;
        botao.append(nome, abreviacao);
        botao.setAttribute("aria-label", "Selecionar " + praca.nome);
        botao.addEventListener("click", () => {
            cidade.value = String(praca.id);
            cidade.dispatchEvent(new Event("change", { bubbles: true }));
        });
        const guiaDaPraca = svg("line", { x1: px, y1: py, x2: x, y2: y });
        desenho.append(guiaDaPraca, svg("circle", { cx: px, cy: py, r: 3 }));
        mapa.append(botao);
        botoes.set(praca.id, botao);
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
        const unidades = quantidade.valueAsNumber;
        const viagens = Number.isInteger(unidades) && unidades > 0 && peso > 0
            ? Math.ceil(peso * unidades / caminhao_kg) : null;
        const valores = {
            "praca-escolhida": praca?.nome || "Selecione a praça de destino",
            "distancia": praca ? numero.format(praca.distancia) + " km" : "—",
            "demanda": praca && produto.value ? numero.format(praca.limites[produto.value] ?? praca.demanda) + " un." : "Selecione o produto",
            "frete-viagem": praca ? moeda.format(praca.frete_viagem) : "—",
            "frete-lote": praca && viagens ? moeda.format(praca.frete_viagem * viagens) + " · " + viagens + (viagens === 1 ? " viagem" : " viagens") : "—",
        };
        for (const [campo, valor] of Object.entries(valores)) {
            const destino = guia.querySelector("[data-" + campo + "]");
            if (destino.textContent !== valor) destino.textContent = valor;
        }
    }

    form.addEventListener("change", atualizar);
    quantidade.addEventListener("input", atualizar);
    atualizar();
    guia.hidden = false;
})();
