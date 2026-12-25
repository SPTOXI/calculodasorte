# Especificação de Cálculo — Mega-Sena 1.0

**Projeto:** Calculadora da Sorte  
**Repositório:** `SPTOXI/calculodasorte`  
**Modalidade:** Mega-Sena  
**Versão documental:** 1.0  
**Data:** 25/12/2026  
**Status:** especificação técnica para auditoria, implementação e validação

---

## 1. Objetivo

Definir uma especificação única, verificável e implementável para:

1. validar e manter o histórico oficial da Mega-Sena;
2. calcular probabilidades matemáticas, frequências e indicadores descritivos;
3. avaliar jogos e desdobramentos;
4. gerar combinações segundo critérios canônicos e experimentais claramente separados;
5. testar qualquer hipótese preditiva sem vazamento temporal;
6. comunicar resultados sem sugerir vantagem estatística não demonstrada.

A aplicação deve ser apresentada como ferramenta de **análise estatística e construção de combinações**, não como mecanismo capaz de prever sorteios aleatórios.

## 2. Regras matemáticas oficiais

A Mega-Sena utiliza um universo de 60 dezenas, numeradas de 01 a 60. Cada concurso extrai 6 dezenas distintas, sem reposição dentro do mesmo sorteio. A aposta permite selecionar de 6 a 20 dezenas.

