# Success Proposal Business (SPB) — Definição de Negócio

> **Fonte única da verdade do projeto.** Toda taxa, curva e regra usada em
> `gerar_dados.py`, no ETL, no app e nas auditorias vem DESTE arquivo.
> Nada é inventado fora daqui. Alterou aqui → regera tudo.
>
> **Status: APROVADO pela Gabriela em 19/07/2026 (Auditoria 0 ✅).**
> Grafia confirmada: "Success Proposal Business".

---

## 1. A empresa

**Success Proposal Business (SPB)** — SaaS B2B fictícia, fundada em 2023,
sede em São Paulo. Produto: plataforma de CRM + automação comercial para
PMEs (geração de propostas, pipeline, cadências). Opera no Brasil e no
exterior (EUA, Canadá, Portugal, México).

> Grafia: "Success" com dois S (inglês correto) — **confirmar com a Gabriela**.
> Alternativa dela: "Sucess Proposal Business".

Tudo é fictício e gerado por código com seed fixo. Zero dado real de
qualquer empresa (regra SOMAPET). Zero custo (nenhuma API paga).

**Projeto = simulação congelada (portfólio).** Nada roda de verdade nem
continua rodando: nenhum agente executa, nenhum job agendado, nenhuma
rodada acontece. As "rodadas de outreach", os "digests semanais" e os
follow-ups são história passada gerada uma única vez pelo
`gerar_dados.py`. Os scripts auxiliares (`gerar_alertas.py`,
`sync_notion.py`) só rodam manualmente durante a construção do projeto.

## 2. Planos e preços

| Plano    | BRL/mês | USD/mês | Anual (–20%) | Perfil do cliente |
|----------|---------|---------|--------------|-------------------|
| Starter  | R$ 297  | $ 59    | sim          | micro/pequena, 1–3 usuários |
| Pro      | R$ 790  | $ 159   | sim          | PME em crescimento, 4–10 usuários |
| Business | R$ 1.990| $ 399   | sim          | PME estruturada, 10+ usuários, onboarding dedicado |

- Cobrança mensal ou anual (anual = 20% de desconto, pago adiantado; MRR
  contabilizado pelo valor mensal equivalente).
- **Câmbio fixo do projeto: 1 USD = R$ 5,00** (taxa didática, documentada —
  consolidação em BRL no ETL usa sempre essa taxa).

## 3. Operação internacional

- Carteira-alvo: **~60% Brasil (BRL)** e **~40% internacional (USD)**.
- Distribuição internacional aproximada: EUA 50%, Canadá 20%, Portugal 15%,
  México 15% (dos clientes internacionais).
- **Propostas e negociações internacionais são em inglês**: toda
  oportunidade internacional que atinge o estágio Proposta ganha:
  - uma **proposta em inglês** (template com variáveis: empresa, plano,
    pricing em USD, escopo, next steps);
  - um **histórico de negociação em inglês** (2–4 trocas, montadas a partir
    de uma tabela fixa de objeções × respostas — ver §10).

## 4. Time comercial e quotas

| Papel | Nome fictício | Quota mensal (MRR novo) |
|-------|---------------|--------------------------|
| SDR   | Ana Costa     | 60 SQLs/trimestre (≈20/mês) |
| SDR   | Bruno Lima    | 60 SQLs/trimestre |
| SDR   | Carla Nunes   | 60 SQLs/trimestre |
| SDR   | Diego Rocha   | 60 SQLs/trimestre |
| AE    | Elisa Prado   | R$ 9.000 MRR novo/mês |
| AE    | Felipe Souza  | R$ 9.000 MRR novo/mês |
| AE    | Marina Torres (bilíngue) | R$ 12.000 MRR novo/mês (carteira internacional) |
| CS    | Paulo Dias    | churn ≤ 2,5%/mês; expansão ≥ 5% do MRR/trimestre |

- SDRs qualificam (Lead → MQL → SQL) e passam pro AE.
- Marina atende prioritariamente contas internacionais (negociação em EN).
- Quota do time (MRR novo): **R$ 30.000/mês** (soma dos AEs).

## 5. Funil e critérios de passagem

Estágios: **Lead → MQL → SQL → Demo → Proposta → Fechado (Ganho | Perdido)**

| Passagem | Critério |
|----------|----------|
| Lead → MQL | Fit de ICP (segmento PME + cargo decisor) e engajamento mínimo (respondeu contato ou converteu em material) |
| MQL → SQL | Qualificação BANT simplificada pelo SDR: orçamento + necessidade + prazo ≤ 90 dias |
| SQL → Demo | Reunião de demonstração agendada e realizada |
| Demo → Proposta | Interesse confirmado; proposta comercial enviada |
| Proposta → Ganho | Contrato assinado (data de início do cliente) |
| Proposta → Perdido | Motivo obrigatório da tabela fixa (§9) |

