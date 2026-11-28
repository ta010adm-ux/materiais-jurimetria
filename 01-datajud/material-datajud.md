**MATERIAL DE ESTUDO E CONSULTA**

Jurimetria e Análise de Dados no Direito

**ANÁLISE DE DADOS DO DIREITO:**

jurimetria, acesso a dados judiciais e o uso da API pública da Base
Nacional de Dados do Poder Judiciário (DataJud)

*Material elaborado a partir da aula “Analisando dados do Direito”,
ministrada por Julio Trecenti (Curso-R)*

Belo Horizonte

2026

> Versão para leitura no GitHub. O arquivo `.docx` nesta pasta tem a formatação ABNT completa.

# 1 INTRODUÇÃO


O presente material sistematiza, em linguagem expositiva e com
finalidade de consulta, o conteúdo da aula “Analisando dados do
Direito”, conduzida por Julio Trecenti, estatístico integrante da
Curso-R e da Associação Brasileira de Jurimetria (ABJ). A exposição
percorre dois grandes eixos. O primeiro é conceitual: o que é a
jurimetria, qual é o seu objeto de estudo, para que ela serve e como se
estrutura uma pesquisa jurimétrica. O segundo é prático: como acessar,
por meio da linguagem de programação R, a Interface de Programação de
Aplicações (API) pública da Base Nacional de Dados do Poder Judiciário,
o DataJud, instituída pela Resolução n. 331/2020 do Conselho Nacional de
Justiça (CNJ).



A relevância do tema decorre de uma constatação central da aula: no
âmbito do Poder Judiciário, a publicidade dos processos não se
converteu, historicamente, em abertura dos dados. Por muito tempo, o
pesquisador que pretendesse estudar o comportamento dos tribunais
precisava recorrer a acessos individualizados, processo por processo, ou
a técnicas de raspagem de dados (*web scraping*), com elevado custo
técnico e operacional. O DataJud representa, na visão do expositor, uma
das mudanças mais importantes dos últimos anos no sistema de justiça,
por oferecer uma base centralizada, padronizada e consultável de forma
automatizada (TRECENTI, \[2024?\]).



A organização adotada segue a ordem lógica do conhecimento: parte-se do
conceito de jurimetria (seção 2), passa-se à metodologia da pesquisa
jurimétrica (seção 3), ao problema histórico do acesso aos dados
judiciais (seção 4), à caracterização do DataJud (seção 5) e, por fim,
ao roteiro prático de consulta à API em R (seção 6). As seções 7 e 8
registram, respectivamente, os comentários da aula sobre ferramentas
complementares de raspagem de páginas dinâmicas e sobre as iniciativas
da comunidade para facilitar o uso da API. Os trechos identificados como
“Nota complementar” trazem informações de contexto que não constam da
aula e foram acrescentados para facilitar o estudo.


# 2 JURIMETRIA: CONCEITO, OBJETO E FINALIDADES

## 2.1 Definição


A jurimetria é, por definição, **a estatística aplicada ao Direito**. A
expressão sintetiza uma mudança de perspectiva no estudo do fenômeno
jurídico: em vez de examinar o Direito exclusivamente como um conjunto
abstrato de normas, conceitos e teses, a jurimetria propõe estudá-lo
**situado no tempo e no espaço**, isto é, observando concretamente o que
acontece nas decisões judiciais e nos demais registros produzidos pela
aplicação do Direito.



Nesse sentido, a jurimetria não substitui a dogmática jurídica, mas a
complementa. A dogmática pergunta como o Direito deve ser interpretado;
a jurimetria pergunta como ele efetivamente vem sendo aplicado, com que
frequência, em que prazos, com que valores e com que grau de variação
entre os julgadores. A referência teórica central da área no Brasil é a
obra de Marcelo Guedes Nunes, para quem a jurimetria é a disciplina que
utiliza a metodologia estatística para investigar o funcionamento de uma
ordem jurídica (NUNES, 2016).


## 2.2 Objeto de estudo: as marcas que o Direito deixa na sociedade


O objeto da jurimetria são as **marcas que o Direito deixa na
sociedade**. Essas marcas materializam-se em documentos como decisões,
sentenças, acórdãos, petições, movimentações processuais e outros
registros. Ao serem coletados e sistematizados, esses documentos se
transformam em dados, que podem então ser analisados para sustentar
conclusões.



A passagem do documento ao dado é, portanto, a operação fundamental da
jurimetria. Uma sentença, isoladamente, é um texto que resolve um caso
concreto. Um conjunto de milhares de sentenças sobre o mesmo tema,
organizado em uma base com variáveis padronizadas (tribunal, vara, data,
resultado, valor), permite identificar padrões, tendências e variações
que nenhuma leitura individual revelaria.


## 2.3 Finalidades da análise jurimétrica


As conclusões extraídas da análise jurimétrica podem ser empregadas para
diversas finalidades. A aula destaca três delas:


1)  
    **Predição de resultados de processos.** Com base no histórico de
    decisões, é possível construir modelos estatísticos que estimam o
    resultado provável de um processo, o tempo esperado de tramitação ou
    o valor provável de uma condenação.

    
