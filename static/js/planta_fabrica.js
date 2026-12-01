(() => {
    for (const cartao of document.querySelectorAll("[data-projeto-fabrica]")) {
        const linha = cartao.querySelector('select[name="linha"]');
        if (!linha) continue;

        const dados = document.getElementById("posicoes-" + cartao.dataset.projetoFabrica);
        const posicoes = JSON.parse(dados.textContent);
        const peca = cartao.querySelector("[data-previa-planta] [data-peca]");
        const legenda = cartao.querySelector("[data-legenda-linha]");

        function atualizarPrevia() {
            const codigo = linha.selectedOptions[0]?.dataset.codigoLinha || "";
            const local = Object.hasOwn(posicoes, codigo) ? posicoes[codigo] : null;
            peca.hidden = !local;
            peca.dataset.linha = codigo;
            if (local) {
                peca.style.setProperty("--x", local.x + "%");
                peca.style.setProperty("--y", local.y + "%");
                peca.style.setProperty("--largura", local.largura + "%");
            }
            legenda.textContent = !codigo ? "Selecione a linha" :
                (local ? "Linha " + codigo : "Linha " + codigo + " · sem posição na planta");
        }

        linha.addEventListener("change", atualizarPrevia);
        atualizarPrevia();
    }
})();
