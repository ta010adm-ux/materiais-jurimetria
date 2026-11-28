**MATERIAL DE ESTUDO E CONSULTA**

Jurimetria e Análise de Dados no Direito

**MODELOS PREDITIVOS NA JURIMETRIA:**

aplicação em empresas, aprendizado estatístico, sobreajuste, métricas de
qualidade e interpretabilidade

*Material elaborado a partir da aula “Case 04: Modelos preditivos”, do
curso Introdução à Jurimetria (NDTJ/PUC-SP), ministrada por Julio
Trecenti*

Belo Horizonte

2026

> Versão para leitura no GitHub. O arquivo `.docx` nesta pasta tem a formatação ABNT completa.

# 1 INTRODUÇÃO


O presente material sistematiza, para fins de estudo e consulta, o
conteúdo da aula “Case 04: Modelos preditivos”, integrante do curso de
Introdução à Jurimetria do Núcleo de Direito, Tecnologia e Jurimetria da
Pontifícia Universidade Católica de São Paulo (NDTJ/PUC-SP), ministrada
por Julio Trecenti e disponibilizada publicamente sob licença MIT
(TRECENTI, 2021a).



A aula tem três objetivos de aprendizagem declarados: **contextualizar a
aplicação da jurimetria em empresas**, **conhecer como funcionam e para
que servem os modelos preditivos** e **conhecer o funcionamento geral de
dashboards** (painéis de visualização de dados). O fio condutor é um
caso real: a visualização e a modelagem de uma base de processos de
consumo movidos contra uma operadora de telefonia.



A exposição está organizada em três planos, que a própria aula distingue
visualmente: o plano do **caso concreto**, o plano da **pesquisa e da
ciência** e o plano da **estatística**. Este material preserva essa
organização: a seção 2 trata do mercado de jurimetria em empresas; a
seção 3 apresenta o caso; as seções 4 a 7 desenvolvem os fundamentos
estatísticos da modelagem preditiva; a seção 8 discute a
interpretabilidade dos modelos e seus reflexos jurídicos. Os trechos
identificados como “Nota complementar” trazem informações de contexto
que não constam da aula e foram acrescentados para facilitar o estudo.


# 2 A JURIMETRIA NO MERCADO: LAWTECHS E EMPRESAS

## 2.1 O mercado de lawtechs no Brasil


A aula parte do contexto de mercado. A Associação Brasileira de Lawtechs
e Legaltechs (AB2L), que mantém um radar das empresas de tecnologia
jurídica do país, surgiu em **2016**, e o Brasil apresenta **um dos
maiores mercados** desse segmento. A jurimetria aplicada insere-se nesse
ecossistema, ao lado de soluções de automação documental, gestão
processual e pesquisa jurídica.


## 2.2 O ciclo de maturidade de dados


Para situar o estágio em que as organizações se encontram no uso de
dados, a aula apresenta um **ciclo de maturidade de dados** composto por
quatro etapas que se sucedem: **Dados**, **Visualização**, **Modelagem**
e **Ação**, tendo ao centro a **Automação**. Uma organização começa por
reunir e organizar seus dados; em seguida, passa a visualizá-los;
depois, a construir modelos sobre eles; e, por fim, a agir com base
nesses modelos. A automação permeia todas as etapas, permitindo que o
ciclo se repita de forma contínua.


**Figura 1** – Ciclo de maturidade de dados

<img
src="img/media/ae148b42f01d5848e22941397a0ac10a9b81811c.png"
style="width:2.29167in;height:2.20833in" />

Fonte: Trecenti (2021a).

## 2.3 O cenário atual


Segundo a aula, o cenário atual do mercado apresenta três
características:


- 
  **Oportunidade na extração de dados.** Em razão da dificuldade de
  acesso aos dados judiciais (tema estudado no material sobre o
  DataJud), ainda existe espaço para empresas especializadas em extrair
  dados.

  
- 
  **Predomínio da visualização.** A maior parte das aplicações
  existentes está relacionada à **visualização de dados**, com
  aplicações apenas pontuais de **modelagem**.

  
- 
  **Decisão baseada em dados ainda incipiente.** A tomada de decisão
  orientada por dados ainda é pouco desenvolvida no mercado, mesmo que
  as empresas não o admitam explicitamente. A aula ilustra o ponto, em
  tom bem-humorado, com a expressão *fake it until you make it* (“finja
  até conseguir”).

  
## 2.4 Jurimetria em empresas: invertendo a imagem do setor jurídico


