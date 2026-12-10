"""O tema claro tem de continuar legivel depois de qualquer mexida na paleta.

Duas vezes seguidas uma mudanca de cor passou no olho e reprovou na conta:
primeiro o campo de formulario ficou da cor da pagina, depois a faixa do
boletim escureceu a ponto de sufocar o proprio texto que vai em cima dela. O
caso traicoeiro e o segundo -- medir o texto contra as superficies nao basta,
porque o texto de estado aparece e sobre a lavagem da sua propria cor.

Le o styles.css direto: a fonte da verdade e o arquivo que vai para o ar, nao
uma copia dos valores aqui.
"""
import re
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

AA_CORPO = 4.5
# WCAG 1.4.11: objeto grafico que carrega informacao precisa de 3:1. Linha de
# grafico e exatamente isso -- se duas somem no fundo, a tela perde a funcao.
AA_GRAFICO = 3.0

# Fundos sobre os quais texto comum aparece.
SUPERFICIES = ("void", "panel", "panel-2")
# Texto que precisa ser legivel sobre as superficies.
TEXTOS = ("ink", "ink-dim", "star", "ok", "warn", "bad", "gold", "silver", "bronze")
# Cores de estado que aparecem escritas sobre a lavagem da sua propria cor.
ESTADOS = ("warn", "ok", "bad", "star", "gold")
# A paleta categorica dos graficos, lida pelo static/js/charts.js.
SERIES = tuple(f"series-{n}" for n in range(1, 11))


def _luminancia(cor):
    cor = cor.lstrip("#")
    canais = [int(cor[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    canais = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in canais]
    return 0.2126 * canais[0] + 0.7152 * canais[1] + 0.0722 * canais[2]


def razao(a, b):
    la, lb = _luminancia(a), _luminancia(b)
    maior, menor = max(la, lb), min(la, lb)
    return (maior + 0.05) / (menor + 0.05)


def _tokens_do_tema_claro():
    css = (Path(settings.BASE_DIR).parent / "static" / "css" / "styles.css").read_text(encoding="utf-8")
    inicio = css.index('[data-theme="light"] {')
    bloco = css[inicio:css.index("\n}", inicio)]
    return dict(re.findall(r"(--o-[\w-]+):\s*(#[0-9A-Fa-f]{6})\s*;", bloco))


class ContrasteDoTemaClaro(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.t = _tokens_do_tema_claro()

    def cor(self, nome):
        chave = f"--o-{nome}"
        self.assertIn(chave, self.t, f"{chave} sumiu do tema claro")
        return self.t[chave]

    def test_texto_legivel_sobre_cada_superficie(self):
        for texto in TEXTOS:
            for superficie in SUPERFICIES:
                with self.subTest(texto=texto, superficie=superficie):
                    v = razao(self.cor(texto), self.cor(superficie))
                    self.assertGreaterEqual(
                        v, AA_CORPO,
                        f"--o-{texto} sobre --o-{superficie} da {v:.2f}, abaixo do AA de corpo",
                    )

    def test_texto_de_estado_legivel_sobre_a_sua_propria_lavagem(self):
        for estado in ESTADOS:
            with self.subTest(estado=estado):
                fundo = f"--o-{estado}-bg"
                self.assertIn(
                    fundo, self.t,
                    f"{fundo} precisa ter cor propria no tema claro: lavagem translucida "
                    f"muda junto com a pagina e ja derrubou o contraste duas vezes",
                )
                v = razao(self.cor(estado), self.t[fundo])
                self.assertGreaterEqual(
                    v, AA_CORPO,
                    f"--o-{estado} sobre {fundo} da {v:.2f}, abaixo do AA de corpo",
                )

    def test_cartao_campo_e_borda_se_destacam_da_pagina(self):
        # O que o olho chama de "contraste entre os componentes". O tema escuro,
        # que funciona, separa pagina de cartao em 1.11; o claro nao pode ficar
        # abaixo disso, ou o cartao deixa de existir como objeto.
        for a, b, minimo in (("void", "panel", 1.11), ("field", "void", 1.11), ("line", "panel", 1.39)):
            with self.subTest(par=f"{a}/{b}"):
                v = razao(self.cor(a), self.cor(b))
                self.assertGreaterEqual(
                    v, minimo, f"--o-{a} contra --o-{b} da {v:.3f}, abaixo de {minimo}",
                )

    def test_series_do_grafico_se_veem_sobre_cartao_e_pagina(self):
        # O grafico de progresso do ranking desenha oito series de uma vez. Com
        # quatro delas abaixo de 3:1 a tela deixa de cumprir o que promete.
        for serie in SERIES:
            with self.subTest(serie=serie):
                for superficie in ("panel", "void"):
                    v = razao(self.cor(serie), self.cor(superficie))
                    self.assertGreaterEqual(
                        v, AA_GRAFICO,
                        f"--o-{serie} sobre --o-{superficie} da {v:.2f}, "
                        f"abaixo de {AA_GRAFICO}:1 para objeto grafico",
                    )