2)  
    **Avaliação de impacto regulatório.** A jurimetria permite verificar
    se uma mudança legislativa produziu os efeitos esperados na dimensão
    jurídica da sociedade. Exemplo: após a edição de uma nova lei, houve
    redução no número de ações? Alteração no perfil das decisões?
    Mudança nos prazos?

    
3)  
    **Descoberta das regras jurídicas efetivamente aplicadas.**
    Trata-se, segundo o expositor, de uma das aplicações mais
    interessantes, examinada a seguir.

    

Em razão dessa variedade de usos, praticamente todos os atores
relacionados ao Direito acabam utilizando a jurimetria: advocacia,
departamentos jurídicos, Poder Judiciário, formuladores de políticas
públicas e pesquisadores.


## 2.4 Lacunas normativas e o papel do julgador


As leis e normas, **por construção**, não contemplam todos os casos que
poderiam acontecer. Essa incompletude não é um defeito acidental: o
ordenamento deixa lacunas de propósito, para que o sistema não fique
engessado demais. Cabe ao órgão decisor (o juiz, o magistrado, o
tribunal) completar essas lacunas no momento da aplicação.



A jurimetria é um instrumento particularmente adequado para
**identificar essas lacunas e compreender como elas vêm sendo
preenchidas na prática**. O exemplo apresentado na aula é o da
indenização por dano moral decorrente de negativação indevida do nome do
consumidor em cadastros de proteção ao crédito, como o Serasa. A lei não
estabelece um valor numérico para essa indenização: o montante não está
descrito em nenhum dispositivo legal. Contudo, ao analisar os dados das
decisões, é possível descobrir qual é o padrão efetivamente adotado
pelos julgadores.


<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Nota complementar: fundamento normativo do
exemplo</strong></p>
<p>A reparação do dano moral tem fundamento no art. 5º, incisos V e X,
da Constituição Federal, nos arts. 186 e 927 do Código Civil e, nas
relações de consumo, no art. 6º, inciso VI, do Código de Defesa do
Consumidor (Lei n. 8.078/1990). Em nenhum desses dispositivos há fixação
de valor: a quantificação fica a critério do julgador, o que torna o
tema um exemplo clássico de lacuna preenchida pela jurisprudência e, por
isso, especialmente apto à análise jurimétrica.</p></td>
</tr>
</tbody>
</table>

## 2.5 Incerteza e variabilidade decisória


As afirmações jurimétricas carregam, necessariamente, um componente de
**incerteza**. Isso ocorre porque juízes diferentes tomam decisões
diferentes em casos similares. Não existe, portanto, “o” valor da
indenização por negativação indevida, mas uma distribuição de valores,
com um padrão central e uma dispersão em torno dele.



A estatística é justamente a ciência que permite compreender e
quantificar essa incerteza. Analisando os dados, é possível dizer não
apenas qual é o valor mais frequente, mas também qual é a faixa em que a
maior parte das condenações se concentra e quais fatores (tribunal,
câmara, tipo de réu, época) estão associados a variações.



Em síntese, a jurimetria serve para **descobrir as regras jurídicas
efetivamente aplicadas**, que podem fundamentar o ajuste de modelos
estatísticos para predição e também a reflexão e a formulação de
políticas públicas.


# 3 METODOLOGIA DA PESQUISA JURIMÉTRICA


Na prática, segundo a aula, a etapa mais complexa da jurimetria é a que
vai **do conceito ao dado**: partindo de um problema que se quer
resolver, é preciso transformá-lo em uma pesquisa executável. Essa
transformação percorre os passos descritos a seguir.


## 3.1 Definição do problema


Toda pesquisa parte de um problema concreto. Exemplos apresentados na
aula: qual é o tempo de duração de um processo relacionado à indenização
por dano moral? Qual é o valor da indenização fixada nesses casos?


## 3.2 Compreensão do ordenamento e da estrutura dos tribunais


Definido o problema, o pesquisador precisa dominar dois conhecimentos
prévios:


- 
  **O ordenamento jurídico sobre o tema**, isto é, como o Direito
  disciplina a matéria, quais são as normas aplicáveis e como elas se
  articulam.

  
- 
  **A estrutura dos tribunais**, ou seja, como o Poder Judiciário se
  organiza e, sobretudo, **como ele guarda as informações**: quais
  sistemas utiliza, como classifica os processos, que metadados registra
  e de que forma esses registros podem ser acessados.

  

Esse segundo ponto é frequentemente subestimado. A qualidade de uma
pesquisa jurimétrica depende diretamente da compreensão de como os dados
são produzidos na origem, porque é ali que surgem os vieses e os erros
de classificação.


## 3.3 Redução do problema a um escopo: suposições e hipóteses


O passo seguinte consiste em **reduzir o problema a um escopo**
delimitado, por meio de um conjunto de suposições e de hipóteses:


- 
  **Suposições** são as decisões metodológicas que delimitam o universo
  estudado. Exemplo da aula: considerar como casos de dano moral apenas
  aqueles em que exista, nos metadados do processo, a classificação
  (*tag*) correspondente ao assunto “dano moral”, desconsiderando os
  demais.

  
- 
  **Hipóteses** são as afirmações que se pretende verificar ou refutar
  na pesquisa.

  
## 3.4 População-alvo, coleta e amostragem


