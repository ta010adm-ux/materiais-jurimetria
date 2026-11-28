**MATERIAL DE ESTUDO E CONSULTA**

Jurimetria e Análise de Dados no Direito

**PROVISIONAMENTO E ESTRATÉGIA DE ACORDO:**

o CPC 25, o valor esperado e o uso da jurimetria na gestão de
contingências judiciais

*Material elaborado a partir da aula “Case 08: Provisionamento e
estratégia de acordo”, do curso Introdução à Jurimetria (NDTJ/PUC-SP),
ministrada por Julio Trecenti*

Belo Horizonte

2026

> Versão para leitura no GitHub. O arquivo `.docx` nesta pasta tem a formatação ABNT completa.

# 1 INTRODUÇÃO


O presente material sistematiza, para fins de estudo e consulta, o
conteúdo da aula “Case 08: Provisionamento e estratégia de acordo”,
integrante do curso de Introdução à Jurimetria do Núcleo de Direito,
Tecnologia e Jurimetria da Pontifícia Universidade Católica de São Paulo
(NDTJ/PUC-SP), ministrada por Julio Trecenti e disponibilizada
publicamente sob licença MIT (TRECENTI, 2021b).



A aula declara três objetivos de aprendizagem: **compreender o
funcionamento do provisionamento**, **compreender o conceito de
esperança matemática** (valor esperado) e **compreender a mecânica das
estratégias de acordo**. Trata-se de uma das aplicações mais diretas da
jurimetria no mundo empresarial, porque conecta a análise estatística
dos processos a decisões com impacto financeiro imediato: quanto
reservar no balanço para fazer frente aos processos e quais processos
vale a pena encerrar por acordo.



A exposição segue a ordem lógica da aula: a seção 2 apresenta o regime
contábil das provisões (CPC 25); a seção 3 trata da mensuração; a seção
4 desenvolve o conceito estatístico de valor esperado; a seção 5
apresenta o caso de provisionamento; e a seção 6 examina a estratégia de
acordo. Os trechos identificados como “Nota complementar” trazem
informações de contexto que não constam da aula e foram acrescentados
para facilitar o estudo.


# 2 O REGIME CONTÁBIL DAS PROVISÕES: O CPC 25

## 2.1 O pronunciamento técnico


O ponto de partida da aula é o **Pronunciamento Técnico CPC 25**, do
Comitê de Pronunciamentos Contábeis, que tem como objetivo definir
**critérios de reconhecimento** e **bases de mensuração** apropriados a
**provisões** e a **passivos e ativos contingentes**.


<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Nota complementar: alcance do CPC 25</strong></p>
<p>O CPC 25 corresponde, no Brasil, à norma internacional IAS 37 e foi
aprovado pela Comissão de Valores Mobiliários (Deliberação CVM n.
594/2009), sendo de observância obrigatória pelas companhias abertas e
adotado como referência pelas demais sociedades que seguem o padrão
contábil brasileiro. É por força dele que as empresas precisam estimar,
no balanço, quanto esperam desembolsar com os processos judiciais em que
figuram como rés.</p></td>
</tr>
</tbody>
</table>

## 2.2 Provisão


**Provisão** é um passivo de **prazo** ou de **valor incertos**, ou
seja, um passivo em relação ao qual há incerteza sobre o momento ou
sobre o montante do desembolso futuro necessário para liquidá-lo.



As provisões são reconhecidas como passivos porque são **obrigações
presentes** e porque é **provável** que haja uma **saída de recursos**
para liquidá-las.


## 2.3 Passivo contingente


Os **passivos contingentes**, por sua vez, **não são reconhecidos como
passivos**, porque são apenas **obrigações possíveis**: ainda há de ser
confirmado se a entidade tem ou não uma obrigação presente.



Contudo, a menos que seja **remota** a possibilidade de ocorrer qualquer
desembolso, a entidade deve **divulgar**, na data do balanço, uma breve
descrição da natureza do passivo contingente (normalmente em nota
explicativa).