A aula apresenta um diagrama que sintetiza o papel da jurimetria nas
empresas. No fluxo tradicional, a **empresa** gera **litígios**, os
litígios geram **dados** e os dados alimentam a **provisão** contábil,
numa sequência linear e passiva. A jurimetria propõe inverter essa
lógica: a partir dos dados, produzem-se **diagnósticos**; os
diagnósticos orientam tanto a provisão quanto a formulação de
**estratégias**; e as estratégias retroagem sobre a própria empresa e
sobre os litígios, reduzindo-os ou mudando a forma de conduzi-los.



Em outras palavras, o setor jurídico deixa de ser apenas um centro de
custo que registra perdas e passa a ser uma área que **produz informação
para a tomada de decisão** da empresa.


**Figura 2** – Jurimetria em empresas

<img
src="img/media/d198496f362685fbb156c147fc1a3b75b798e2b6.png"
style="width:5.41667in;height:3.30208in" />

Fonte: Trecenti (2021a).

# 3 O CASO: PROCESSOS DE CONSUMO CONTRA UMA OPERADORA DE TELEFONIA

## 3.1 Delimitação do caso


O caso estudado tem por **objetivo** a visualização e a modelagem de
dados a partir de uma lista de processos enviada pela operadora de
telefonia Vivo. A pesquisa foi delimitada por três recortes:


**Quadro 1** – Recortes do caso

| **Recorte** | **Delimitação**                                                                                                     |
|-------------|---------------------------------------------------------------------------------------------------------------------|
| Temporal    | Processos distribuídos entre 2009 e 2019                                                                            |
| Regional    | Seis comarcas: Fernandópolis, Jales, Palmeira D’Oeste, Presidente Prudente, Santa Fé do Sul e São José do Rio Preto |
| Escopo      | Processos de Direito do Consumidor com a Vivo no polo passivo                                                       |

Fonte: elaborado a partir de Trecenti (2021a).


Note-se que os recortes seguem exatamente a metodologia estudada no
material sobre o DataJud: definido o problema, delimita-se o escopo da
pesquisa no tempo, no espaço e na matéria, para então identificar a
população de processos a analisar.


## 3.2 O ciclo da ciência de dados


O trabalho seguiu o **ciclo da ciência de dados**, que organiza as
etapas de qualquer projeto de análise:


1)  
    **Importar:** trazer os dados de suas fontes para o ambiente de
    análise.

    
2)  
    **Arrumar:** armazenar os dados de forma consistente, em estrutura
    padronizada.

    
3)  
    **Transformar:** criar novas variáveis e agregações a partir dos
    dados arrumados.

    
4)  
    **Visualizar:** produzir gráficos e tabelas. A visualização
    **surpreende, mas não é escalável**, porque depende de um ser humano
    olhando cada gráfico.

    
5)  
    **Modelar:** ajustar modelos estatísticos. A modelagem **é
    escalável, mas não surpreende**, porque só responde às perguntas
    para as quais foi construída.

    
6)  
    **Comunicar** e **automatizar:** os dois destinos finais do ciclo:
    comunicar os resultados a quem decide e automatizar o processo para
    que se repita.

    

As etapas de transformar, visualizar e modelar formam um **ciclo
interno**, percorrido várias vezes: uma visualização sugere uma nova
variável, que melhora o modelo, que por sua vez sugere uma nova
visualização.


**Figura 3** – Ciclo da ciência de dados

<img
src="img/media/e201dd9e29bfbf068cf08ac132b69af3bb6658b2.png"
style="width:4.375in;height:2.85417in" />

Fonte: Trecenti (2021a), com base no material da Curso-R.

## 3.3 O dashboard


O produto entregue no caso foi um **dashboard**, isto é, um painel
interativo que reúne, numa única tela, os indicadores e gráficos
relevantes sobre a carteira de processos, permitindo filtrar e explorar
os dados sem conhecimento de programação. O dashboard materializa a
etapa de **comunicar** do ciclo da ciência de dados.


<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Nota complementar: o dashboard no dia a dia
jurídico</strong></p>
<p>Para um departamento jurídico, um dashboard típico mostra, entre
outros indicadores: volume de processos ativos e novos por período,
distribuição por comarca e vara, assuntos mais frequentes, taxa de
êxito, tempo médio de tramitação, valor provisionado e valor
efetivamente pago. São os mesmos tipos de painel usados em marketing
digital para acompanhar campanhas, aplicados à carteira de
processos.</p></td>
</tr>
</tbody>
</table>

# 4 MODELAGEM PREDITIVA: CONCEITOS FUNDAMENTAIS

## 4.1 Definição