Com o escopo definido, identifica-se a **população-alvo**, isto é, o
conjunto de todos os processos que atendem aos critérios da pesquisa. A
partir dela, o pesquisador pode coletar a população inteira ou uma
**amostra** representativa, sobre a qual realizará as análises.


## 3.5 Coleta e arrumação dos dados como etapa crítica


A aula enfatiza que **a coleta e a arrumação dos dados costumam ser a
parte mais difícil** de toda a pesquisa jurimétrica. A dificuldade
decorre, em grande medida, da forma como o Poder Judiciário
disponibiliza suas informações, tema da seção seguinte.


**Quadro 1** – Etapas da pesquisa jurimétrica

| **Etapa**                   | **Conteúdo**                                    | **Exemplo**                                      |
|-----------------------------|-------------------------------------------------|--------------------------------------------------|
| 1\. Problema                | Pergunta concreta a ser respondida              | Qual o valor das indenizações por dano moral?    |
| 2\. Ordenamento             | Normas que regem o tema                         | CF, CC e CDC sobre dano moral                    |
| 3\. Estrutura dos tribunais | Como o Judiciário registra e guarda os dados    | Classes, assuntos e movimentos nos sistemas      |
| 4\. Escopo                  | Suposições e hipóteses que delimitam a pesquisa | Considerar só processos com assunto “dano moral” |
| 5\. População e amostra     | Conjunto de processos a analisar                | Todos os casos do TJSP em determinado período    |
| 6\. Coleta e arrumação      | Obtenção e organização dos dados                | Consulta à API, raspagem, limpeza                |
| 7\. Análise e conclusão     | Tratamento estatístico e interpretação          | Distribuição de valores, tempos, taxas           |

Fonte: elaborado a partir de Trecenti (\[2024?\]).

# 4 O PROBLEMA DO ACESSO AOS DADOS JUDICIAIS

## 4.1 Publicidade não se confunde com dados abertos


No Poder Judiciário, diferentemente do que ocorre no Poder Executivo,
**a política de dados abertos não é uma realidade consolidada**. Os
processos judiciais são, em regra, públicos, mas isso não significa que
sejam **abertos**. Ser público quer dizer que qualquer pessoa pode
consultar um processo determinado; ser aberto, no sentido técnico, quer
dizer que os dados seguem os preceitos de dados abertos, como a
possibilidade de acessar **bases completas**, contendo todos os
processos, em formato estruturado e legível por máquina.



Na prática, o acesso às informações judiciais sempre se deu por meio de
**consultas individualizadas**: pesquisa-se um processo, depois outro,
depois um terceiro. Para construir uma base de dados com milhares de
processos, esse modelo é inviável se feito manualmente.


## 4.2 A raspagem de dados e suas limitações


Diante desse cenário, os pesquisadores passaram a recorrer a
**ferramentas de raspagem de dados** (*web scraping*), que automatizam a
consulta aos portais dos tribunais e extraem as informações das páginas.
O próprio expositor relata ter se especializado nessa área de acesso
automatizado a informações justamente por essa necessidade.



A raspagem, contudo, **está longe de ser a forma ideal** de acessar os
dados, por duas razões principais:


- 
  consome muitos recursos dos próprios tribunais, uma vez que cada
  consulta automatizada representa uma requisição aos seus servidores;

  
- 
  exige a construção de ferramentas cada vez mais complexas, sujeitas a
  quebrar sempre que o tribunal altera a estrutura de seu portal.

  
## 4.3 Estudo de caso: o Observatório da Insolvência


Em resposta a uma pergunta do público, a aula relata a experiência de
construção do **Observatório da Insolvência**, projeto da ABJ sobre
recuperações judiciais e falências, realizado antes da existência do
DataJud. O relato ilustra concretamente as dificuldades da coleta de
dados judiciais.


### 4.3.1 Listagem de processos a partir dos diários de justiça


Sem uma base centralizada, a forma de identificar os processos de
interesse era **pesquisar nos diários de justiça** dos tribunais. Os
diários contêm toda a movimentação do Judiciário em cada dia, mas seu
volume é enorme: apenas um caderno judicial da capital, parte 1, de um
único dia exibido na aula, tinha **3.981 páginas**. Para cada dia, o
conjunto dos cadernos pode chegar a uma ou duas dezenas de milhares de
páginas.



O procedimento consistia em processar esse volume de páginas para
localizar todos os números de processo que apresentassem, em alguma
proximidade no texto, relação com insolvência: recuperação judicial,
falência e temas correlatos.


### 4.3.2 O problema dos erros de classificação


Superada a dificuldade de processar os diários, surgia um segundo
obstáculo: **a classificação dos processos é limitada e frequentemente
incorreta**. O exemplo dado é o das grandes recuperações judiciais, como
as da Americanas, da Oi e da Odebrecht. Nesses casos, existe um processo
acessório chamado **habilitação de crédito**, por meio do qual uma
pessoa pede para ingressar como credora no processo de recuperação.



Ocorre que, no momento da distribuição, muitas habilitações de crédito
são cadastradas com a classe “recuperação judicial”. O resultado é que
muitos processos classificados como recuperação judicial são, na
verdade, habilitações de crédito. Para o pesquisador, separar os casos
corretos torna-se **encontrar uma agulha no palheiro**; se isso não for
feito, a amostra fica **superdimensionada**, e as conclusões,
distorcidas.