## 2.4 O fluxo de decisão


O CPC 25 traz um fluxo de decisão que permite classificar cada situação.
A sequência de perguntas é a seguinte:


1)  
    **Existe obrigação presente como resultado de evento passado?** Se
    sim, segue-se para a pergunta sobre a saída de recursos. Se não,
    pergunta-se se existe ao menos uma **obrigação possível**; se nem
    isso existir, **não se faz nada**.

    
2)  
    **A saída de recursos é provável?** Se sim, segue-se para a pergunta
    sobre a estimativa. Se não, pergunta-se se ela é **remota**: se for
    remota, não se faz nada; se não for remota, **divulga-se o passivo
    contingente**.

    
3)  
    **É possível fazer uma estimativa confiável?** Se sim,
    **reconhece-se a provisão** no balanço. Se não, o que é raro,
    **divulga-se o passivo contingente**.

    
**Figura 1** – Fluxo de decisão para provisões e passivos contingentes

<img
src="img/media/a4af209c579b842e67db5e020bb85b47dfbad5fa.png"
style="width:4.16667in;height:3.78125in" />

Fonte: Trecenti (2021b), com base no CPC 25.

**Quadro 1** – Síntese do tratamento contábil

| **Probabilidade de desembolso**     | **Tratamento**                                     |
|-------------------------------------|----------------------------------------------------|
| Provável, com estimativa confiável  | Reconhecer a provisão no balanço                   |
| Possível (nem provável, nem remota) | Divulgar o passivo contingente em nota explicativa |
| Remota                              | Não fazer nada                                     |

Fonte: elaborado a partir de Trecenti (2021b) e do CPC 25.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Nota complementar: a linguagem dos departamentos
jurídicos</strong></p>
<p>Na prática, os departamentos jurídicos e os escritórios classificam
cada processo como de risco <strong>provável</strong>,
<strong>possível</strong> ou <strong>remoto</strong> de perda,
exatamente para alimentar esse fluxo. É uma classificação que costuma
ser feita caso a caso pelo advogado responsável, com base em sua
experiência. A jurimetria propõe que essa classificação seja apoiada em
dados: a taxa histórica de perda em casos semelhantes, na mesma vara,
com o mesmo tipo de pedido.</p></td>
</tr>
</tbody>
</table>

# 3 MENSURAÇÃO DA PROVISÃO

## 3.1 A melhor estimativa


O valor a ser reconhecido como provisão deve ser a **melhor estimativa**
do desembolso exigido para liquidar a obrigação presente na data do
balanço. A melhor estimativa é o **valor que a entidade racionalmente
pagaria** para liquidar a obrigação.



A estimativa do desfecho e de seu efeito financeiro é determinada pelo
**julgamento da administração** da entidade, complementado pela
experiência em **transações semelhantes**. É neste ponto que a
jurimetria se torna decisiva: a “experiência em transações semelhantes”
pode ser medida objetivamente a partir do histórico de processos.


## 3.2 Grande população de itens: o valor esperado


O CPC 25 distingue duas situações. Quando a provisão envolve uma
**grande população de itens** (como uma carteira com milhares de
processos trabalhistas ou de consumo), a obrigação deve ser estimada
**ponderando-se todos os possíveis desfechos pelas suas probabilidades
associadas**. Esse método estatístico chama-se **valor esperado**.


## 3.3 Obrigação única: o desfecho mais provável


Quando uma **única obrigação** está sendo mensurada, o **desfecho
individual mais provável** pode ser a melhor estimativa do passivo.


## 3.4 Um caso emblemático


A aula menciona, como caso emblemático, o provisionamento do Grupo Pão
de Açúcar (GPA) em 2016, apresentado em material complementar externo. O
exemplo ilustra a relevância que o tema adquire para empresas com
grandes carteiras de processos, nas quais a forma de provisionar afeta
diretamente o resultado divulgado ao mercado.


