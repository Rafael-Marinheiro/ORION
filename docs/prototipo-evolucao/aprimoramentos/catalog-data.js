// Espelho de data/catalogo.json, para a pagina abrir por file:// sem fetch.
// Trocar um sem o outro faz a pagina mostrar dados diferentes do catalogo.
window.ORION_CATALOGUE = [
  {
    "id": "troca_rapida",
    "area": "Produção",
    "nome": "Ferramental de troca rápida",
    "valor": 9000,
    "beneficio": "+8 p.p. de capacidade nominal",
    "descricao": "Aumenta a capacidade nominal equivalente da linha escolhida. Soma-se aos 15% de automação geral.",
    "condicoes": "Linha habilitada.",
    "legado": "troca_rapida",
    "proposta": false,
    "imagem": "assets/troca_rapida.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "Nenhum custo recorrente específico no projeto"
  },
  {
    "id": "dosagem_inteligente",
    "area": "Produção",
    "nome": "Sistema de dosagem inteligente",
    "valor": 16000,
    "beneficio": "−5% de consumo de insumos",
    "descricao": "Reduz em 5% o consumo de insumos da linha selecionada. A composição do §6.1 não é alterada: o peso do produto, e com ele o frete, continua o mesmo. O teto por insumo e o consumo usam o mesmo fator.",
    "condicoes": "Linha habilitada; implementado em 07/12/2026, pendente de ratificação.",
    "legado": "celula",
    "proposta": true,
    "imagem": "assets/dosagem_inteligente.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "Nenhum custo recorrente específico no projeto"
  },
  {
    "id": "manutencao",
    "area": "Produção",
    "nome": "Manutenção preditiva",
    "valor": 8000,
    "beneficio": "50% das perdas parciais recuperadas",
    "descricao": "Recupera metade dos minutos perdidos por falha parcial na linha escolhida; não evita bloqueio total.",
    "condicoes": "Linha habilitada; eventos estendidos.",
    "legado": "manutencao",
    "proposta": false,
    "imagem": "assets/manutencao.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "Nenhum custo recorrente específico no projeto"
  },
  {
    "id": "producao",
    "area": "Produção",
    "nome": "Linhas automatizadas",
    "valor": 60000,
    "beneficio": "+15% de capacidade nominal geral",
    "descricao": "Aumenta o fator de processo de 1 para 1,15 nas linhas. Não garante produção efetiva nem vendas.",
    "condicoes": "Infraestrutura habilitada.",
    "legado": "producao",
    "proposta": false,
    "imagem": "assets/producao.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "Nenhum custo recorrente específico no projeto"
  },
  {
    "id": "armazenagem_regional",
    "area": "Armazém",
    "nome": "Centro de armazenagem regional",
    "valor": 8500,
    "beneficio": "−25% na taxa da praça escolhida",
    "descricao": "A taxa de armazenagem de A e C parado na praça selecionada cai de 2% para 1,5%. Base própria: o estoque de praça nunca entrou na parcela elegível da fábrica.",
    "condicoes": "Praça habilitada; implementado em 07/12/2026, pendente de ratificação.",
    "legado": "estantes",
    "proposta": true,
    "imagem": "assets/armazenagem_regional.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "Nenhum custo recorrente específico no projeto"
  },
  {
    "id": "baia_mp",
    "area": "Armazém",
    "nome": "Baia de matérias-primas",
    "valor": 6000,
    "beneficio": "−15% na taxa de até 120 t",
    "descricao": "Desconto na taxa de 2% sobre o valor dos insumos elegíveis, até 120 t; taxa efetiva de 1,7%.",
    "condicoes": "Infraestrutura habilitada.",
    "legado": "baia_mp",
    "proposta": false,
    "imagem": "assets/baia_mp.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "Nenhum custo recorrente específico no projeto"
  },
  {
    "id": "inventario",
    "area": "Armazém",
    "nome": "Inventário com rastreabilidade",
    "valor": 7000,
    "beneficio": "−30% das perdas por quebra",
    "descricao": "Reduz perdas de estoque na fábrica por evento de quebra; exemplo: 10% passa a 7%. Não evita vencimento.",
    "condicoes": "Evento de quebra de estoque.",
    "legado": "inventario",
    "proposta": false,
    "imagem": "assets/inventario.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "Nenhum custo recorrente específico no projeto"
  },
  {
    "id": "armazenagem",
    "area": "Armazém",
    "nome": "Armazenagem eficiente",
    "valor": 24000,
    "beneficio": "240 → 360 t de capacidade",
    "descricao": "Desconto de 15% sobre a taxa de armazenagem de A e C elegíveis dentro da fábrica. Manutenção de R$ 1.000 por rodada ativa.",
    "condicoes": "Infraestrutura habilitada.",
    "legado": "armazenagem",
    "proposta": false,
    "imagem": "assets/armazenagem.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "R$ 1.000 por rodada ativa"
  },
  {
    "id": "consolidacao",
    "area": "Expedição",
    "nome": "Terminal de consolidação",
    "valor": 12000,
    "beneficio": "Menos viagens por praça",
    "descricao": "Agrupa remessas de produtos à mesma praça; economia depende das cargas, capacidade e distância.",
    "condicoes": "Envios elegíveis para a mesma praça.",
    "legado": "consolidacao",
    "proposta": false,
    "imagem": "assets/consolidacao.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "Nenhum custo recorrente específico no projeto"
  },
  {
    "id": "rotas",
    "area": "Expedição",
    "nome": "Transportadora reserva",
    "valor": 8000,
    "beneficio": "−20% da retenção por eventos",
    "descricao": "Reduz relativamente a retenção de produtos e insumos; 30% passa a 24%. Não garante entrega.",
    "condicoes": "Evento com retenção.",
    "legado": "rotas",
    "proposta": false,
    "imagem": "assets/rotas.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "Nenhum custo recorrente específico no projeto"
  },
  {
    "id": "docas",
    "area": "Expedição",
    "nome": "Docas de carga rápida",
    "valor": 4000,
    "beneficio": "R$ 500 → R$ 400 por viagem",
    "descricao": "Reduz em R$ 100 o componente fixo de carga e descarga por viagem de produtos, antes de fatores de eventos aplicáveis.",
    "condicoes": "Viagem de produtos com distância positiva.",
    "legado": "docas",
    "proposta": false,
    "imagem": "assets/docas.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "Nenhum custo recorrente específico no projeto"
  },
  {
    "id": "frete",
    "area": "Expedição",
    "nome": "Frota ampliada",
    "valor": 48000,
    "beneficio": "12 → 18 t por viagem",
    "descricao": "Eleva a capacidade por viagem em 50%, para insumos e produtos. A economia depende da quantidade de viagens.",
    "condicoes": "Infraestrutura habilitada.",
    "legado": "frete",
    "proposta": false,
    "imagem": "assets/frete.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "Nenhum custo recorrente específico no projeto"
  },
  {
    "id": "capacitacao_tecnica",
    "area": "Equipe",
    "nome": "Centro de capacitação técnica",
    "valor": 7000,
    "beneficio": "−25% no custo do treinamento",
    "descricao": "O treinamento por rodada passa de R$ 12.000 para R$ 9.000, mantendo os +5 pontos. O centro de treinamento antigo continua com os +7 pontos a R$ 12.000 para quem o comprou.",
    "condicoes": "Módulo Pessoas; implementado em 07/12/2026, pendente de ratificação.",
    "legado": "treinamento",
    "proposta": true,
    "imagem": "assets/capacitacao_tecnica.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "Treinamento avulso proposto R$ 9.000"
  },
  {
    "id": "ergonomia",
    "area": "Equipe",
    "nome": "Estações ergonômicas",
    "valor": 8000,
    "beneficio": "Até 2 pontos preservados",
    "descricao": "Recupera até dois pontos de satisfação perdidos por sobrecarga; respeita o teto de 100 pontos.",
    "condicoes": "Módulo Pessoas; sobrecarga.",
    "legado": "ergonomia",
    "proposta": false,
    "imagem": "assets/ergonomia.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "Nenhum custo recorrente específico no projeto"
  },
  {
    "id": "valorizacao",
    "area": "Equipe",
    "nome": "Programa de valorização profissional",
    "valor": 7000,
    "beneficio": "+2 pontos por rodada elegível",
    "descricao": "Acrescenta 2 pontos de satisfação nas rodadas em que houve produção efetiva e a carga de trabalho ficou entre 65% e 80%. Respeita o teto de 100: no teto, o ganho publicado é zero.",
    "condicoes": "Módulo Pessoas; implementado em 07/12/2026, pendente de ratificação.",
    "legado": "reserva",
    "proposta": true,
    "imagem": "assets/valorizacao.webp",
    "origem_arte": "Pacote ORION-15-cards-PNG-v3, 07/12/2026: render proprio por aprimoramento.",
    "resolucao_origem": [
      1672,
      941
    ],
    "ativacao": "rodada seguinte",
    "custo_recorrente": "Nenhum custo recorrente específico no projeto"
  }
];