### 4.3.3 Filtragem pelas movimentações


Essa segunda filtragem era feita pela análise das **movimentações
processuais** e de outras características do caso. No Tribunal de
Justiça de São Paulo (TJSP), há muito mais informação disponível do que
no DataJud. O problema, contudo, estava em obter a lista inicial de
processos a partir dos diários e, depois, filtrá-la.



O DataJud ajuda, ao menos, na **primeira etapa, a de listagem**: não é
mais necessário recorrer aos diários de justiça para listar os processos
que atendem a determinado critério. Ainda são necessárias soluções
complementares, mas a base resolve uma parte relevante do problema.


# 5 A BASE NACIONAL DE DADOS DO PODER JUDICIÁRIO (DATAJUD)

## 5.1 Fundamento normativo: Resolução CNJ n. 331/2020


Em 2020, o Conselho Nacional de Justiça editou a **Resolução n. 331**,
que instituiu a **Base Nacional de Dados do Poder Judiciário, o
DataJud**. Trata-se de uma base de dados centralizada pelo CNJ, que
reúne, em um formato único, informações de todos os tribunais do país.



O dispositivo mais relevante para a pesquisa é o **art. 11** da
Resolução, segundo o qual ato da Presidência do CNJ disporá sobre as
informações que serão disponibilizadas por meio de API pública para
consulta aos metadados do DataJud. Em outras palavras, a própria
resolução previu a criação de uma interface pública e automatizada de
acesso aos dados.


<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Nota de estudo: o que é uma API</strong></p>
<p>API (<em>Application Programming Interface</em>, ou Interface de
Programação de Aplicações) é um canal pelo qual um programa de
computador solicita dados a outro sistema e os recebe em formato
estruturado. Em vez de um ser humano abrir o portal do tribunal e
digitar o número do processo, um programa envia uma requisição
padronizada e recebe a resposta em um formato legível por máquina (no
caso do DataJud, JSON). É essa característica que torna possível a
coleta de milhares de processos de forma automatizada, sem raspagem de
páginas.</p></td>
</tr>
</tbody>
</table>

## 5.2 Abrangência


O DataJud contempla dados de **todos os tribunais**, com exceção do
Supremo Tribunal Federal (STF). A exclusão decorre de o CNJ não ter
controle sobre os dados do STF. Para fins de pesquisa, segundo o
expositor, esse é um detalhe de menor relevância, dada a amplitude da
cobertura restante.


## 5.3 A API pública: liberação e condições de uso


A API pública prevista na resolução foi **liberada para uso por volta de
2023**. À época da aula, ela se encontrava em **fase de testes**, com
termos de uso próprios. O acesso era feito, provisoriamente, de forma
bastante direta: mediante autenticação com uma **chave pública** (*API
key*) disponibilizada na própria página de documentação do DataJud.
Ainda não existia um mecanismo de cadastro para a obtenção de chaves
individuais.



O expositor qualifica a liberação da API como uma das coisas mais
importantes que surgiram no sistema judiciário nos últimos anos, uma
**revolução para a pesquisa no Direito**, e como o primeiro passo para a
existência de dados realmente abertos no Judiciário. Ressalta, também,
que a ferramenta certamente vai melhorar no futuro, sobretudo com a
participação social.


## 5.4 Arquitetura: Elasticsearch


A API do DataJud é baseada no **Elasticsearch**, um mecanismo de busca e
indexação de grandes volumes de documentos. Essa arquitetura explica a
estrutura das respostas da API, que trazem elementos próprios do
Elasticsearch, como o tempo de execução da busca, a indicação de
*timeout*, os *shards* (fragmentos em que o índice é dividido), a
quantidade de resultados e a pontuação de relevância (*max score*).



Explica também a forma das consultas: as buscas seguem a sintaxe de
consultas do Elasticsearch, em que se passam regras que podem exigir
correspondência **exata** ou **aproximada** entre o critério e os dados.



O expositor avalia que a interface é **complexa, mas poderosa**, e que
essa complexidade é adequada, porque a própria estrutura dos dados do
Direito é difícil. Adverte, ainda, que a documentação **não é trivial**.


## 5.5 Endpoints por tribunal


A API possui um **endpoint** (endereço de acesso) **para cada
tribunal**. Os endereços seguem um padrão aproximadamente uniforme, em
que muda apenas a sigla do tribunal, sempre em letras minúsculas. Essa
padronização permite parametrizar o tribunal e gerar automaticamente os
endereços de todos os tribunais de um segmento, como os 27 tribunais de
justiça estaduais.


## 5.6 Informações disponíveis


A consulta a um processo retorna um conjunto de informações que a aula
agrupa da seguinte forma:


- 
  **Informações de capa:** número do processo, classe processual
  (podendo haver mais de uma), sistema, formato, tribunal, grau (por
  exemplo, Juizado Especial Cível) e data do ajuizamento.

  
- 
  **Assuntos:** códigos dos assuntos do processo, segundo as Tabelas
  Processuais Unificadas do CNJ.

  
- 
  **Órgão julgador:** código do órgão, nome da vara e **código do
  município**. O código do município permite conectar os dados do
  DataJud a outras bases públicas, como as do Instituto Brasileiro de
  Geografia e Estatística (IBGE).

  