# 4 O VALOR ESPERADO (ESPERANÇA MATEMÁTICA)

## 4.1 Definição


O **valor esperado** é a **média de uma variável aleatória**. Essa média
é calculada **ponderando cada valor possível** da variável pela
**probabilidade** de esse valor ocorrer. Formalmente, para uma variável
que assume valores distintos e enumeráveis (variável discreta):


*E\[X\] = Σ x · P(X = x)*


E, para uma variável que assume valores num contínuo (variável
contínua), com função de densidade *f*:


*E\[X\] = ∫ x · f(x) dx*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Nota complementar: exemplo numérico aplicado a um
processo</strong></p>
<p>Suponha um processo em que, com base no histórico de casos
semelhantes, há 60% de chance de condenação. Quando há condenação nesse
tipo de caso, o valor médio pago é de R$ 50.000,00. Nos 40% restantes, o
desembolso é zero. O valor esperado do processo é: E = 0,60 × 50.000 +
0,40 × 0 = <strong>R$ 30.000,00</strong>.</p>
<p>Para um único processo, o desembolso real será R$ 0 ou cerca de R$
50.000, nunca R$ 30.000. Mas, numa carteira de 1.000 processos
semelhantes, o desembolso total tende a se aproximar de 1.000 × R$
30.000 = R$ 30 milhões. É por isso que o CPC 25 manda usar o valor
esperado para grandes populações e o desfecho mais provável para
obrigações únicas.</p></td>
</tr>
</tbody>
</table>

# 5 O CASO DE PROVISIONAMENTO

## 5.1 O problema


Uma grande empresa de logística enfrentava problemas em sua estratégia
de provisionamento e procurou a Terranova, consultoria de jurimetria,
para ajudá-la. O sintoma aparece no gráfico da relação entre o valor
**efetivamente realizado** (pago) e o valor **provisionado** ao longo
dos anos.


**Figura 2** – Relação entre valor realizado e valor provisionado, por
ano

<img
src="img/media/7373f756d259c0d971d1fced49b4c774f3f8ff0f.png"
style="width:5in;height:2.44792in" />

Fonte: Trecenti (2021b).


Pela leitura do gráfico, a relação entre o que foi pago e o que foi
provisionado oscilou, aproximadamente, entre **menos de 1% e cerca de
24%** ao longo do período de 2013 a 2021. Em outras palavras, a empresa
reservava no balanço um valor muitas vezes superior ao que efetivamente
desembolsava, o que indica uma regra de provisionamento descalibrada.


## 5.2 A solução


A solução proposta teve como objetivo criar **alternativas para a
estratégia de provisionamento** da empresa, de forma a **melhorar a
acurácia** na relação entre o que é previsto e o que é efetivamente
pago, além de **aumentar a transparência e a auditabilidade** da
metodologia utilizada.


## 5.3 Os resultados


O gráfico de resultados compara, ano a ano, o **saldo de contingências**
calculado pela regra antiga com o **desembolso previsto** pela nova
metodologia e o **desembolso realizado**.


**Figura 3** – Desembolso previsto, realizado e saldo de contingências
pela regra atual

<img
src="img/media/4db07d5d42f89fecd82828c24e203a4c16a8ef2e.png"
style="width:5in;height:2.58333in" />

Fonte: Trecenti (2021b).


Pela leitura do gráfico, o saldo de contingências pela regra antiga
chegou a algo próximo de **R\$ 55 milhões** (2017), enquanto os
desembolsos anuais efetivamente realizados ficaram, em todo o período,
**abaixo de cerca de R\$ 10 milhões**. As previsões da nova metodologia
para 2019 e 2020 ficaram muito mais próximas dos valores realizados, o
que demonstra o ganho de acurácia.


## 5.4 As entregas


O projeto resultou em três entregas:


1)  
    **Relatório técnico**, com análise do desempenho das provisões
    realizadas até então, estimativas do desembolso em processos
    trabalhistas ao longo do tempo e estimativas do potencial de redução
    na provisão, se houvesse.

    