Fontes oficiais:
- [CAIXA — Mega-Sena: regras, apostas, preços e probabilidades](https://loterias.caixa.gov.br/Paginas/mega-sena.aspx)
- [CAIXA — Regras dos sorteios](https://loterias.caixa.gov.br/Paginas/regras-sorteios.aspx)
- [CAIXA — Manual de Produtos, seção Mega-Sena](https://www.caixa.gov.br/Downloads/loterias-manual-de-produtos/MANUAL_DE_PRODUTOS_v19.pdf)

### 2.1 Espaço amostral

A ordem de extração não altera o resultado. O número de resultados possíveis é:

\[
\binom{60}{6}=\frac{60!}{6!\,54!}=50.063.860
\]

Cada combinação simples de 6 dezenas tem probabilidade:

\[
P(\text{Sena})=\frac{1}{50.063.860}
\]

Sob o modelo de sorteio justo, cada dezena individual tem probabilidade marginal:

\[
P(i\text{ ser sorteada})=\frac{6}{60}=0,10
\]

A probabilidade marginal é igual para todas as dezenas. Frequência passada, atraso, paridade, soma, posição ou setor não alteram essa probabilidade teórica.

### 2.2 Probabilidade de uma aposta com n dezenas

Uma aposta com n dezenas equivale a:

\[
Q(n)=\binom{n}{6}
\]

combinações simples distintas de seis dezenas.

A probabilidade de Sena é:

\[
P_6(n)=\frac{\binom{n}{6}}{\binom{60}{6}}
\]

Para calcular a probabilidade de acertar exatamente j das seis dezenas sorteadas:

\[
P(J=j\mid n)=
\frac{\binom{n}{j}\binom{60-n}{6-j}}{\binom{60}{6}},
\quad j\in\{0,1,2,3,4,5,6\}
\]

A probabilidade de Quadra ou melhor é a soma para j = 4, 5 e 6. A de Quina ou melhor é a soma para j = 5 e 6. Essas fórmulas descrevem o evento de premiação; a contabilização de múltiplos prêmios dentro de uma aposta múltipla deve seguir a tabela oficial da CAIXA.

### 2.3 Custo da aposta

O custo é o preço vigente da aposta simples multiplicado por Q(n):

\[
C(n)=C_6\times\binom{n}{6}
\]

O preço simples deve ser obtido de fonte oficial e mantido em configuração versionada, nunca espalhado em constantes pelo código. Na consulta da página oficial usada nesta especificação, a aposta simples estava indicada em R$ 6,00. O sistema deve atualizar o valor quando a CAIXA alterar a tabela.

| Dezenas marcadas | Combinações simples | Probabilidade da Sena (1 em) |
|---:|---:|---:|
| 6 | 1 | 50.063.860 |
| 7 | 7 | 7.151.980 |
| 8 | 28 | 1.787.995 |
| 9 | 84 | 595.998 |
| 10 | 210 | 238.399 |
| 11 | 462 | 108.363 |
| 12 | 924 | 54.182 |
| 13 | 1.716 | 29.175 |
| 14 | 3.003 | 16.671 |
| 15 | 5.005 | 10.003 |
| 16 | 8.008 | 6.252 |
| 17 | 12.376 | 4.045 |
| 18 | 18.564 | 2.697 |
| 19 | 27.132 | 1.845 |
| 20 | 38.760 | 1.292 |

**Regra de implementação:** a tabela de preço, probabilidades e quantidade de subcombinações premiadas deve ser conferida contra a CAIXA em rotina de atualização. A probabilidade não deve ser estimada por simulação quando existe fórmula combinatória exata.

## 3. Modelo de dados e integridade do histórico

### 3.1 Registro canônico

Cada concurso deve conter, no mínimo:

- número do concurso;
- data de apuração;
- seis dezenas sorteadas;
- fonte de origem;
- data/hora de coleta;
- identificador/hash do registro ou da versão do arquivo.

Formato lógico recomendado:

```json
{
  "concurso": 1,
  "data": "1996-03-11",
  "dezenas": [4, 5, 30, 33, 41, 52],
  "fonte": "CAIXA",
  "coletado_em": "2026-12-25T00:00:00Z"
}
```

O exemplo é ilustrativo; os dados reais devem ser obtidos e conferidos na fonte oficial.

### 3.2 Validações obrigatórias

Rejeitar ou colocar em quarentena qualquer registro que viole uma destas condições:

1. exatamente seis dezenas;
2. todos os valores inteiros, sem booleanos ou strings convertidas silenciosamente;
3. intervalo inclusivo de 1 a 60;
4. seis valores distintos;
5. número de concurso positivo e único;
6. data válida;
7. ordenação cronológica consistente com o número do concurso;
8. ausência de lacunas não justificadas;
9. correspondência entre o último concurso, a quantidade de registros e o metadado;
10. nenhuma alteração silenciosa de registros históricos já auditados.

A normalização para exibição deve formatar dezenas como `01` a `60`, mas armazenar números inteiros.

### 3.3 Estado observado no repositório

Na leitura do branch `main`, o arquivo `data/mega_sena_historico.json` contém 53 concursos. O arquivo `data/mega_sena_concursos.json` lista os concursos 3017 a 3069, e `data/mega_sena_meta.json` declara último concurso 3069 e total de 53 registros, com atualização em 14/10/2026.

O README e o framework de ML registram uma avaliação anterior com uma planilha de 3.088 concursos, mas também declaram que essa planilha não foi persistida no repositório. Portanto, **não se deve tratar o JSON versionado atual como histórico completo**. Antes de qualquer backtest de longo prazo, importar e auditar a base completa, atualizar metadados e registrar o hash do arquivo.

## 4. Indicadores estatísticos descritivos

Para cada dezena i, com T concursos válidos:

- contagem: (c_i), número de ocorrências da dezena;
- frequência empírica por concurso: (f_i=c_i/T);
- frequência teórica: (mu=6/60=0,10);
- fator de recorrência: (FR_i=f_i/\mu);
- desvio de harmonia: (H_i=|FR_i-1|);
- atraso: quantidade de concursos desde a última ocorrência, com definição explícita para dezenas nunca observadas.

As frequências em janelas móveis devem usar apenas concursos anteriores ao concurso-alvo:

[
f_i(W)=\frac{c_i(W)}{W}
]

Janelas previstas no modelo atual: 30, 60, 100 e 150 concursos, além da frequência acumulada. Se o histórico disponível for menor que uma janela, o sistema deve informar o tamanho efetivamente utilizado ou declarar a métrica indisponível; não deve preencher artificialmente a janela.

### 4.1 Interpretação

Esses indicadores descrevem o histórico. Em sorteios independentes e equiprováveis, uma dezena “atrasada” não fica matematicamente mais propensa a sair, e uma dezena “quente” não fica matematicamente favorecida no próximo concurso.

O sistema pode ordenar, comparar e visualizar indicadores, mas não deve rotular frequência ou atraso como probabilidade futura comprovada.

## 5. Modelo Canônico 4.0 — MCOH

O código atual organiza a análise em camadas e especializa a Mega-Sena por uma geometria hexagonal no universo cíclico de 60 posições.

### 5.1 Camadas a documentar no resultado

1. **Convergência:** frequência, FR e desvio de harmonia.
2. **Estabilidade temporal:** ICT e classes relativas.
3. **Saturação:** ISEG.
4. **Leitura linear:** ILLA e componentes documentados.
5. **Informacional:** entropia marginal.
6. **Microdinâmica:** MCP-MD, quando houver pelo menos 150 concursos válidos.
7. **Validação:** testes estatísticos e backtest cronológico.
8. **Geometria:** cobertura setorial e dispersão hexagonal.

As fórmulas operacionais existentes para ICT, ISEG, ILLA e alguns componentes são aproximações implementadas pelo projeto, pois a documentação de origem não define completamente todos esses indicadores. A API e os relatórios devem identificá-los como métricas internas/heurísticas, e não como estatísticas oficiais da CAIXA.

### 5.2 MCP-MD 1.0

Com W1 = 100 e W2 = 150:

[
\Delta_1=f_i(W1)-f_i(W2)
]
[
\Delta_2=f_i(W1)-f_i(T)
]
[
IMC_i=\Delta_1+\Delta_2
]
[
\gamma=\frac{\operatorname{Var}(f(W1))}{\operatorname{Var}(f(T))}
]
[
Score_i=ILLA_i+\gamma\cdot IMC_i^{norm}
]

O MCP-MD deve ficar indisponível quando T < 150 ou quando o denominador de gamma for zero. A indisponibilidade deve ser explícita; não substituir por zero sem informar o motivo.

**Atenção:** um score composto é um ranking heurístico, não uma probabilidade. Para convertê-lo em probabilidade seria necessário calibrar e validar essa transformação em dados fora da amostra.

### 5.3 MCOH — setores e dispersão

Particionar o universo em seis setores contíguos de dez dezenas:

- S1: 01–10
- S2: 11–20
- S3: 21–30
- S4: 31–40
- S5: 41–50
- S6: 51–60

Para um jogo, contar quantas dezenas ocupam cada setor, quantos setores estão cobertos e calcular medidas de equilíbrio da distribuição. O IDE atual combina cobertura e equilíbrio setorial:

[
IDE=0,6\cdot Cobertura\%+0,4\cdot Equilíbrio\%
]

A fórmula, os pesos e os limiares são critérios internos do projeto e devem ser versionados. IDE mede dispersão do bilhete no volante; não mede chance de acerto.

### 5.4 Correções necessárias identificadas na implementação

A auditoria do código encontrou pontos que precisam ser tratados antes de atribuir interpretação preditiva à camada geométrica:

1. **Distância calculada para o objeto errado:** `calcular_dispersao_hexagonal()` calcula a distância das dezenas escolhidas no bilhete aos centros setoriais. Isso mede alinhamento do bilhete com os centros, não a distância entre dezenas sorteadas e o conjunto apostado.
2. **Afirmação excessiva no retorno:** o texto atual afirma que a cobertura minimiza a distância para qualquer combinação sorteada. A métrica implementada não demonstra essa afirmação. Alterar a mensagem para “descreve cobertura e equilíbrio setorial do bilhete”.
3. **Convenção dos centros:** `core.py` deriva centros a partir de intervalos iniciados em 1, enquanto `modelo_hexagonal.py` documenta a base [05, 15, 25, 35, 45, 55]. Padronizar a convenção e testar explicitamente os limites 01 e 60.
4. **Separação entre cobertura e previsão:** a geometria pode ser usada como restrição de composição/diversificação visual. Não pode ser descrita como aumento de probabilidade de Sena, Quina ou Quadra.
5. **Métrica de proximidade correta:** se o produto quiser exibir proximidade histórica, calcular, para cada dezena sorteada d, a menor distância circular até uma dezena apostada a:
   [
   dist(d,J)=\min_{a\in J}\min(|d-a|,60-|d-a|)
   ]
   Agregar média, mediana, percentis e distribuição dessa distância em backtest. Manter esse resultado separado dos acertos exatos.
6. **Benchmark justo:** comparar o MCOH com jogos aleatórios que respeitem o mesmo tamanho de aposta e, quando aplicável, as mesmas restrições de paridade/setores. Usar múltiplas sementes e intervalos de confiança.

A base hexagonal [05, 15, 25, 35, 45, 55] é um arranjo geométrico regular. A afirmação de que todo número do volante fica a até cinco posições circulares de um desses seis pontos é uma propriedade geométrica da grade, não evidência de que uma aposta fixa tenha maior chance de coincidir com as seis dezenas sorteadas.

## 6. Geração de jogos e desdobramentos

### 6.1 Validação de entrada

- aceitar de 6 a 20 dezenas por aposta múltipla;
- não aceitar dezenas fora de 1–60;
- não aceitar duplicatas;
- normalizar e ordenar para apresentação;
- validar quantidade de jogos solicitada e limites de processamento.

### 6.2 Estratégias de geração

Manter estratégias identificadas e independentes:

- **Aleatória uniforme:** amostrar n dezenas sem reposição, com semente registrada;
- **Canônica MCOH:** aplicar regras de distribuição setorial e critérios de composição;
- **Frequência/FR/ICT/MCP:** ordenar ou ponderar por indicadores históricos, sempre marcadas como heurísticas;
- **Desdobramento:** converter um conjunto-base em apostas simples, calculando cobertura combinatória e custo;
- **Diversificação de carteira de jogos:** reduzir sobreposição entre bilhetes sem confundir diversificação de bilhetes com aumento da chance de cada combinação individual.

Toda geração deve registrar: estratégia, parâmetros, semente aleatória, versão do código, hash do histórico, timestamp e combinações geradas. A mesma configuração e semente devem reproduzir o mesmo resultado.

### 6.3 Cobertura entre jogos

Para M jogos simples distintos de seis dezenas, sem sobreposição de combinações, a probabilidade de Sena é:

[
P(\text{Sena em ao menos um jogo})=\frac{M}{50.063.860}
]

desde que M seja menor ou igual ao total de combinações e os bilhetes sejam distintos. Se houver bilhetes repetidos, contar combinações únicas, não linhas de bilhete.

A probabilidade cresce porque há mais combinações compradas, e não porque os números foram escolhidos por frequência, atraso ou geometria.

## 7. Avaliação de jogos e conferência pós-sorteio

A conferência deve calcular a interseção exata entre cada aposta e o resultado oficial:

[
A(J,R)=|J\cap R|
]

Classificação:
- 6 acertos: Sena;
- 5 acertos: Quina;
- 4 acertos: Quadra;
- 0 a 3: sem premiação.

Em apostas múltiplas, calcular a quantidade de combinações premiadas conforme a regra oficial para a quantidade de dezenas marcada. Não inferir prêmio monetário sem os valores oficiais de rateio do concurso.

Relatórios devem separar:
- acertos exatos;
- prêmios por faixa;
- custo efetivo;
- retorno efetivo, quando conhecido;
- proximidade numérica experimental;
- métricas de dispersão do bilhete.

Proximidade não é acerto e não gera prêmio. Nunca somar “quase acertos” à contagem de acertos.

## 8. Aprendizado de máquina e validação preditiva

### 8.1 Baseline obrigatório

O primeiro comparador é o modelo uniforme:

[
p_i=0,10\quad\forall i\in\{1,\ldots,60\}
]

O segundo comparador pode ser a frequência histórica, recalculada exclusivamente com concursos anteriores ao alvo. Modelos adicionais (regressão logística, árvores, Random Forest, Gradient Boosting e redes neurais) devem usar exatamente os mesmos alvos e divisões temporais.

### 8.2 Walk-forward sem vazamento

Para cada concurso-alvo t:

1. separar somente concursos anteriores a t;
2. construir atributos com esse prefixo;
3. ajustar transformações e modelo apenas no treino;
4. registrar a previsão antes de consultar o resultado t;
5. avaliar contra o resultado oficial;
6. avançar uma posição e repetir.

Não embaralhar concursos. Não usar o concurso-alvo para construir atributos, normalizar, selecionar variáveis ou ajustar hiperparâmetros.

### 8.3 Métricas

- Brier score marginal para as 60 dezenas;
- log loss, quando as probabilidades forem válidas e protegidas contra extremos;
- calibração por faixas de probabilidade;
- média e distribuição de acertos do top-6;
- comparação com baseline uniforme;
- intervalos de confiança por blocos temporais;
- testes de permutação/Monte Carlo;
- correção para múltiplos testes e múltiplas tentativas.

A expectativa de acertos de qualquer seleção fixa de seis dezenas contra um sorteio 6/60 é 0,6. Um top-6 com média próxima de 0,6 não demonstra vantagem.

### 8.4 Regra de promoção

Nenhum modelo experimental deve substituir o gerador canônico automaticamente. A promoção exige ganho fora da amostra, replicado em blocos independentes, calibração adequada, robustez, controle de múltiplas comparações e reprodutibilidade. Resultado inconclusivo ou sem ganho deve permanecer documentado como tal.

O resultado já registrado no framework do repositório — Brier uniforme 0,09000000 e frequência histórica 0,09006868 em 2.938 alvos — não mostra superioridade da frequência histórica nesse recorte. A regressão logística está documentada como experimental e ainda sem resultado integral declarado.

## 9. Arquitetura recomendada no projeto

Separar as responsabilidades em módulos:

| Módulo | Responsabilidade |
|---|---|
| `dados_mega_sena.py` | Importação, normalização, validação, metadados e hash |
| `probabilidade_mega_sena.py` | Combinações, odds, custo e faixas |
| `estatistica_mega_sena.py` | Frequência, FR, atraso, janelas, entropia e indicadores |
| `modelo_mcoh.py` | Setores, IDE e métricas geométricas descritivas |
| `gerador_mega_sena.py` | Geração aleatória, canônica e desdobramentos |
| `avaliador_mega_sena.py` | Acertos, conferência e métricas pós-sorteio |
| `backtest_mega_sena.py` | Walk-forward, baselines, ML e relatórios |
| `test_mega_sena_*.py` | Testes unitários, propriedades e regressão |

A aplicação Flask deve chamar esses módulos por uma camada de serviço, evitando duplicar fórmulas entre rotas, templates e scripts.

## 10. Testes de aceitação

### Matemática e regras
- `comb(60, 6) == 50_063_860`;
- `comb(n, 6)` para n de 6 a 20;
- soma das probabilidades hipergeométricas de j=0 a 6 igual a 1;
- probabilidade marginal uniforme igual a 0,10;
- preços calculados por quantidade de combinações e preço simples configurado.

### Dados
- rejeitar 5 ou 7 dezenas;
- rejeitar repetição dentro do concurso;
- rejeitar 0, 61, decimal, booleano e texto;
- detectar concurso duplicado, lacuna e divergência de metadados;
- manter ordenação cronológica.

### Geração
- cada jogo tem a quantidade solicitada;
- todas as dezenas são únicas e válidas;
- nenhuma combinação duplicada na lista final, salvo opção explícita;
- mesma semente reproduz a mesma saída;
- custos e quantidade de combinações conferem com a fórmula.

### Avaliação e ML
- acertos exatos conferem com interseção de conjuntos;
- proximidade não altera o total de acertos;
- alterar resultados futuros não muda previsões passadas;
- nenhuma transformação é ajustada com dados do alvo;
- baseline uniforme produz 0,10 para todas as dezenas;
- resultados de backtest informam período, tamanho da amostra, versão do modelo e hash dos dados.

## 11. Plano de execução

**P0 — Integridade e matemática**
1. obter o histórico completo e oficial;
2. auditar concursos, datas, duplicidades e lacunas;
3. atualizar metadados e hash;
4. centralizar fórmulas de combinação, probabilidade e custo;
5. criar testes matemáticos de referência.

**P1 — Correção da camada MCOH**
1. corrigir a semântica da métrica de distância;
2. padronizar centros e convenção circular;
3. remover afirmações de garantia preditiva;
4. adicionar benchmark contra jogos aleatórios;
5. separar IDE, proximidade e acerto exato.

**P2 — Geração e avaliação**
1. explicitar estratégias e sementes;
2. implementar cobertura combinatória e desdobramentos;
3. padronizar conferência de apostas simples e múltiplas;
4. registrar proveniência de cada jogo.

**P3 — Pesquisa preditiva**
1. executar baselines com histórico completo;
2. executar regressão logística em walk-forward;
3. comparar modelos em teste cronológico intocado;
4. só promover modelo se cumprir os critérios da seção 8.4.

## 12. Critério de conclusão

A especificação estará implementada quando as regras oficiais, fórmulas exatas, integridade dos dados, geração, conferência e testes estiverem cobertos por código e testes automatizados. A camada preditiva somente poderá ser considerada validada se apresentar evidência reproduzível fora da amostra; até lá, deve permanecer experimental.

**Aviso obrigatório na interface:** “As análises descrevem resultados passados e critérios de composição. Todos os sorteios são aleatórios e cada combinação simples de seis dezenas possui a mesma probabilidade matemática. Nenhum método garante prêmio ou vantagem futura.”