- 
  **Movimentações:** uma base com todas as movimentações do processo,
  cada uma com nome padronizado, data e descrição, esta última composta
  pelos **complementos tabelados** da movimentação.

  
## 5.7 Limitações da base


A aula aponta limitações relevantes, que o pesquisador deve conhecer
antes de planejar o estudo:


1)  
    **Ausência das partes.** O CNJ não disponibiliza publicamente a
    informação sobre as partes do processo. O motivo alegado é a Lei
    Geral de Proteção de Dados (LGPD, Lei n. 13.709/2018). O expositor
    registra que são retiradas inclusive as informações de empresas, o
    que considera discutível, e menciona a existência de debate a
    respeito.

    
2)  
    **Ausência do julgador.** A base informa o órgão julgador (a vara),
    mas não identifica **quem** decidiu.

    
3)  
    **Erros de classificação.** As movimentações permitem extrair
    algumas informações (por exemplo, se houve trânsito em julgado e se
    a sentença foi de procedência ou de improcedência), mas apresentam
    **muitos problemas de classificação e bastantes erros**.

    
4)  
    **Atualização periódica.** A base não é atualizada em tempo real:
    ela é renovada de tempos em tempos. Por isso, processos muito
    recentes podem ainda não constar dela.

    
5)  
    **Limite de resultados por consulta.** Cada consulta retorna no
    máximo **10.000 resultados**; volumes maiores exigem paginação (ver
    seção 6.6).

    
<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Exemplo da aula: validação de uma
classificação</strong></p>
<p>Na demonstração, foi consultado um processo de 2022 do TJSP, um caso
de Juizado Especial Cível relacionado ao jogo <em>League of
Legends</em>. As movimentações do DataJud indicavam trânsito em julgado
e improcedência. Ao conferir a sentença no portal do tribunal, constava
o dispositivo “Ante o exposto, julgo improcedente”, confirmando a
classificação. O exemplo mostra que é possível extrair informações das
movimentações, mas que, diante da frequência de erros, a conferência por
amostragem com os documentos originais é uma boa prática.</p></td>
</tr>
</tbody>
</table>

# 6 ACESSO PRÁTICO À API DO DATAJUD COM A LINGUAGEM R


Esta seção reconstrói o roteiro prático demonstrado na aula. Os blocos
de código foram organizados a partir do que foi executado e explicado
durante a exposição, com ajustes de forma para facilitar a leitura. Os
nomes de campos e de colunas podem variar conforme a versão da API e dos
pacotes; recomenda-se sempre conferir a documentação oficial.


## 6.1 Ferramentas utilizadas

- 
  **R:** linguagem de programação voltada à estatística e à análise de
  dados.

  
- 
  **tidyverse:** conjunto de pacotes para manipulação de dados,
  incluindo dplyr (filtros e transformações), stringr (texto), purrr
  (listas) e tibble (tabelas).

  
- 
  **httr:** pacote para realizar requisições HTTP, isto é, para
  conversar com a API.

  
- 
  **glue:** pacote para montar textos parametrizados, usado para gerar
  os endereços dos tribunais.

  
- 
  **forosCNJ:** pacote da ABJ, instalável pelo GitHub (abjur/forosCNJ),
  que contém bases auxiliares com informações dos tribunais, como
  código, descrição, sigla e o identificador do segmento de justiça.

  
``` r
# Instalação do pacote auxiliar da ABJ (uma única vez)
remotes::install_github("abjur/forosCNJ")
library(tidyverse)
library(httr)
```

## 6.2 Primeiro passo: chave de acesso e endpoint


Todo projeto de raspagem ou de acesso a APIs começa pela identificação
do **endpoint**. O primeiro passo é copiar a chave pública
disponibilizada na página do DataJud e guardá-la em uma variável. A aula
alerta para um detalhe: a chave deve ser copiada **por inteiro,
inclusive com os sinais de igual (=) no final**.


``` r
# Chave pública disponibilizada na documentação do DataJud
api_key <- "<COLE_AQUI_A_CHAVE_PÚBLICA_DO_DATAJUD>"
# Endpoint com o tribunal parametrizado
endpoint <- "https://api-publica.datajud.cnj.jus.br/api_publica_{tribunal}/_search"
```

## 6.3 Geração dos endpoints dos tribunais estaduais


Com o pacote forosCNJ, é possível obter a lista de tribunais e filtrar o
segmento desejado. Na base de justiças, o **identificador 8 corresponde
à Justiça Estadual**, o que retorna os 27 tribunais de justiça. As
siglas precisam ser convertidas para letras minúsculas antes de compor o
endereço.



A aula registra que, quando a base do pacote foi montada, o Tribunal
Regional Federal da 6ª Região (TRF6), criado recentemente, ainda não
existia, de modo que ele não consta da lista. Registra também que a
sigla do Tribunal de Justiça do Distrito Federal e dos Territórios
(TJDFT) às vezes varia e deve ser conferida.


``` r
# Siglas dos 27 tribunais de justiça estaduais (id_justica == 8)
tribunais_estaduais <- forosCNJ::da_tribunal |>
dplyr::filter(id_justica == 8) |>
dplyr::pull(sigla) |>
stringr::str_to_lower()
# Um endpoint para cada tribunal
endpoints <- glue::glue(endpoint, tribunal = tribunais_estaduais)
```

