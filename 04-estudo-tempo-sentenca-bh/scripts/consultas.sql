-- =====================================================================
-- Consultas prontas do banco jurimetria.duckdb (estudo: varas cíveis de BH)
-- Rodar este arquivo inteiro:   py consultar.py consultas.sql
-- Rodar uma consulta avulsa:    py consultar.py "SELECT vara, count(*) FROM vw_tempo_sentenca GROUP BY vara"
-- No Python: import duckdb; con = duckdb.connect("dados/estudo_bh/jurimetria.duckdb", read_only=True)
-- Estas consultas descrevem; inferência (intervalos, Kaplan-Meier, Cox) fica no analisar_bh.py.
-- =====================================================================

-- 0. Catálogo (metadados): quais tabelas e views existem e quais colunas têm
SELECT table_name, table_type FROM information_schema.tables ORDER BY table_type, table_name;
-- DESCRIBE processos;

-- 1. Conferência da carga: linhas por arquivo mensal
SELECT arquivo, linhas FROM coletas ORDER BY arquivo;

-- 2. Universo do estudo por ano de ajuizamento (abertos = ainda sem sentença: são censurados, não somem)
SELECT ano, count(*) AS processos, sum(evento) AS com_sentenca, count(*) - sum(evento) AS abertos
FROM vw_tempo_sentenca GROUP BY ano ORDER BY ano;

-- 3. Processos e sentenças por vara (o n de cada vara decide se ela entra em ranking: n >= 30)
SELECT vara, count(*) AS n, sum(evento) AS com_sentenca,
       round(100.0 * sum(evento) / count(*), 1) AS pct_com_sentenca,
       median(dias) FILTER (WHERE evento = 1) AS mediana_dias_encerrados   -- descritivo: subestima o tempo
FROM vw_tempo_sentenca GROUP BY vara ORDER BY n DESC;

-- 4. Tipo da 1ª sentença: geral e % por vara (base do mapa de calor)
SELECT grupo_sentenca, count(*) AS n, round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS pct
FROM vw_tempo_sentenca WHERE evento = 1 GROUP BY grupo_sentenca ORDER BY n DESC;

SELECT vara, grupo_sentenca, count(*) AS n,
       round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY vara), 1) AS pct_na_linha
FROM vw_tempo_sentenca WHERE evento = 1 GROUP BY vara, grupo_sentenca ORDER BY vara, n DESC;

-- 5. Tempo do juiz (conclusão -> ato) por vara: n, mediana e 3º quartil
SELECT vara, count(*) AS atos, median(dias) AS mediana, quantile_cont(dias, 0.75) AS p75
FROM vw_tempo_juiz GROUP BY vara HAVING count(*) >= 30 ORDER BY mediana;

-- 6. Assuntos mais frequentes no estudo (JOIN entre processos, a tabela de ligação e o dicionário)
SELECT a.codigo, a.nome, count(*) AS processos
FROM vw_processos_estudo e
JOIN processo_assuntos pa ON pa.id_datajud = e.id_datajud
JOIN assuntos a ON a.codigo = pa.assunto_codigo
GROUP BY a.codigo, a.nome ORDER BY processos DESC LIMIT 20;

-- 7. Dicionário de movimentos: quais códigos contam como sentença (auditar sempre que a base crescer)
SELECT codigo, nome, grupo_sentenca, conclusao, ato_juiz,
       (SELECT count(*) FROM movimentos m WHERE m.codigo = t.codigo) AS ocorrencias
FROM tipos_movimento t WHERE grupo_sentenca IS NOT NULL OR conclusao ORDER BY ocorrencias DESC;

-- 8. Linha do tempo de um processo (troque o número)
SELECT m.data_hora, t.nome, t.grupo_sentenca
FROM movimentos m JOIN tipos_movimento t ON t.codigo = m.codigo
JOIN processos p ON p.id_datajud = m.id_datajud
WHERE p.numero_cnj = '50025422520228130024' ORDER BY m.data_hora;

-- 9. Integridade: registros fora do estudo e por quê
SELECT p.grau, coalesce(o.vara_civel_comum, false) AS vara_civel_comum, count(*) AS registros
FROM processos p LEFT JOIN orgaos o ON o.codigo = p.orgao_codigo GROUP BY ALL ORDER BY registros DESC;

-- 10. Exportar a base do estudo para o Power BI ou o Excel
-- COPY (SELECT * FROM vw_tempo_sentenca) TO 'dados/estudo_bh/tempo_sentenca.csv' (HEADER);
