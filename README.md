# Success Proposal Business — Revenue Operations Analytics

**English overview | Synthetic B2B SaaS case study**

A revenue operations portfolio project that connects pipeline analysis with commercial decisions. The fictional company has 18 months of generated history and domestic and international accounts.

- **Revenue analytics:** MRR, ARR, NRR and the monthly revenue bridge.
- **Sales operations:** stage conversion, first-touch SLA, pipeline coverage, deal aging and win/loss analysis.
- **Decision support:** rule-based recovery scenarios, next-step recommendations and estimated recoverable recurring revenue.
- **Technical workflow:** Python data generation and ETL → SQLite dimensional model → bilingual Streamlit and Plotly application, with documented DAX measures.
- **Validation:** independent KPI audit scripts and reproducible synthetic data.

[ETL source](etl_pipeline.py) · [Scenario model](modelo_whatif.py) · [Dashboard pages](pages/) · [KPI audit](auditoria_etapa3_kpis.py) · [DAX measures](powerbi/MEDIDAS_DAX.md)

This is a simulated case study, not a claim of actual SaaS revenue or measured business impact. The original Portuguese documentation and setup instructions follow.

---

# Success Proposal Business — Painel de RevOps

RevOps Analytics Dashboard focused on pipeline visibility, sales performance
and revenue optimization.

Construí este painel do zero para acompanhar a operação comercial de uma SaaS
B2B de ponta a ponta: da geração dos dados ao produto que a pessoa usa. A
empresa — **Success Proposal Business (SPB)** — é fictícia, e todos os dados
são gerados por código. A carteira é 60% Brasil e 40% internacional, com 18
meses de histórico.

## O que o painel responde

**Visão executiva de receita** — MRR, ARR, NRR e a ponte do MRR (cliente novo,
expansão e churn, mês a mês). A receita está crescendo, e por quê.

**Funil & pipeline** — conversão etapa a etapa (Lead → MQL → SQL → Demo →
Proposta → Ganho), SLA de primeiro toque, cobertura de pipeline vs meta e
negócios parados. Onde o funil vaza.

**Negócios & win/loss** — win rate por plano, ciclo médio de venda e motivos
de perda, mais as propostas e negociações das contas internacionais, em
inglês. Por que ganhamos e por que perdemos. (Win rate tem uma definição só —
ganhos ÷ propostas fechadas — em todos os gráficos.)

**Plano de ação** — pega os negócios perdidos e o pipeline parado e propõe
uma jogada concreta para cada caso: win-back por motivo de perda, ofertas de
fechamento (desconto imediato, prazo estendido, upsell premium) e o próximo
passo por estágio, com estimativa do MRR recuperável. Onde o dado vira
decisão.

Cada página abre com uma explicação curta das siglas e traz leituras
automáticas do dado — o painel também explica quem lê.

## Como foi construído

Dados → ETL → banco → duas frentes de consumo (app e Power BI).

- **Geração de dados** (`gerar_dados.py`): 18 meses calibrados por regras de
  negócio (taxas de conversão por canal, SLA, churn, sazonalidade). Semente
  fixa — o resultado é sempre o mesmo.
- **ETL** (`etl_pipeline.py`): modelo estrela em SQLite (`spb.db`) com tabela
  de MRR mensal para a ponte de receita.
- **App** (`app.py` + `pages/`): Streamlit com login, navegação, visual próprio
  e alternância PT/EN.
- **Qualidade** (`auditoria_etapa*.py`): auditorias que recalculam cada número
  de forma independente e bloqueiam qualquer divergência.
- **BI** (`powerbi/`): as mesmas métricas em medidas DAX, com gabarito numérico.

## Stack

Python · SQL (modelo estrela) · Streamlit · Plotly · Power BI / DAX

## Rodar localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

Para ativar o login, defina `SENHA_APP` em `.streamlit/secrets.toml` (local) ou
nos Secrets do Streamlit Community Cloud (deploy).