## 6.4 Consulta pelo número do processo


O uso básico da API é a **pesquisa pelo número do processo**. A
requisição é composta por dois elementos:


- 
  **Cabeçalhos** (*headers*): fazem a autenticação. Atenção a um detalhe
  destacado na aula: o valor do cabeçalho de autorização não é a chave
  pura, mas a expressão APIKey seguida da chave. Por isso se usa a
  função paste().

  
- 
  **Corpo** (*body* ou *payload*): contém a consulta propriamente dita.
  Em vez de escrever o JSON manualmente, como no exemplo da
  documentação, monta-se uma lista no R e pede-se que ela seja
  codificada em JSON no momento do envio (encode = "json"). Por isso não
  é necessário informar o tipo de conteúdo nos cabeçalhos.

  

A aula observa que o exemplo em R da documentação oficial é mais
complexo do que deveria, razão pela qual foi reescrito de forma mais
organizada. Recomenda-se também **usar sempre aspas duplas no R**.


``` r
# Cabeçalho de autenticação: "APIKey" + chave
cabecalhos <- httr::add_headers(
Authorization = paste("APIKey", api_key)
)
# Consulta: correspondência pelo número do processo
payload <- list(
query = list(
match = list(numeroProcesso = "<NÚMERO_DO_PROCESSO_SÓ_DÍGITOS>")
)
)
# Envio da requisição ao endpoint do TJSP
res <- httr::POST(
"https://api-publica.datajud.cnj.jus.br/api_publica_tjsp/_search",
body = payload,
encode = "json",
cabecalhos
)
httr::status_code(res) # 200 = requisição bem-sucedida
```


Para garantir que o processo esteja na base, a aula escolheu um processo
**relativamente antigo, de 2022**, localizado na consulta de julgados de
primeiro grau do portal do TJSP, já que a base não é atualizada em tempo
real. A resposta retornou o código **200**, que indica que a requisição
funcionou corretamente.


## 6.5 Leitura e organização da resposta


A resposta pode ser lida de três formas:


- 
  como **texto** (as = "text"), que devolve o JSON bruto;

  
- 
  como **objeto interpretado** (as = "parsed"), que converte o JSON em
  uma estrutura de listas do R;

  
- 
  como objeto interpretado com o parâmetro simplifyDataFrame = TRUE, que
  organiza as estruturas em tabelas (*data frames*) sempre que possível.

  

A estrutura retornada reflete a arquitetura do Elasticsearch: traz o
tempo de execução (took), a indicação de *timeout* (timed_out), os
*shards*, a quantidade de resultados e o *max score*. Os documentos
encontrados ficam no elemento hits, dentro do qual há outro elemento
hits. Dentro de cada resultado, os dados do processo estão no campo
\_source; os demais campos (como \_index) são de controle e importam
menos para a análise.


``` r
# Conversão da resposta em estrutura do R
conteudo <- httr::content(res, as = "parsed", simplifyDataFrame = TRUE)
# Os documentos ficam em hits$hits; os dados do processo, em _source
dados_resultantes <- conteudo |>
purrr::pluck("hits", "hits") |>
tibble::as_tibble()
processo <- dados_resultantes$`_source`
# Exemplos de campos disponíveis
processo$classe
processo$dataAjuizamento
processo$orgaoJulgador
processo$movimentos
```

**Quadro 2** – Informações retornadas pela API do DataJud

| **Grupo**      | **Conteúdo**                                                          | **Uso na pesquisa**                          |
|----------------|-----------------------------------------------------------------------|----------------------------------------------|
| Capa           | Número, classe, sistema, formato, tribunal, grau, data de ajuizamento | Identificação e filtragem dos casos          |
| Assuntos       | Códigos das Tabelas Processuais Unificadas                            | Seleção por tema                             |
| Órgão julgador | Código, nome da vara, código do município                             | Análise por vara e ligação com bases do IBGE |
| Movimentos     | Nome padronizado, data e complementos tabelados                       | Tempos, trânsito em julgado, resultado       |
| Não disponível | Partes e identificação do julgador                                    | Exige outras fontes                          |

Fonte: elaborado a partir de Trecenti (\[2024?\]).

## 6.6 Consulta por assunto: listagem de casos por critério


Pesquisar um processo específico apenas reproduz o que já se pode fazer
no portal do tribunal. O uso mais interessante da API, segundo a aula, é
**listar todos os casos que seguem determinada regra**, por exemplo,
todos os processos de um assunto em um tribunal. É isso que permite
construir bases para pesquisa jurimétrica.


### 6.6.1 A Tabela de Assuntos do CNJ


Para pesquisar por assunto, utiliza-se o **Sistema de Gestão de Tabelas
(SGT) do CNJ**, que contém as Tabelas Processuais Unificadas,
instituídas por resolução do CNJ. Essas tabelas trazem a categorização
de todos os assuntos possíveis, cada um com seu código.



O exemplo da aula partiu de uma pergunta do público sobre ações de
passageiros contra companhias aéreas. Ao pesquisar o termo “aéreo” no
SGT, aparecem diversos assuntos: acidente aéreo, aeronautas, adicional
de tarifa aeroportuária, espaço aéreo, transporte aéreo, aeroporto,
registro de aeronave. O assunto adequado é **Transporte Aéreo**,
inserido no ramo do Direito do Consumidor, que se desdobra em assuntos
específicos como **acidente aéreo, atraso de voo, cancelamento de voo,
extravio de bagagem e overbooking**.



