# Validação de execução — Matriz de Covariância 1.0

**Data:** 30/12/2026  
**Repositório:** SPTOXI/calculodasorte  
**Workflow:** Validar matriz de covariância  
**Execução:** [GitHub Actions #1](https://github.com/SPTOXI/calculodasorte/actions/runs/52800163425)  
**Commit avaliado:** 4b705e26c54b43bde8dbe2c5c4525e6d7cb9b7ad

## Correção encontrada antes da execução

O executor apontava para `data/mega_sena_historico_completo.json`, arquivo que não existe no repositório. O histórico presente está em `data/mega_sena_historico.json`. O caminho foi corrigido no commit `6bd47b8301180b8fe3920983fbfb9fe34860153b`.

## Resultado automatizado

- Ambiente: GitHub Actions, Ubuntu, Python 3.11.
- Testes unitários: **5 aprovados**.
- Executor das nove modalidades: **9/9 processadas**, sem exceções.
- Artefato JSON: gerado e publicado com sucesso.
- Artefato: `relatorio-covariancia-todas-loterias`, ID `18261139154`, retenção até 29/01/2027.

Modalidades processadas:
1. Mega-Sena
2. Quina
3. Lotofácil
4. Timemania
5. Lotomania
6. +Milionária
7. Dia de Sorte
8. Dupla Sena — primeiro e segundo sorteios em matrizes separadas
9. Super Sete — associações entre colunas distintas

## O que foi validado

A execução confirma que:
- o módulo é importável no ambiente Python 3.11;
- os cinco testes unitários atuais passam;
- o executor encontra os arquivos configurados;
- os históricos são lidos e normalizados pelos caminhos implementados;
- a rotina de associação termina nas nove modalidades e gera o JSON de saída;
- a camada continua separada dos geradores canônicos.

## O que ainda NÃO foi validado

Esta execução **não** comprova:
- significância estatística dos pares de maior lift;
- estabilidade dos pares em blocos temporais independentes;
- controle de falsos positivos por múltiplas comparações;
- vantagem sobre baseline uniforme;
- ganho em relação aos modelos canônicos;
- capacidade preditiva fora da amostra.

O z-score do motor continua sendo uma aproximação diagnóstica. Não deve ser usado sozinho para declarar associação significativa, especialmente quando milhares de pares são examinados.

## Próxima etapa científica

1. Auditar a integridade e a cobertura temporal de cada arquivo histórico.
2. Implementar correção de múltiplas comparações (por exemplo, Benjamini-Hochberg) e, quando adequado, testes por permutação.
3. Fixar janelas e protocolo walk-forward por modalidade.
4. Em cada origem temporal, estimar associações usando somente concursos anteriores.
5. Definir antecipadamente como a matriz influenciará uma seleção experimental, sem modificar o gerador canônico.
6. Comparar no mesmo conjunto de concursos: baseline uniforme, modelo canônico e modelo experimental com covariância.
7. Reportar métricas, intervalos de confiança e resultado inconclusivo quando não houver evidência.

## Conclusão

**Validação computacional inicial: aprovada. Validação estatística/preditiva: pendente.**

O módulo está apto a seguir para a etapa de auditoria e backtest, mas ainda não deve ser integrado aos geradores nem utilizado como evidência de que pares históricos aumentam a chance de acerto.
