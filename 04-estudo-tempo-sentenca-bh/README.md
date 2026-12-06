# Tempo até a 1ª sentença nas varas cíveis de Belo Horizonte (TJMG, 2022 a 2026)

Estudo jurimétrico sobre **quanto tempo leva, nas varas cíveis de Belo Horizonte, do ajuizamento à primeira sentença** em ações sobre cláusulas abusivas e financiamento estudantil. São 6.182 processos de 1º grau ajuizados de janeiro de 2022 a outubro de 2026, coletados no DataJud e no Diário de Justiça Eletrônico Nacional (DJEN), ambos do CNJ, com 2.025 sentenças observadas.

📄 [Relatório completo (PDF, ABNT)](Relatorio_Jurimetrico_Varas_Civeis_BH.pdf)

## Resultado principal

| Indicador | Resultado |
|---|---|
| Mediana até a 1ª sentença, todos os processos (Kaplan-Meier) | **900 dias** (IC 95%: 859 a 957) |
| Procedimento comum, coortes maduras de 2022 e 2023 | cerca de **25 meses** (751 a 772 dias) |
| Com sentença em 12 / 24 / 36 meses | 22% / 43% / 56% |
| Varas que diferem da referência após correção de Holm | 4 mais rápidas, 5 mais lentas |
| Mediana por vara | de cerca de 6 meses (30ª) a mais de 4 anos (3ª) |
| Efeito das fases (modelo preditivo) | saneamento × 2,4; audiência de instrução × 1,9; suspensão ÷ 3 |
| Pedido acolhido no procedimento comum (sentenças de mérito) | 52,8% (IC 95%: 49,9% a 55,6%) |
| Êxito do autor (parcial = meia vitória) | 34,4% (IC 95%: 31,7% a 37,2%) |
| Tempo do juiz (conclusão até o ato) | mediana de 4 dias (16.781 intervalos) |

**Achado metodológico:** o assunto processual quase não registra o financiamento estudantil. 90% dos 122 processos do tema encontrados no DJEN não apareciam na coleta por assunto no DataJud. Estudos sobre temas específicos precisam combinar as duas fontes.

## Método

- **Coleta em duas fontes:** o DataJud descobre processos pelos filtros de assunto, classe, grau e órgão; o DJEN descobre pelos credores e termos no texto das intimações; depois cada fonte completa o que a outra não tem. Tudo vai para um banco DuckDB.
- **Análise de sobrevivência:** processos ainda sem sentença entram como censurados (Kaplan-Meier); diferenças entre varas pela regressão de Cox estratificada por classe, com correção de Holm.
- **Modelo preditivo:** Cox com covariáveis de fase que mudam no tempo (conciliação, saneamento, instrução, tutela, suspensão); divisão 75/25 com semente fixa; C-index de 0,63 a 0,66 e calibração por quartil.
- **Limpeza:** deduplicação pelo registro mais recente, exclusão de vara da Infância, sentença classificada pelo código da Tabela Processual Unificada.

## Estrutura

| Pasta ou arquivo | Conteúdo |
|---|---|
| `scripts/rodar_estudo.py` | Orquestra as etapas 1 a 5 (coleta DataJud, coleta DJEN, cruzamento, banco, análise) |
| `scripts/coletar_datajud.py`, `coletar_djen.py` | Coletores das duas fontes, com retomada e registro de log |
| `scripts/carregar_banco.py` | Monta o banco DuckDB, aplica o recorte e mascara pessoas físicas |
| `scripts/analisar_bh.py` | Integridade, univariada, bivariada, multivariada, Kaplan-Meier e Cox |
| `scripts/modelo_tempo.py`, `prever.py` | Modelo preditivo e previsão para um número de processo |
| `scripts/consultas.sql`, `consultar.py` | Consultas SQL comentadas sobre o banco |
| `scripts/estudos/*.json` | Configuração do recorte (o `MODELO.json` serve de base para novos temas) |
| `resultados/tabelas/` | Tabelas agregadas (por vara, por grupo, coeficientes, validação) |
| `resultados/figuras/` | Gráficos |

## Como reproduzir

```bash
pip install juscraper pandas requests duckdb lifelines statsmodels scipy seaborn matplotlib truststore
cd scripts
python rodar_estudo.py estudos/financiamento_estudantil_bh.json
```

A coleta usa as APIs públicas do CNJ e leva horas; os dados brutos e o banco não são publicados aqui.

## Dados e LGPD

Publicam-se apenas tabelas agregadas, sem textos de intimações, nomes de pessoas físicas ou listas de processos individuais. Os números descrevem o funcionamento das varas a partir de dados públicos: são associações estatísticas, não relações de causa, e não constituem juízo sobre nenhum processo, magistrado ou parte.

## Limitações

- Os movimentos do DataJud chegam com atraso; 2026 está parcial.
- As coortes de 2025 e 2026 ainda são jovens e a maioria dos processos está censurada.
- 17 de 40 variáveis do modelo de Cox violam a premissa de riscos proporcionais; os efeitos são médias no período.
- O tipo de sentença vem do código do movimento, sem leitura do texto.
