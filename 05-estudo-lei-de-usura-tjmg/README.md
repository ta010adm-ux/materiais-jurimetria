# Lei de Usura e financiamento estudantil no TJMG (acórdãos de 2021 a 2026)

Estudo jurimétrico sobre 95 acórdãos das Câmaras Cíveis do Tribunal de Justiça de Minas Gerais. A pergunta é: **com que frequência o TJMG limita os juros pela Lei de Usura (Decreto 22.626/1933) quando o credor não integra o Sistema Financeiro Nacional (SFN), e o que decide nas ações de revisão do financiamento estudantil privado?**

📄 [Relatório completo (PDF, ABNT)](Relatorio_Jurimetrico_Lei_de_Usura_TJMG.pdf)

## Resultado principal

| Grupo | n | Favorável | Parcial | Desfavorável | Acolhimento (IC 95%) | Êxito (IC 95%) |
|---|---|---|---|---|---|---|
| A – credor fora do SFN | 16 | 14 | 1 | 1 | 94% (72% a 99%) | 91% (68% a 98%) |
| B – financiamento estudantil | 24 | 9 | 2 | 13 | 46% (28% a 65%) | 42% (25% a 61%) |

Teste exato de Fisher (acolhimento A × B): **p = 0,002**.

- **Grupo A:** varejistas, construtoras, particulares e uma instituição de pagamento sem autorização do Banco Central tiveram os juros limitados a 1% ao mês (12% ao ano) em 7 câmaras, de 2021 a 2026.
- **Grupo B:** em nenhum dos 26 acórdãos a Lei de Usura foi aplicada. Pedidos de simples revisão da taxa ou da capitalização foram negados ou acolhidos só em parte. As vitórias vieram de defeitos concretos: cobrança não prevista, cobrança acima do contratado comprovada por perícia ou publicidade de "juros zero".
- **Grupo de controle (44 acórdãos contra bancos):** a limitação a 12% ao ano é afastada pela Súmula 596 do STF, e a revisão segue a taxa média de mercado. O fator decisivo é a **natureza do credor**.
- **Restituição em dobro:** ausente em 2021, predomina entre as restituições definidas a partir de 2025 (EAREsp 676.608/RS).

![Acolhimento por grupo](resultados/fig_grupos.png)

## Definições

- **Acolhimento:** (favoráveis + parciais) / acórdãos com resultado.
- **Êxito:** (favoráveis + metade das parciais) / acórdãos com resultado.
- **Intervalos:** 95%, método de Wilson (adequado a amostras pequenas).
- Grupos com menos de 30 acórdãos: percentuais acompanhados das contagens; sem ranking de câmaras ou relatores.

## Como reproduzir

```bash
pip install pandas scipy matplotlib
python scripts/analisar.py
```

| Arquivo | Conteúdo |
|---|---|
| `dados/acordaos_classificados.csv` | 95 acórdãos: número CNJ, câmara, relator, data, grupo, resultado, restituição, tipo de leitura, resumo da tese e link do inteiro teor |
| `scripts/analisar.py` | Taxas, intervalos, teste de Fisher, restituição por ano e figura |
| `resultados/` | Saídas do script |

## Limitações

- **Amostra, não universo:** a base veio de buscas por termos e seleção manual.
- **Leitura só da ementa:** 82 dos 95 acórdãos; só 13 pelo inteiro teor.
- **Um único classificador,** sem medida de concordância (kappa) nem amostra de teste às cegas.
- **Concentração:** 6 dos 16 acórdãos do grupo A vêm da mesma comarca e 5 envolvem o mesmo credor.
- **Variável ausente:** a base não registra se o credor estudantil é instituição autorizada pelo Banco Central.

## Aviso

Estatística descritiva de decisões públicas. Não constitui juízo sobre nenhum processo, magistrado ou parte, nem aconselhamento jurídico.