Existe tanto o **assunto genérico** quanto os **assuntos específicos**,
e a orientação da aula é que, em geral, **a pesquisa seja feita pelos
dois**, já que um mesmo tipo de caso pode ter sido cadastrado em
qualquer um deles. Na demonstração, para simplificar, pesquisou-se
apenas o assunto específico **atraso de voo**.


<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Atenção aos códigos de assunto</strong></p>
<p>Na aula, os códigos foram lidos em tela durante a demonstração (4862
para o assunto genérico e 4829 para o específico, conforme a fala do
expositor). Antes de usar qualquer código em uma pesquisa real,
confira-o diretamente no SGT do CNJ, porque a leitura em tela pode ter
imprecisões e porque as tabelas são atualizadas periodicamente.</p></td>
</tr>
</tbody>
</table>

### 6.6.2 Estrutura da consulta booleana


A consulta é montada seguindo a estrutura de consultas do Elasticsearch,
adaptada do exemplo da documentação. Seus componentes são:


- 
  query: a consulta propriamente dita;

  
- 
  bool: indica que a consulta é composta por condições lógicas, que
  retornam verdadeiro ou falso;

  
- 
  must: exige que a condição seja obrigatoriamente atendida, de modo que
  só retornam os casos em que ela é com certeza verdadeira;

  
- 
  match: estabelece a correspondência entre o campo e o valor (no caso,
  assuntos.codigo igual ao código do assunto);

  
- 
  size: quantidade de resultados a retornar, sendo **10.000 o máximo
  permitido pela API**;

  
- 
  sort: ordenação dos resultados, aqui de forma **ascendente pela data
  de cadastramento na base**, o que é necessário para viabilizar a
  paginação.

  
``` r
# Todos os processos com o assunto "atraso de voo" no TJRJ
payload_assunto <- list(
size = 10000, # máximo da API
query = list(
bool = list(
must = list(
list(match = list("assuntos.codigo" = 4829)) # conferir no SGT
)
)
),
sort = list(list("@timestamp" = list(order = "asc")))
)
res_rj <- httr::POST(
"https://api-publica.datajud.cnj.jus.br/api_publica_tjrj/_search",
body = payload_assunto,
encode = "json",
cabecalhos
)
conteudo_rj <- httr::content(res_rj, as = "parsed", simplifyDataFrame = TRUE)
processos_rj <- conteudo_rj |>
purrr::pluck("hits", "hits") |>
purrr::pluck("_source") |>
tibble::as_tibble()
```

### 6.6.3 Resultado e paginação


Executada no Tribunal de Justiça do Rio de Janeiro (TJRJ), a consulta
retornou o limite de **10.000 casos**, e o total disponível era superior
a 10.000, como esperado para um tema tão frequente quanto atraso de voo.
Para coletar todos os casos, é preciso configurar a **paginação**, que a
aula informa não ser muito difícil, embora exija algum código adicional,
e que seria demonstrada em sessões futuras.


<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Nota complementar: como funciona a paginação</strong></p>
<p>Em consultas baseadas em Elasticsearch, a paginação costuma ser feita
com o parâmetro search_after: a partir do valor de ordenação (sort) do
último resultado de uma página, solicita-se a página seguinte, repetindo
o processo até que não haja mais resultados. É por isso que a consulta
precisa ser ordenada. Confira na documentação do DataJud a forma exata
recomendada.</p></td>
</tr>
</tbody>
</table>

## 6.7 Observações de desempenho


A demonstração revelou um ponto prático importante. A resposta com
10.000 processos tinha cerca de **55 megabytes**, e a conversão com
simplifyDataFrame = TRUE tornou o processamento **muito lento**. Ao
retirar esse parâmetro, a leitura ficou muito mais rápida, mas o
resultado permaneceu na forma de lista, exigindo organização posterior.
Outro cuidado é **evitar imprimir no console** objetos desse tamanho,
porque a impressão de uma lista enorme pode travar a sessão.



A lição metodológica é que, em consultas volumosas, convém separar as
etapas: primeiro, baixar e salvar as respostas; depois, transformá-las
em tabelas, de preferência selecionando apenas os campos necessários à
pesquisa.


# 7 FERRAMENTAS COMPLEMENTARES DE RASPAGEM: PÁGINAS DINÂMICAS


Em resposta a uma pergunta do público sobre a atualização do pacote
rvest, a aula examinou a função read_html_live(), então uma novidade da
versão de desenvolvimento do pacote. O tema é relevante para a
jurimetria porque, mesmo com o DataJud, parte das informações (como o
teor das decisões) ainda precisa ser obtida nos portais dos tribunais,
muitos dos quais têm conteúdo dinâmico.


## 7.1 O problema das páginas dinâmicas


Páginas dinâmicas são aquelas cujo conteúdo é carregado por programas
executados no navegador, e não entregue pronto pelo servidor. As
ferramentas tradicionais de raspagem leem apenas o código inicial da
página e, por isso, não conseguem capturar esse conteúdo. O expositor
usou como teste uma página de cotações (o índice Ibovespa nos resultados
do Google), que costuma servir para medir o nível de dinamismo que uma
ferramenta consegue capturar.


