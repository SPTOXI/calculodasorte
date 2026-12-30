# Relatório de validação estatística da matriz de covariância — 1.0

**Data da execução:** 30/12/2026  
**Repositório:** SPTOXI/calculodasorte  
**Workflow:** [GitHub Actions #9](https://github.com/SPTOXI/calculodasorte/actions/runs/52801103655)  
**Commit de código avaliado:** cce6440ef59a98dcfccde60c6b25f08308ada678  
**Artefato:** [relatório JSON (artefato do Actions)](https://github.com/SPTOXI/calculodasorte/actions/runs/52801103655/artifacts/18262291729)

## 1. Resultado executivo

- **9 testes automatizados aprovados**.
- Os históricos disponíveis foram processados nas nove modalidades; Dupla Sena foi analisada separadamente por sorteio.
- **Nenhum par passou pela correção Benjamini-Hochberg a 5%** em qualquer conjunto analisado.
- O diagnóstico walk-forward não mostrou excesso consistente de pares coocorrentes sobre a referência nula.
- Portanto, **não há evidência para integrar a matriz ao gerador canônico ou atribuir-lhe vantagem preditiva**.

## 2. Método

1. Para sorteios sem reposição, cada par foi testado por distribuição hipergeométrica condicional às frequências marginais observadas.
2. Os p-valores foram corrigidos em conjunto por Benjamini-Hochberg (FDR, q < 0,05).
3. A estabilidade foi examinada em três blocos cronológicos, comparando os 20 pares mais destacados por bloco (Jaccard).
4. No walk-forward, cada alvo foi avaliado usando apenas concursos anteriores. O ranking dos 10 pares foi atualizado incrementalmente; o número de pares presentes no alvo foi comparado à expectativa uniforme.
5. No Super Sete, foram testadas associações entre dígitos de colunas diferentes, nunca dentro da mesma coluna.

O walk-forward é diagnóstico exploratório. Seu erro-padrão e z descritivo não constituem teste confirmatório, pois os pares são dependentes e as janelas de treino são sobrepostas.

## 3. Cobertura dos dados disponíveis

| Modalidade | Registros válidos | Pares testados | Pares com q < 0,05 |
|---|---:|---:|---:|
| Mega-Sena | 53 | 1.770 | 0 |
| Quina | 5.326 | 3.160 | 0 |
| Lotofácil | 2.921 | 300 | 0 |
| Timemania | 151 | 3.160 | 0 |
| Lotomania | 150 | 4.950 | 0 |
| +Milionária — dezenas | 150 | 1.225 | 0 |
| +Milionária — trevos | 150 | 15 | 0 |
| Dia de Sorte — dezenas | 150 | 465 | 0 |
| Dupla Sena — 1º sorteio | 150 | 1.225 | 0 |
| Dupla Sena — 2º sorteio | 150 | 1.225 | 0 |
| Super Sete — pares entre colunas | 150 | 2.100 | 0 |

Os registros processados passaram pelas verificações de quantidade sorteada, repetição dentro do concurso e domínio numérico. Isso não prova que os arquivos contenham todos os concursos existentes.

**Limitações de cobertura que impedem uma conclusão definitiva:**
- Mega-Sena: somente 53 concursos no arquivo do repositório.
- +Milionária: 150 concursos no arquivo; não inclui o histórico 239–418 que o usuário compartilhou na conversa.
- Timemania, Lotomania, Dia de Sorte, Dupla Sena e Super Sete: arquivos locais com aproximadamente 150 concursos, insuficientes para avaliar estabilidade de longo prazo.
- O mês da sorte e o Time do Coração permanecem em análise de frequência separada; não foram incluídos no teste cruzado dezena-categoria nesta versão.

## 3.1 Estabilidade temporal dos 20 pares mais destacados

O Jaccard entre os conjuntos top-20 dos três blocos cronológicos foi baixo:

| Modalidade | Faixa de Jaccard entre blocos |
|---|---:|
| Mega-Sena | 0,000–0,026 |
| Quina | 0,000 |
| Lotofácil | 0,000–0,081 |
| Timemania | 0,000–0,053 |
| Lotomania | 0,000–0,026 |
| +Milionária | 0,000 |
| Dia de Sorte | 0,000–0,053 |
| Dupla Sena — 1º sorteio | 0,000 |
| Dupla Sena — 2º sorteio | 0,000–0,026 |

A baixa sobreposição indica que os pares mais destacados mudam bastante entre blocos. Isso é incompatível com tratar os pares observados como relações históricas estáveis. O Super Sete teve teste BH entre colunas, mas a estabilidade temporal posicional ainda não foi calculada nesta versão.

## 4. Walk-forward — pares top 10

| Modalidade | Alvos | Média observada de pares | Esperado sob referência nula | Excesso médio | z descritivo |
|---|---:|---:|---:|---:|---:|
| Mega-Sena | 27 | 0,074 | 0,085 | -0,011 | -0,21 |
| Quina | 5.226 | 0,0333 | 0,0316 | +0,0016 | +0,65 |
| Lotofácil | 2.821 | 3,454 | 3,500 | -0,046 | -1,73 |
| Timemania | 76 | 0,092 | 0,066 | +0,026 | +0,67 |
| Lotomania | 75 | 0,507 | 0,384 | +0,123 | +1,51 |
| +Milionária | 75 | 0,147 | 0,122 | +0,024 | +0,59 |
| Dia de Sorte | 75 | 0,480 | 0,452 | +0,028 | +0,35 |
| Dupla Sena — 1º | 75 | 0,093 | 0,122 | -0,029 | -0,86 |
| Dupla Sena — 2º | 75 | 0,187 | 0,122 | +0,064 | +1,22 |

Nenhum z descritivo atingiu magnitude de 1,96. Mesmo esse limite não deve ser interpretado como significância formal neste desenho. Os resultados positivos de Timemania, Lotomania, +Milionária, Dia de Sorte e segundo sorteio da Dupla Sena são pequenos, instáveis ou compatíveis com ruído; não comprovam ganho.

Super Sete passou pela correção BH e pela análise entre colunas, mas não recebeu walk-forward de seleção de pares nesta versão.

## 5. Interpretação

A maior parte dos lifts brutos elevados desaparece após condicionar às frequências marginais e corrigir múltiplas comparações. Exemplo: Lotomania teve um dos pares mais destacados com q = 0,06687, acima do limite de 0,05. Não deve ser rotulado como associação significativa.

O resultado nulo não prova que toda associação seja impossível; indica que, com estes dados e este protocolo, não foi detectada associação persistente que sobreviva à correção estatística.

## 6. Decisão técnica

**Manter a matriz como módulo experimental descritivo. Não integrar ao gerador canônico.**

Antes de qualquer novo teste preditivo:
1. Completar e versionar os históricos, especialmente Mega-Sena e +Milionária.
2. Acrescentar teste cruzado de mês da sorte e Time do Coração com dezenas.
3. Definir uma estratégia de seleção antes de examinar os alvos de teste.
4. Avaliar em período futuro intocado, com comparação pareada contra baseline e modelo canônico.
5. Repetir o experimento com protocolo e métricas pré-registrados.

## 7. Reprodutibilidade

Para reproduzir no ambiente Python 3.11:

```bash
python -m pytest -q test_matriz_covariancia_loterias.py test_validacao_estatistica_covariancia.py
python scripts/avaliar_covariancia_todas_loterias.py
python scripts/validar_covariancia_estatistica.py
```

**Conclusão final:** execução e testes de software aprovados; evidência estatística/preditiva de ganho não encontrada. O módulo não deve alterar as seleções das nove loterias nesta fase.
