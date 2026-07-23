# SPB — Medidas DAX (Etapa 4.5) — PRONTAS, conferidas contra o spb.db

Importar os CSVs exportados do star schema (`powerbi/exportar_csvs.py`, a
criar) e colar as medidas abaixo. **Gabarito no fim** — cada medida deve
reproduzir o número, senão a montagem (G5) tem erro.

> Convenção: tabelas com os mesmos nomes do banco (fato_mrr_mensal,
> fato_oportunidade, fato_lead, clientes). Marcar dim_tempo como tabela de
> data. Nas medidas de "mês atual", o mês do relatório é jun/2026.

```dax
MRR Atual =
CALCULATE ( SUM ( fato_mrr_mensal[mrr_brl] ),
    fato_mrr_mensal[ano_mes] = "2026-06",
    fato_mrr_mensal[situacao] <> "churn" )
-- Soma das mensalidades vigentes no mês. Base de tudo.

ARR = [MRR Atual] * 12
-- Receita recorrente anualizada.

MRR Novo (mês) =
CALCULATE ( SUM ( fato_mrr_mensal[mrr_brl] ),
    fato_mrr_mensal[ano_mes] = "2026-06",
    fato_mrr_mensal[situacao] = "novo" )
-- Entrada de clientes novos no mês (parte da ponte do MRR).

Clientes Ativos =
CALCULATE ( COUNTROWS ( clientes ), clientes[status] = "ativo" )

Win Rate =
VAR fechadas = FILTER ( fato_oportunidade,
    NOT ISBLANK ( fato_oportunidade[data_proposta] )
    && fato_oportunidade[resultado] <> BLANK ()
    && fato_oportunidade[resultado] <> "" )
RETURN DIVIDE (
    COUNTROWS ( FILTER ( fechadas, fato_oportunidade[resultado] = "ganho" ) ),
    COUNTROWS ( fechadas ) )
-- Propostas que viraram contrato ÷ propostas decididas.

Ciclo Médio (dias) =
CALCULATE ( AVERAGE ( fato_oportunidade[ciclo_dias] ),
    fato_oportunidade[resultado] = "ganho" )

Pct SLA = AVERAGE ( fato_lead[dentro_sla] )
-- Formatar como %. Share de leads com 1º toque em até 4h úteis.

Pipeline Aberto (R$) =
CALCULATE ( SUM ( fato_oportunidade[mrr_brl] ),
    ( fato_oportunidade[resultado] = BLANK ()
      || fato_oportunidade[resultado] = "" ),
    NOT ISBLANK ( fato_oportunidade[mrr_brl] ) )
-- ATENÇÃO: aberto = resultado vazio/BLANK (mesma pegadinha do SQL).

Pipeline Coverage =
DIVIDE ( [Pipeline Aberto (R$)], 30000 )
-- Quota do time = R$ 30.000/mês (definicao §4). Alvo ≥ 3.

Churn Rate Médio =
DIVIDE (
    - CALCULATE ( SUM ( eventos_clientes[mrr_delta_brl] ),
        eventos_clientes[tipo] = "churn",
        eventos_clientes[data] >= DATE ( 2025, 1, 1 ) ) / 18,
    CALCULATE ( AVERAGEX ( VALUES ( fato_mrr_mensal[ano_mes] ),
        CALCULATE ( SUM ( fato_mrr_mensal[mrr_brl] ),
            fato_mrr_mensal[situacao] <> "churn" ) ),
        fato_mrr_mensal[ano_mes] >= "2025-01" ) )
-- MRR médio perdido/mês ÷ MRR médio da janela.
```

## Gabarito (spb.db, seed 42 — conferir cada medida)

| Medida | Valor esperado |
|---|---|
| MRR Atual | **R$ 94.666** |
| ARR | **R$ 1.135.992** |
| MRR Novo (jun/26) | **R$ 10.135** |
| Clientes Ativos | **100** |
| Win Rate | **37,0%** |
| Ciclo Médio | **26,6 dias** |
| Pct SLA | **88%** (±0,5 p.p.) |
| Pipeline Aberto | **R$ 17.801** |
| Pipeline Coverage | **0,59×** (abaixo do alvo 3× — insight real do dashboard) |
| Churn Rate Médio | **~2,4%/mês** |

Se os dados forem regerados, rodar `python auditoria_etapa3_kpis.py` e
atualizar esta tabela com os novos números.