- Score de qualificação do lead: 0–100 (ICP + engajamento). MQL exige ≥ 40,
  SQL exige ≥ 60 (valores gerados coerentes com o estágio atingido).

## 6. SLA e cadência de follow-up

- **SLA de 1º toque no lead: 4 horas úteis** (horário comercial 8h–18h,
  seg–sex). Meta: ≥ 85% dos leads dentro do SLA.
- Cadência de follow-up por canal (após um contato sem resposta):
  - **E-mail:** próximo toque em 5 dias
  - **WhatsApp:** próximo toque em 2 dias
  - **Ligação:** próximo toque em 3 dias
- **Máximo 2 follow-ups** sem resposta → oportunidade marcada
  **Perdida — "Sem resposta"** (nunca reaberta; espelho da regra ghosted).
- Contas internacionais: cadência só por e-mail (5 dias), em inglês.

## 7. Taxas-alvo de conversão (faixas para auditoria)

Por etapa (média geral do histórico; a auditoria aceita a faixa):

| Conversão | Alvo | Faixa aceitável |
|-----------|------|-----------------|
| Lead → MQL | 45% | 40–50% |
| MQL → SQL | 50% | 45–55% |
| SQL → Demo | 65% | 60–70% |
| Demo → Proposta | 70% | 65–75% |
| Proposta → Ganho (win rate) | 40% | 35–45% |
| Lead → Ganho (ponta a ponta) | ~4% | 3–6% |

Por canal (Lead → Ganho relativo — referral converte mais que inbound, que
converte mais que outbound; parceiros no meio):

| Canal | Multiplicador vs média | Share dos leads |
|-------|------------------------|-----------------|
| Referral | 2,0× | 10% |
| Inbound | 1,3× | 40% |
| Parceiros | 1,0× | 15% |
| Outbound (outreach) | 0,6× | 35% |

Sub-canais (coluna `subcanal` dos leads): inbound = Site/Blog 45% ·
Google Ads 35% · LinkedIn orgânico 20%; outbound = E-mail frio 55% ·
LinkedIn social selling 30% · Ligação fria 15%; parceiros = Agência
parceira 45% · Eventos/feiras 35% · Comunidades 20%; referral = Indicação
de cliente 80% · Indicação de parceiro 20%.

Justificativa: ordenação padrão de benchmarks públicos de SaaS B2B
(indicação > inbound > outbound em conversão; outbound compensa em volume).
Números exatos são didáticos, escolhidos dentro de faixas plausíveis.

## 8. Histórico, volumes e curva de MRR

- Período: **jan/2025 → jun/2026 (18 meses)**.
- Volumes-alvo: **~4.000 leads**, **~900 oportunidades** (SQL+), **~140
  clientes ativos** ao final. (Nota de consistência: 140 clientes ÷ ~3,5%
  de conversão ponta a ponta ⇒ ~4.000 leads. Inclui a base pré-janela de
  ~45 clientes com funil histórico de 2023–2024 atrás deles, necessária
  para o MRR começar em ~R$ 28k em jan/2025.)
- **MRR final ~R$ 95.000** (consolidado em BRL a 5,00), partindo de
  ~R$ 28.000 em jan/2025 — crescimento médio ~7%/mês com sazonalidade.
- **Churn mensal: 2,5%** (faixa 1,5–3,5%), motivos na tabela §9.
- **Expansão:** ~20% dos clientes fazem upgrade de plano ao longo da vida;
  NRR alvo ~105–110%.
- Sazonalidade (aplicada à geração de leads): dez/jan fracos (0,7×),
  mar–mai e ago–out fortes (1,2×), demais meses 1,0×.
- Ciclo de vendas (SQL → fechamento): Starter 15–25 dias, Pro 25–35 dias,
  Business 35–45 dias (médias; distribuição com variação natural).

## 9. Tabelas fixas

**Motivos de perda:** Preço · Ficou com concorrente · Sem resposta ·
Timing (adiou o projeto) · Sem orçamento · Escolheu solução interna

**Motivos de churn:** Custo/corte de orçamento · Baixo uso/adoção ·
Fechou a empresa · Migrou pra concorrente · Consolidação de ferramentas

**Segmentos de cliente (ICP):** Agências de marketing · Consultorias ·
Distribuidoras B2B · Escolas/edtechs locais · Clínicas e serviços de saúde ·
Imobiliárias · Software houses · E-commerces B2B

## 10. Templates em inglês (propostas e negociação)