2)  
    **Terravista**, ferramenta com os módulos **Panorama Geral**,
    **Inconsistências** e **Análise de Risco**.

    
3)  
    **Implementação** da nova estratégia de provisionamento, baseada na
    análise estatística de dados.

    
<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Nota complementar: por que provisionar demais também é um
problema</strong></p>
<p>Provisionar acima do necessário pode parecer prudente, mas tem
custos: reduz o lucro contábil divulgado, imobiliza recursos que
poderiam ser investidos e prejudica a credibilidade da metodologia
perante auditores e investidores. O ideal não é provisionar muito nem
pouco, mas provisionar com acurácia.</p></td>
</tr>
</tbody>
</table>

# 6 ESTRATÉGIA DE ACORDO

## 6.1 A lógica econômica do acordo


A segunda parte da aula trata da **estratégia de acordo**. A ideia
central decorre diretamente do valor esperado: se o valor esperado de um
processo é conhecido, é possível identificar os casos em que **oferecer
um acordo abaixo desse valor** reduz o custo total da empresa e, ao
mesmo tempo, libera a provisão correspondente.


## 6.2 O custo no tempo: antecipar para economizar


Uma política de acordos tem um perfil financeiro característico,
ilustrado pelos gráficos da aula. No início da implantação, a empresa
**gasta mais** do que gastaria sem a política, porque antecipa
pagamentos de processos que, de outro modo, só seriam pagos anos depois
(ou nunca). Com o tempo, à medida que a carteira diminui e os novos
casos são resolvidos mais cedo e mais barato, o gasto mensal **cai
abaixo** do cenário original.


**Figura 4** – Orçamento mensal: estratégia atual e estratégia proposta

<img
src="img/media/071b9fc1dcaa4138070e19ab04b0b79f1b3695f0.png"
style="width:3.95833in;height:2.96875in" />

Fonte: Trecenti (2021b).


No caso apresentado, o gasto mensal com a estratégia proposta superou o
da estratégia atual nos primeiros meses, com pico por volta do sexto
mês, e passou a ficar abaixo dela a partir de **10 a 11 meses**.


**Figura 5** – Diferença acumulada entre a estratégia proposta e a atual

<img
src="img/media/aaabfdb0969df1ea65b2bf1d6a75fcb7ed66056f.png"
style="width:3.95833in;height:2.96875in" />

Fonte: Trecenti (2021b).


O gráfico da diferença acumulada mostra a mesma história em termos de
saldo:


**Quadro 2** – Indicadores da estratégia de acordo do caso

| **Indicador**                                | **Valor aproximado**                           |
|----------------------------------------------|------------------------------------------------|
| Antecipação máxima para implantar a política | cerca de R\$ 26 milhões (por volta do 10º mês) |
| Ponto de equilíbrio (*break-even*)           | cerca de 21 meses                              |
| Economia acumulada ao fim de 30 meses        | cerca de R\$ 29 milhões                        |

Fonte: Trecenti (2021b).


A leitura é a de um investimento: a empresa aceita um desembolso
adicional no início, que se paga por volta do 21º mês e gera economia
líquida a partir daí. As faixas sombreadas nos gráficos representam a
**incerteza** das estimativas, já que se trata de projeções
estatísticas.


## 6.3 A ferramenta de simulação


A estratégia foi operacionalizada numa ferramenta interativa, que
permite ao gestor simular cenários. Seus elementos são:


- 
  **Situação:** valor da carteira de processos ativos até o fim do ano
  (no exemplo, R\$ 782.043.750,70) e de casos novos até o fim do ano
  (R\$ 490.289,91).

  
- 
  **Ações (parâmetros definidos pelo gestor):** valor disponível para
  acordos (no exemplo, R\$ 1.000.000,00); **alçada**, isto é, o
  percentual do valor provável que a empresa se dispõe a oferecer (no
  exemplo, 40%); faixa de valor pedido dos processos elegíveis (no
  exemplo, de R\$ 0 a R\$ 500.000); e processos a excluir.

  