A **modelagem preditiva** é a área da estatística destinada à construção
de **modelos estatísticos** capazes de fornecer boas predições para
determinado fenômeno. A aula indica como melhor introdução ao tema o
livro *An Introduction to Statistical Learning* (ISLR), disponível
gratuitamente em statlearning.com (JAMES et al., 2021).



Uma observação terminológica importante: **machine learning**
(aprendizado de máquina) e **statistical learning** (aprendizado
estatístico) são **sinônimos**. A diferença de nomenclatura reflete
apenas a origem das comunidades (computação e estatística), não uma
diferença de conteúdo.


## 4.2 Programação tradicional versus aprendizado estatístico


A aula contrapõe dois paradigmas:


- 
  **Programação tradicional:** o programador escreve as **regras**; o
  computador recebe os **dados de entrada** (*inputs*) e, aplicando as
  regras, produz as **respostas** (*outputs*).

  
- 
  **Aprendizado estatístico:** o computador recebe os **dados de
  entrada** e as **respostas** já conhecidas e, por meio de **métodos
  estatísticos**, descobre as **regras** que ligam uns aos outros.

  

Aplicado ao Direito: na programação tradicional, alguém teria de
escrever manualmente as regras do tipo “se o assunto for X e a comarca
for Y, o resultado será Z”. No aprendizado estatístico, fornecem-se
milhares de processos já julgados, com suas características e
resultados, e o método estatístico descobre sozinho quais
características estão associadas a quais resultados.


**Figura 4** – O paradigma do aprendizado estatístico

<img
src="img/media/75a1cc6a01c0f09bddd5be2db0ec428274c43502.png"
style="width:2.70833in;height:2.07292in" />

Fonte: Trecenti (2021a).

## 4.3 Redes neurais e inteligência artificial


As **redes neurais** e o chamado \***deep learning** *(aprendizado
profundo) são uma área do aprendizado de máquina, isto é, do aprendizado
estatístico. Quanto à inteligência artificial, a aula resume com uma
formulação precisa: a inteligência artificial* está\* machine learning
nos dias de hoje. Ou seja, a inteligência artificial é um campo mais
amplo, mas sua vertente mais importante na atualidade é o aprendizado de
máquina.


## 4.4 A formulação matemática


A aula apresenta uma única fórmula, que resume todo o problema da
predição. Temos **entradas** (*inputs*) e **saídas** (*outputs*) e
queremos prever uma saída que ainda não existe a partir de uma entrada
que já temos em mãos. Por exemplo, queremos prever o **resultado de um
processo** (saída) com base nas suas **características** (entrada).



Convencionalmente, as entradas são representadas pela variável **X** e
as saídas pela variável **Y**. O objetivo é construir uma função *g*
que, a partir de um X, forneça um valor de Y:


*Y = g(X)*


No caso de processos judiciais, X pode reunir variáveis como juiz, foro,
tipo de petição, valor da causa, tempo de vara, ano, assunto e
existência de contestação; Y pode ser o resultado (procedência ou
improcedência), o valor da condenação ou o tempo até o encerramento.


# 5 SOBREAJUSTE E ERRO DE GENERALIZAÇÃO

## 5.1 O problema do sobreajuste


Uma tentação na construção de modelos é aplicar um **modelo extremamente
complexo**, que se ajusta perfeitamente aos dados observados, como se
cada caso fosse um caso. Esse modelo parece excelente quando avaliado
sobre os próprios dados que lhe deram origem.



O problema aparece quando o modelo é aplicado **no mundo real**, a casos
novos: os modelos mais complicados não funcionam. Esse fenômeno chama-se
**sobreajuste** (*overfitting*). O modelo memorizou as particularidades
da amostra, em vez de aprender o padrão geral.


## 5.2 Erro de generalização


Um modelo de aprendizado estatístico precisa funcionar bem para bases
que **não observamos**. A medida de quão bem ele faz isso chama-se
**erro de generalização**. O objetivo da modelagem preditiva é
**minimizar o erro de generalização**, e não o erro sobre os dados já
conhecidos.


## 5.3 Sinal e ruído


No fundo, é preciso escolher um modelo **suficientemente complexo para
captar o sinal** (a tendência real do fenômeno estudado), **sem se
tornar suscetível ao ruído** (os erros aleatórios). Um modelo simples
demais não capta o sinal; um modelo complexo demais confunde ruído com
sinal.


<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Nota complementar: sobreajuste no Direito</strong></p>
<p>Imagine um modelo que “aprende” que todos os processos distribuídos
numa certa terça-feira foram julgados procedentes. Isso pode ser verdade
na amostra por mera coincidência, mas não diz nada sobre processos
futuros. Um modelo sobreajustado incorpora esse tipo de coincidência
como se fosse regra. O mesmo vale para a análise de jurisprudência feita
“a olho”: poucas decisões favoráveis numa câmara não provam, por si só,
uma tendência.</p></td>
</tr>
</tbody>
</table>