- **Proposta (EN):** Executive summary → Scope (plano + módulos) → Pricing
  (USD, mensal e anual) → Implementation timeline → Next steps.
- **Objeções × respostas (tabela fixa para gerar o histórico de negociação):**
  1. "Price is above our budget" → oferta do plano anual (–20%) ou downgrade de plano
  2. "We need a longer trial" → trial estendido de 14 → 30 dias com onboarding assistido
  3. "How does it compare to [competitor]?" → comparação de escopo + case fictício
  4. "We don't have time to migrate" → migração assistida inclusa (Business)
  5. "Can you do quarterly billing?" → sim no Business; nos demais, anual com desconto
- Cada negociação sorteia 2–4 trocas coerentes com o desfecho (ganho: termina
  em aceite; perdido: termina coerente com o motivo de perda).

## 11. Forecast

- Categorias: **Commit** (≥ 80% de chance — Proposta avançada),
  **Best Case** (50–79% — Demo/Proposta inicial), **Pipeline** (< 50% — SQL/Demo).
- Forecast accuracy medida por AE: |realizado − commit| ÷ commit, mensal.
- **Pipeline coverage** alvo: ≥ 3× a quota do mês (pipeline aberto ÷ quota).

## 12. Dados sujos propositais (para a página de Higiene de CRM)

O gerador injeta **~5% de registros com problemas conhecidos e rotulados**
(flag interna `dirty_reason`, invisível nas páginas de negócio):
- Oportunidade sem valor de MRR
- Oportunidade sem data prevista de fechamento
- Conta duplicada (mesmo nome com grafia levemente diferente)
- Lead sem dono (SDR nulo)
- Campo obrigatório de segmento faltando

A página de Higiene deve encontrar **exatamente** esses registros
(auditoria compara com o gabarito das flags).

## 13. Dicionário de métricas RevOps

| Métrica | Definição no projeto |
|---------|----------------------|
| MRR | Receita recorrente mensal consolidada em BRL (câmbio fixo 5,00) |
| ARR | MRR × 12 |
| MRR bridge | MRR do mês = anterior + novo + expansão − contração − churn |
| NRR | (MRR da base existente no fim ÷ MRR da mesma base no início), janela 12m |
| Churn rate | MRR perdido por cancelamento ÷ MRR do início do mês |
| Win rate | Ganhos ÷ (Ganhos + Perdidos), por período/recorte |
| Ciclo médio | Dias de SQL → fechamento (apenas ganhos) |
| Pipeline coverage | Pipeline aberto ponderável ÷ quota do mês |
| Forecast accuracy | 1 − |realizado − commit| ÷ commit |
| CAC (simplificado) | Custo fixo fictício por canal ÷ clientes ganhos do canal |
| LTV (simplificado) | Ticket médio MRR ÷ churn mensal |

Custo fixo fictício por canal (por mês, para o CAC didático): Inbound
R$ 8.000 · Outbound R$ 12.000 · Parceiros R$ 4.000 · Referral R$ 1.000.

## 14. Glossário de siglas

| Sigla | Significado | Em uma frase |
|-------|-------------|--------------|
| RevOps | Revenue Operations | Área que organiza processos, dados e ferramentas de marketing, vendas e CS pra receita crescer de forma previsível |
| SaaS | Software as a Service | Software vendido por assinatura (mensalidade), não por licença única |
| B2B | Business to Business | Empresa que vende pra outras empresas (não pro consumidor final) |
| PME | Pequena e Média Empresa | O cliente-alvo da SPB |
| CRM | Customer Relationship Management | Sistema que guarda contatos, negócios e histórico comercial |
| ICP | Ideal Customer Profile | Perfil do cliente ideal — quem vale a pena prospectar |
| SDR | Sales Development Representative | Vendedor que prospecta e qualifica; não fecha |
| AE | Account Executive | Vendedor que faz demo, negocia e fecha |
| CS | Customer Success | Quem cuida do cliente depois da venda (retenção/expansão) |
| Lead | — | Contato que demonstrou algum interesse |
| MQL | Marketing Qualified Lead | Lead com fit de ICP e engajamento mínimo |
| SQL | Sales Qualified Lead | Lead qualificado pelo SDR (orçamento + necessidade + prazo) |
| BANT | Budget, Authority, Need, Timing | Roteiro clássico de qualificação |
| SLA | Service Level Agreement | Prazo acordado — aqui, 1º toque no lead em 4h úteis |
| KPI | Key Performance Indicator | Indicador-chave de desempenho |
| MRR | Monthly Recurring Revenue | Receita recorrente mensal (soma das assinaturas) |
| ARR | Annual Recurring Revenue | MRR × 12 |
| NRR | Net Revenue Retention | Quanto a base existente cresce/encolhe sozinha (expansão − churn) |
| Churn | — | Cancelamento; taxa de receita perdida por mês |
| Win rate | — | % de propostas que viram contrato |
| Pipeline | — | Conjunto de oportunidades abertas em negociação |
| Pipeline coverage | — | Pipeline aberto ÷ quota (quantas vezes a meta está "coberta") |
| Forecast | — | Previsão de fechamento (Commit / Best Case / Pipeline) |
| CAC | Customer Acquisition Cost | Custo pra conquistar 1 cliente |
| LTV | Lifetime Value | Receita total que 1 cliente gera até sair |
| ETL | Extract, Transform, Load | Extrair, tratar e carregar dados no banco |
| DW / star schema | Data Warehouse / modelo estrela | Banco analítico com tabelas fato + dimensões |
| BI | Business Intelligence | Transformar dados em painéis e decisão |
| DAX | Data Analysis Expressions | Linguagem de medidas do Power BI |