## 7.2 A função read_html_live()


Inicialmente, o expositor manifestou ceticismo, duvidando que a função
funcionasse para páginas com conteúdo dinâmico, como *dashboards*. No
primeiro teste, feito no VS Code, nada foi exibido, possivelmente por
questões de integração do editor. No segundo teste, feito no RStudio, a
função abriu uma janela de navegador separada e capturou corretamente o
conteúdo.



A explicação é que a função utiliza, por baixo, um **navegador real**
(Chrome, controlado por linha de comando). Por isso, tem interação
completa com a página e funcionaria, em princípio, até mesmo para
*dashboards*. A conclusão da aula é que a função pode **substituir o
Selenium** em muitos casos, ferramenta tradicionalmente usada para
automatizar navegadores, embora seja necessário estudar seus limites.



Entre os métodos disponíveis, foram identificados: rolagem da página
(*scroll*), clique (*click*) e seleção de elementos HTML (por seletores
como XPath ou CSS), o que permite simular a navegação de um usuário.


<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Nota prática</strong></p>
<p>A aula registra uma observação operacional: atualizar pacotes com
muitas dependências (como o stringi) pode demorar bastante,
especialmente em Linux, onde os pacotes costumam ser compilados na
instalação. Convém fazer atualizações fora de momentos críticos de
trabalho.</p></td>
</tr>
</tbody>
</table>

# 8 INICIATIVAS DA COMUNIDADE


A aula menciona que há esforços da comunidade para facilitar o uso da
API do DataJud, cuja interface é poderosa, mas pouco amigável. São
citados os trabalhos de **José de Jesus Filho** e de **Rodrigo
Dornelles**, este último responsável por um pacote em R, então em
construção, destinado a simplificar a interface de acesso à API
(disponível no GitHub sob o usuário *rfdornelles*). O expositor
recomenda que os interessados testem essas ferramentas.



Registra-se, ainda, que a própria ABJ e a Curso-R têm utilizado
intensamente o DataJud em suas pesquisas, e que o expositor parabeniza o
CNJ pela disponibilização da base.


# 9 CONSIDERAÇÕES FINAIS


A aula demonstra que a jurimetria, entendida como a estatística aplicada
ao Direito, permite estudar o fenômeno jurídico de forma concreta,
observando as marcas que o Direito deixa na sociedade por meio das
decisões e dos demais registros processuais. Suas aplicações vão da
predição de resultados à avaliação de impacto regulatório e à descoberta
das regras efetivamente aplicadas pelos julgadores no preenchimento das
lacunas deixadas pelo ordenamento.



Demonstra também que o maior obstáculo da pesquisa jurimétrica sempre
esteve na coleta e na arrumação dos dados, em razão de o Judiciário
tratar seus dados como públicos, mas não como abertos. A experiência do
Observatório da Insolvência ilustra esse obstáculo: milhares de páginas
de diários de justiça por dia e classificações processuais pouco
confiáveis.



Nesse contexto, o DataJud, instituído pela Resolução CNJ n. 331/2020 e
acessível por API pública desde aproximadamente 2023, representa uma
revolução para a pesquisa no Direito. Ele resolve, sobretudo, o problema
da listagem dos processos que atendem a determinados critérios, embora
tenha limitações relevantes: ausência das partes e do julgador, erros de
classificação, atualização periódica e limite de 10.000 resultados por
consulta. É, nas palavras do expositor, o primeiro passo para que
existam dados realmente abertos no Judiciário.



Para quem pretende atuar com jurimetria, o domínio dessa ferramenta,
aliado ao conhecimento do ordenamento e da estrutura dos tribunais,
torna possível realizar análises que antes eram extremamente complexas
no ramo do Direito.


**REFERÊNCIAS**


BRASIL. Conselho Nacional de Justiça. **Resolução n. 331, de 20 de
agosto de 2020**. Institui a Base Nacional de Dados do Poder Judiciário
– DataJud como fonte primária de dados do Sistema de Estatística do
Poder Judiciário – SIESPJ. Brasília, DF: CNJ, 2020.



BRASIL. **Lei n. 13.709, de 14 de agosto de 2018**. Lei Geral de
Proteção de Dados Pessoais (LGPD). Brasília, DF: Presidência da
República, 2018.



BRASIL. **Lei n. 8.078, de 11 de setembro de 1990**. Dispõe sobre a
proteção do consumidor e dá outras providências. Brasília, DF:
Presidência da República, 1990.



BRASIL. **Lei n. 10.406, de 10 de janeiro de 2002**. Institui o Código
Civil. Brasília, DF: Presidência da República, 2002.



NUNES, Marcelo Guedes. **Jurimetria**: como a estatística pode
reinventar o direito. São Paulo: Revista dos Tribunais, 2016.



TRECENTI, Julio. **Analisando dados do Direito**. \[S. l.\]: Curso-R,
\[2024?\]. 1 vídeo (ca. 64 min). Publicado pelo canal Curso-R no
YouTube. Disponível em: https://www.youtube.com/watch?v=ijI6sQKlxFA.
Acesso em: 28 nov. 2026.

