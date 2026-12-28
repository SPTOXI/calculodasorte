# Matriz de Covariância e Associação — Experimento 1.0

## Estado
Camada experimental isolada. Não altera os geradores, scores, parâmetros ou saídas dos Modelos Canônicos 4.0.

## Escopo
Cobertura das nove modalidades da Caixa já suportadas no repositório:
Mega-Sena, Quina, Lotofácil, Timemania, Lotomania, +Milionária, Dia de Sorte, Dupla Sena e Super Sete.

## Métodos
- Sorteios sem reposição: indicadores binários de presença por número; covariância, correlação amostral, coocorrência observada, expectativa hipergeométrica, lift e z-score aproximado.
- Super Sete: variáveis categóricas posicionais; associações apenas entre colunas distintas. Não se calcula associação entre dígitos da mesma coluna.
- +Milionária: dezenas e trevos são dimensões separadas. A matriz principal das dezenas não mistura trevos.
- Dia de Sorte: dezenas e mês da sorte são dimensões separadas. O mês isolado é apresentado como frequência categórica; associação com dezenas exige manter mês e dezenas no mesmo registro.
- Timemania: dezenas e Time do Coração são dimensões separadas. A associação entre time e dezena requer registros sincronizados.
- Dupla Sena: primeiro e segundo sorteios devem ser analisados separadamente; análise cruzada entre os dois sorteios é uma extensão específica, não mistura automática.
- Lotomania: universo 00–99; o zero é válido e deve ser preservado.
- Demais modalidades: universo e quantidade sorteada conforme a modalidade.

## Referência nula
Para um sorteio uniforme de k elementos entre N, a probabilidade teórica de um par específico aparecer junto é k(k-1)/(N(N-1)). A covariância teórica entre dois indicadores distintos é:
`k(k-1)/(N(N-1)) - (k/N)^2`.
A associação observada deve ser comparada com essa referência; covariância negativa isolada é esperada pela amostragem sem reposição.

## Protocolo de teste
1. Validar integridade do histórico: sequência de concursos, duplicidades, tamanho do sorteio, domínio e dados adicionais.
2. Calcular matriz em janelas temporais predefinidas, mantendo ordem cronológica.
3. Medir estabilidade das associações entre blocos independentes.
4. Corrigir múltiplas comparações (por exemplo, Benjamini-Hochberg) antes de declarar pares relevantes.
5. Walk-forward: calcular associações apenas com concursos anteriores ao alvo.
6. Comparar qualquer estratégia baseada na matriz com baseline uniforme e modelo canônico, no mesmo conjunto de alvos.
7. Reportar métricas, intervalos de confiança e resultado inconclusivo quando faltar histórico.

## Limitações
- O z-score incluído no motor é aproximação diagnóstica e não substitui teste exato/permutação nem correção de múltiplas comparações.
- Associação não implica causalidade ou capacidade de prever sorteios independentes.
- A matriz é descritiva nesta versão; não produz dezenas nem altera jogos.
- Dados históricos incompletos ou com campos ausentes impedem uma avaliação completa da modalidade.

## Modalidades e codificação
| Modalidade | Codificação principal |
|---|---|
| Mega-Sena | 60 indicadores binários, 6 por concurso |
| Quina | 80 indicadores, 5 por concurso |
| Lotofácil | 25 indicadores, 15 por concurso |
| Timemania | 80 indicadores, 7 por concurso; Time do Coração separado |
| Lotomania | 100 indicadores (00–99), 20 por concurso |
| +Milionária | 50 indicadores, 6 por concurso; 6 trevos em dimensão separada |
| Dia de Sorte | 31 indicadores, 7 por concurso; mês separado |
| Dupla Sena | duas matrizes independentes, uma por sorteio |
| Super Sete | 7 colunas categóricas com dígitos 0–9 |

## Próxima etapa
Conectar leitores de histórico por modalidade e executar auditoria + walk-forward. Não promover a camada ao gerador sem ganho robusto, reproduzível e fora da amostra.