## 15. Módulos do app — o que cada um faz

Cada página do app terá um box **"O que é isso?"** (expander) com esta
explicação curta, em PT e EN:

1. **Visão Executiva de Receita** — foto da receita: MRR, ARR, NRR e a
   "ponte" do MRR (quanto entrou de cliente novo, quanto cresceu por upgrade,
   quanto saiu por churn). Responde: *a receita está crescendo e por quê?*
2. **Funil & Pipeline** — conversão etapa a etapa (Lead→MQL→SQL→Demo→
   Proposta→Ganho), SLA de 1º toque, cobertura de pipeline vs quota e
   negócios parados. Responde: *onde o funil vaza e a meta está coberta?*
3. **Forecast** — previsão Commit/Best Case/Pipeline vs quota vs realizado,
   e a precisão histórica de cada AE. Responde: *vamos bater a meta do mês?*
4. **Negócios & Win/Loss** — taxa de vitória por plano/canal/AE/país, ciclo
   médio e motivos de perda; aba com as propostas e negociações
   internacionais em inglês. Responde: *por que ganhamos e por que perdemos?*
5. **Follow-ups & Cadência** — toques vencidos/no prazo por canal e
   efetividade do 1º vs 2º follow-up. Responde: *estamos cuidando de cada
   negócio no ritmo certo?*
6. **Referrals** — indicações de clientes: quem indica, quanto converte a
   mais e quanto MRR nasce delas. Responde: *quanto vale nossa base como
   canal de venda?*
7. **Mercado & Tendências** — demanda fictícia por segmento × nossa
   conversão. Responde: *onde o mercado aquece e estamos aproveitando?*
8. **Outreach Semanal** — histórico simulado de rodadas de prospecção ativa
   (nenhuma rodada real acontece — é retrato dos dados fictícios):
   leads-alvo encontrados, verificados e aproveitados. Responde: *a máquina
   de outbound está alimentando o funil?*
9. **CRM (Notion)** — atalho pro CRM vivo (pipeline Kanban no Notion) e
   status da última sincronização.
10. **Simulador What-If** — sliders: "e se a conversão de demo subir 5 p.p.?
    e se o churn cair a 2%?" → recalcula MRR e pipeline projetados.
    Responde: *qual alavanca move mais a receita?*
11. **Higiene de CRM** — saúde dos dados: negócios sem valor, sem data,
    contas duplicadas, leads sem dono. Responde: *dá pra confiar nos números
    do CRM?* (dor clássica de RevOps)

12. **Insights (recomendações)** — regras calculadas sobre o banco que
    viram frases de decisão (ex.: "referral converte 2× a média — expandir
    programa de indicação"; "coverage abaixo de 3× — risco de meta";
    "maior queda do funil está na etapa X") + tabela de CAC e ROI por
    canal (receita gerada ÷ custo fixo do canal). Responde: *o que fazer
    com tudo isso?*

Extras: **Digest RevOps semanal** (relatório automático em markdown com
alertas: parado 14+ dias, SLA estourado, forecast em risco) e **toggle
PT/EN** em todas as páginas.

## 16. Regras invioláveis do projeto

1. Zero dado real — tudo gerado por código, seed fixo (`SEED = 42`).
2. Zero custo — nenhuma API paga, nenhuma conta nova obrigatória.
3. Toda taxa/curva tem justificativa NESTE arquivo antes de virar código.
4. Uma etapa por vez; auditoria verde + OK da Gabriela antes de avançar.
5. Notion: escrita só dentro da página-raiz "SPB — CRM"; nada da Rebecca é tocado.
