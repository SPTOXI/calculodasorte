# Relatório inicial — Covariância e Associação nas nove loterias

**Data da execução exploratória:** 28/12/2026  
**Natureza:** descritiva, não preditiva; sem alteração dos geradores canônicos.

## Cobertura efetivamente encontrada nos arquivos do repositório

| Modalidade | Concursos disponíveis no arquivo consultado | Tratamento |
|---|---:|---|
| Mega-Sena | 53 | Pares de dezenas; histórico incompleto |
| Quina | 5.326 | Pares de dezenas |
| Lotofácil | 2.921 | Pares de dezenas |
| Timemania | 151 | Pares de dezenas; Time do Coração separado |
| Lotomania | 150 | Pares de dezenas, preservando 00 |
| +Milionária | 150 | Pares de dezenas e matriz de trevos separada |
| Dia de Sorte | 150 | Pares de dezenas; mês separado |
| Dupla Sena | 150 por sorteio | Duas matrizes independentes |
| Super Sete | 150 | Associações entre dígitos de colunas distintas |

Os arquivos históricos do repositório não têm a mesma profundidade. Em particular, o histórico Mega-Sena consultado contém somente 53 concursos; ele não permite uma conclusão robusta de longo prazo. A análise da Dupla Sena não mistura o primeiro e o segundo sorteios.

## Primeiros pares com maior lift observado

O lift compara a frequência observada de coocorrência com a expectativa teórica de um par sob sorteio uniforme sem reposição. Os pares abaixo são apenas os maiores valores encontrados no recorte consultado, não pares comprovadamente associados.

| Modalidade | Par / relação | Coocorrências | Esperado | Lift |
|---|---|---:|---:|---:|
| Mega-Sena | 16–24 | 5 | 0,45 | 11,132 |
| Quina | 01–53 | 32 | 16,85 | 1,899 |
| Lotofácil | 10–25 | 1.129 | 1.022,35 | 1,104 |
| Timemania | 26–52 | 8 | 1,00 | 7,972 |
| Lotomania | 10–12 | 15 | 5,76 | 2,605 |
| +Milionária | 21–41 | 8 | 1,84 | 4,356 |
| Dia de Sorte | 04–11 | 14 | 6,77 | 2,067 |
| Dupla Sena — 1º | 20–25 | 8 | 1,84 | 4,356 |
| Dupla Sena — 2º | 02–34 | 7 | 1,84 | 3,811 |
| Super Sete | Coluna 1=7 / Coluna 3=8 | 4 | — | 4,615 |

Na +Milionária, o par de trevos 03–04 apareceu 14 vezes, contra 10 coocorrências esperadas no modelo uniforme para dois trevos entre seis (lift 1,40).

## Interpretação e limites

1. Lift elevado em amostras pequenas é instável. Mega-Sena e Timemania têm amostras muito curtas nos arquivos atuais.
2. Foram examinados muitos pares. Os maiores lifts surgem naturalmente quando se procuram centenas ou milhares de combinações; sem correção por múltiplas comparações, não devem ser chamados de significativos.
3. Na Lotofácil, covariância amostral negativa pode coexistir com lift acima de 1 porque as marginais individuais também variam; a interpretação deve considerar ambas as medidas e a referência hipergeométrica.
4. O Super Sete foi tratado como sete variáveis posicionais categóricas. Não se compararam dígitos da mesma coluna.
5. Este primeiro processamento é exploratório e retrospectivo. Ainda não demonstra estabilidade em janelas independentes nem ganho preditivo walk-forward.

## Conclusão

A camada consegue calcular relações entre dezenas e, nas modalidades especiais, manter as dimensões adicionais separadas. Os dados atuais permitem uma primeira exploração nas nove modalidades, mas não autorizam promover pares ao gerador. A próxima validação necessária é walk-forward, com correção de múltiplas comparações, comparação contra baseline uniforme e modelo canônico, e histórico completo atualizado por modalidade.