## 5.4 Treino, teste e validação cruzada


Para lidar com o sobreajuste, adota-se o seguinte procedimento:


1)  
    **Separação da base.** A base de dados é dividida em duas partes:
    uma base de **treino** e uma base de **teste**.

    
2)  
    **Ajuste no treino.** O modelo é ajustado exclusivamente na base de
    treino.

    
3)  
    **Avaliação no teste.** A qualidade do modelo é medida na base de
    teste, que o modelo nunca viu. Dessa forma, não há como ser enganado
    pelo sobreajuste.

    
4)  
    **Validação cruzada.** Dentro da base de treino, aplica-se a
    **validação cruzada**: testam-se vários modelos candidatos
    escondendo, a cada rodada, uma parte da base de treino e verificando
    o desempenho de cada candidato sobre a parte escondida. Os melhores
    candidatos seguem para a avaliação final.

    
# 6 MÉTRICAS DE QUALIDADE DE UM MODELO

## 6.1 O melhor modelo nem sempre é o que mais acerta


A aula enfatiza que **nem sempre o melhor modelo é aquele que acerta
mais**. A métrica adequada depende de dois fatores: do **problema
estatístico** (se é de regressão, quando se prevê um número, ou de
classificação, quando se prevê uma categoria) e, sobretudo, do
**problema de negócio**.


## 6.2 Acertos, falsos positivos e falsos negativos


Num problema de classificação com duas categorias (por exemplo, “o
processo será procedente” ou “não será”), cada previsão do modelo cai
numa de quatro situações:


**Quadro 2** – Matriz de confusão aplicada a processos

|                            | **Resultado real: procedente**                              | **Resultado real: improcedente**                            |
|----------------------------|-------------------------------------------------------------|-------------------------------------------------------------|
| Modelo previu procedente   | Verdadeiro positivo (acerto)                                | Falso positivo: o modelo previu perda, mas a empresa ganhou |
| Modelo previu improcedente | Falso negativo: o modelo previu ganho, mas a empresa perdeu | Verdadeiro negativo (acerto)                                |

Fonte: elaborado a partir de Trecenti (2021a).


A partir dessa matriz definem-se as principais métricas:


- 
  **Acurácia:** proporção de acertos sobre o total de previsões.

  
- 
  **Precisão:** entre os casos que o modelo previu como positivos, a
  proporção que realmente era positiva.

  
- 
  **Sensibilidade** (*recall*): entre os casos realmente positivos, a
  proporção que o modelo conseguiu identificar.

  
- 
  **Área abaixo da curva ROC (AUC):** mede a capacidade do modelo de
  separar as duas classes, considerando todos os pontos de corte
  possíveis. Vai de 0,5 (equivalente a sorteio) a 1 (separação
  perfeita).

  
<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Nota complementar: por que o negócio define a
métrica</strong></p>
<p>Para uma empresa que usa o modelo para provisionar, um falso negativo
(prever ganho num caso que será perdido) significa provisão insuficiente
e surpresa no balanço; um falso positivo (prever perda num caso que será
ganho) significa provisão excessiva e capital parado. Se a prioridade
for nunca ser surpreendido, valoriza-se a sensibilidade; se a prioridade
for não imobilizar recursos, valoriza-se a precisão. Por isso a mesma
acurácia pode ser boa para um uso e ruim para outro.</p></td>
</tr>
</tbody>
</table>

## 6.3 Os resultados do caso


O dashboard do caso apresentava as seguintes métricas para o modelo de
previsão de resultado dos processos:


**Quadro 3** – Métricas do modelo do caso

| **Métrica**                | **Valor** |
|----------------------------|-----------|
| Acurácia                   | 88%       |
| Precisão                   | 89%       |
| Sensibilidade              | 94%       |
| Área abaixo da curva (AUC) | 93%       |

Fonte: Trecenti (2021a).


A aula provoca a reflexão: **uma acurácia de 88% é boa?** A resposta
depende da comparação com uma referência. Se, por exemplo, 85% dos
processos da carteira já fossem procedentes, um “modelo” que sempre
previsse procedência acertaria 85% das vezes sem nenhuma inteligência, e
os 88% representariam um ganho modesto. Por isso a acurácia deve ser
lida em conjunto com as demais métricas e com a distribuição real dos
resultados.


## 6.4 Importância das variáveis


