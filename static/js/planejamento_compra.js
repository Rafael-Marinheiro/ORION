(function () {
    "use strict";

    const area = document.querySelector("[data-planejamento-compra]");
    const fonte = document.getElementById("dados-planejamento-compra");
    if (!area || !fonte) return;

    const dados = JSON.parse(fonte.textContent);
    const materia = area.querySelector("[name=materia_prima]");
    const fornecedor = area.querySelector("[name=cidade_fornecedora]");
    const quantidade = area.querySelector("[name=quantidade_kg]");
    const resumo = area.querySelector(".o-compra__resumo");
    const aviso = area.querySelector("[data-compra-aviso]");
    const valores = Object.fromEntries(
        [...area.querySelectorAll("[data-compra-valor]")].map(
            item => [item.dataset.compraValor, item]
        )
    );
    const dinheiro = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
    const numero = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 2 });
    const kg = valor => numero.format(valor) + " kg";
    const centavos = valor => Math.round(Number(valor) * 100);
    const moeda = valor => dinheiro.format(valor / 100);

    function filtrarFornecedores() {
        const insumo = dados.insumos[materia.value];
        const permitidos = new Set((insumo?.fornecedores || []).map(String));
        if (!permitidos.has(fornecedor.value)) fornecedor.value = "";
        for (const opcao of fornecedor.options) {
            const indisponivel = opcao.value !== "" && !permitidos.has(opcao.value);
            opcao.disabled = indisponivel;
            opcao.hidden = indisponivel;
        }
        fornecedor.disabled = !permitidos.size;
    }

    function atualizar() {
        const insumo = dados.insumos[materia.value];
        const cidade = dados.fornecedores[fornecedor.value];
        const pedido = quantidade.valueAsNumber;

        valores.saldo.textContent = insumo ? kg(insumo.saldo) : "—";
        valores.limite.textContent = insumo ? kg(insumo.limite) : "—";
        valores.preco.textContent = insumo ? moeda(centavos(insumo.preco_kg)) : "—";
        valores.mercadoria.textContent = "—";
        valores.frete.textContent = "—";
        valores.total.textContent = "—";
        valores.viagens.textContent = "";

        let feedback = "";
        if (insumo && !insumo.fornecedores.length) {
            feedback = "Sem fornecedor habilitado para este insumo.";
        } else if (insumo && Number(insumo.limite) <= 0) {
            feedback = "O limite de compra deste insumo foi atingido nesta rodada.";
        } else if (insumo && pedido > 0) {
            const peso = Math.min(pedido, Number(insumo.limite));
            const mercadoria = valorEmCentavos(centavos(peso), centavos(insumo.preco_kg));
            valores.mercadoria.textContent = moeda(mercadoria);
            if (peso < pedido) {
                feedback = "O limite da rodada ajusta o pedido para " + kg(peso) + ".";
            }
            if (cidade) {
                const viagens = Math.ceil(peso / dados.capacidade_caminhao);
                const distancia = centavos(cidade.distancia);
                const bruto = valorEmCentavos(distancia * viagens, centavos(dados.frete_por_km));
                const retornos = Math.min(viagens, cidade.retornos);
                const desconto = valorEmCentavos(distancia * retornos, centavos(dados.desconto_por_km));
                const frete = Math.max(0, bruto - desconto);
                const total = mercadoria + frete;
                valores.viagens.textContent = viagens === 1 ? "1 viagem" : numero.format(viagens) + " viagens";
                valores.frete.textContent = moeda(frete);
                valores.total.textContent = moeda(total);
                if (total > centavos(dados.caixa)) {
                    feedback += (feedback ? " " : "") + "O total estimado supera o caixa disponível.";
                }
            }
        }

        if (aviso.textContent !== feedback) aviso.textContent = feedback;
        aviso.hidden = !feedback;
    }

    function valorEmCentavos(quantidadeEmCentesimos, precoEmCentavos) {
        return Math.round(quantidadeEmCentesimos * precoEmCentavos / 100);
    }

    materia.addEventListener("change", () => {
        filtrarFornecedores();
        fornecedor.dispatchEvent(new Event("change"));
    });
    fornecedor.addEventListener("change", atualizar);
    quantidade.addEventListener("input", atualizar);

    filtrarFornecedores();
    atualizar();
    resumo.hidden = false;
})();