- 
  **Resultados:** redução esperada na provisão (R\$ 488.568,76), gasto
  esperado com acordos (R\$ 195.427,50) e **alçada sugerida** pela
  ferramenta (56%).

  
- 
  **Processos sugeridos para acordo:** lista com número do processo,
  previsão de encerramento, valor pedido atualizado, valor provável,
  valor a oferecer e economia na provisão.

  
**Figura 6** – Ferramenta de simulação da estratégia de acordo

<img
src="img/media/fcd2c201490aea74aab2d4e32a4b0dcd43ba89b5.png"
style="width:6.25in;height:3.35417in" />

Fonte: Trecenti (2021b).

## 6.4 A mecânica do cálculo


A primeira linha da tabela de sugestões permite reconstruir a mecânica:


**Quadro 3** – Cálculo para um processo da lista de sugestões

| **Item**             | **Valor**      | **Cálculo**                          |
|----------------------|----------------|--------------------------------------|
| Valor provável       | R\$ 390.977,09 | Estimativa estatística do desembolso |
| Valor a oferecer     | R\$ 156.390,84 | 40% (alçada) × R\$ 390.977,09        |
| Economia na provisão | R\$ 234.586,25 | R\$ 390.977,09 − R\$ 156.390,84      |

Fonte: elaborado a partir de Trecenti (2021b).


O raciocínio é simples: se o processo tem valor provável de cerca de R\$
391 mil, oferecer cerca de R\$ 156 mil para encerrá-lo, caso aceito,
libera aproximadamente R\$ 235 mil de provisão. A ferramenta prioriza os
processos em que essa economia é maior, respeitando o orçamento
disponível e a alçada definida.


<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Nota complementar: o outro lado da mesa</strong></p>
<p>A mesma lógica serve a quem litiga contra grandes empresas. Se a
parte autora estima, com dados, o valor esperado do seu próprio processo
(a probabilidade de êxito naquela vara multiplicada pelo valor médio das
condenações em casos semelhantes), ela passa a ter um parâmetro objetivo
para avaliar propostas de acordo: uma proposta abaixo do valor esperado,
descontado o tempo de espera, tende a ser desvantajosa; uma proposta
acima dele tende a ser vantajosa.</p></td>
</tr>
</tbody>
</table>

# 7 SÍNTESE


A aula pode ser sintetizada em quatro proposições:


1)  
    O **CPC 25** classifica as obrigações em prováveis (reconhecidas
    como provisão), possíveis (divulgadas como passivo contingente) e
    remotas (sem registro).

    
2)  
    A provisão deve corresponder à **melhor estimativa** do desembolso;
    para grandes carteiras, essa estimativa é o **valor esperado**, que
    pondera cada desfecho pela sua probabilidade.

    
3)  
    A jurimetria permite **calibrar o provisionamento**, aproximando o
    valor provisionado do valor efetivamente pago e tornando a
    metodologia transparente e auditável.

    
4)  
    A **estratégia de acordo** baseada em dados exige um investimento
    inicial, mas pode gerar economia expressiva no médio prazo, com
    ponto de equilíbrio mensurável.

    
**REFERÊNCIAS**


COMITÊ DE PRONUNCIAMENTOS CONTÁBEIS. **Pronunciamento Técnico CPC 25**:
provisões, passivos contingentes e ativos contingentes. Brasília, DF:
CPC, 2009. Disponível em: http://www.cpc.org.br. Acesso em: 28 nov.
2026.



TRECENTI, Julio. **Case 08**: provisionamento e estratégia de acordo.
São Paulo: NDTJ/PUC-SP, 2021b. Slides do curso Introdução à Jurimetria.
Disponível em: https://github.com/ndtj/main-jurimetria. Acesso em: 28
nov. 2026.