O mesmo painel mostrava o **índice de importância** de cada variável
para a previsão, isto é, o quanto cada característica do processo
contribui para o desempenho do modelo. A ordem de importância observada
foi: **juiz**, **foro**, **petição**, **valor**, **tempo de vara**,
**ano**, **assunto** e **contestação**.


**Figura 5** – Painel de diagnóstico do modelo: métricas e importância
das variáveis

<img
src="img/media/3f85767fd3c1091a2cae697d7def4032492c2424.png"
style="width:6.25in;height:2.38542in" />

Fonte: Trecenti (2021a).


O dado merece destaque do ponto de vista jurídico: a variável **mais
importante para prever o resultado foi o juiz**, seguida do foro. Isso
confirma empiricamente uma das premissas da jurimetria estudadas no
material sobre o DataJud: diante das lacunas deixadas pelo ordenamento,
**juízes diferentes decidem de forma diferente casos semelhantes**, e
essa variabilidade é mensurável.


# 7 APRENDIZADO ESTATÍSTICO INTERPRETÁVEL

## 7.1 O dilema entre complexidade e interpretação


Conforme se obtêm mais dados, torna-se possível ajustar modelos cada vez
mais complexos. O preço é que **modelos mais complexos são mais difíceis
de interpretar**: não há apenas um X explicando o Y, e as funções *g*
podem ser muito difíceis de ler por seres humanos.


## 7.2 O fundamento jurídico: o art. 20 da LGPD


A interpretabilidade não é apenas uma preocupação técnica; tem
fundamento legal. A aula cita o art. 20, § 1º, da Lei Geral de Proteção
de Dados Pessoais (Lei n. 13.709/2018), que trata das decisões tomadas
unicamente com base em tratamento automatizado:



§ 1º O controlador deverá fornecer, sempre que solicitadas, informações
claras e adequadas a respeito dos critérios e dos procedimentos
utilizados para a decisão automatizada, observados os segredos comercial
e industrial (BRASIL, 2018).



Assim, quem utiliza modelos para tomar decisões automatizadas que afetam
pessoas precisa ser capaz de **explicar os critérios** desses modelos, o
que exige técnicas de interpretabilidade.


## 7.3 Machine learning interpretável e justiça algorítmica


A **interpretação de modelos** é uma das áreas de pesquisa que mais
crescem na atualidade. O problema da \***fairness** *(justiça ou
equidade algorítmica), isto é, o risco de que um modelo reproduza ou
amplifique discriminações presentes nos dados, é igualmente relevante e
também é tratado no âmbito da interpretabilidade. A aula recomenda como
referência o livro* Interpretable Machine Learning\*, de Christoph
Molnar, disponível gratuitamente na internet (MOLNAR, 2022).


# 8 SÍNTESE


A aula pode ser sintetizada em três proposições:


1)  
    **Aprendizado de máquina é o mesmo que aprendizado estatístico**, e
    a inteligência artificial é uma área do conhecimento cuja vertente
    mais importante, atualmente, é o aprendizado de máquina.

    
2)  
    **Modelos preditivos buscam minimizar o erro de generalização.**
    Para isso, é necessário separar a base entre **treino** e **teste**.

    
3)  
    **Um modelo pode otimizar métricas diferentes**, e a escolha da
    métrica depende do problema de negócio.

    

No plano do caso, a aula demonstra que a jurimetria em empresas evolui
da simples visualização para a modelagem e, por fim, para a ação, e que
a identidade do julgador é, empiricamente, um dos fatores mais
relevantes para o resultado de um processo.


**REFERÊNCIAS**


BRASIL. **Lei n. 13.709, de 14 de agosto de 2018**. Lei Geral de
Proteção de Dados Pessoais (LGPD). Brasília, DF: Presidência da
República, 2018.



JAMES, Gareth; WITTEN, Daniela; HASTIE, Trevor; TIBSHIRANI, Robert. **An
introduction to statistical learning**: with applications in R. 2. ed.
New York: Springer, 2021. Disponível em: https://www.statlearning.com.
Acesso em: 28 nov. 2026.



MOLNAR, Christoph. **Interpretable machine learning**: a guide for
making black box models explainable. 2. ed. \[S. l.: s. n.\], 2022.
Disponível em: https://christophm.github.io/interpretable-ml-book/.
Acesso em: 28 nov. 2026.



TRECENTI, Julio. **Case 04**: modelos preditivos. São Paulo:
NDTJ/PUC-SP, 2021a. Slides do curso Introdução à Jurimetria. Disponível
em: https://github.com/ndtj/main-jurimetria. Acesso em: 28 nov. 2026.

