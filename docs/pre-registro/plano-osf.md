# Pré-registro (versão para o OSF)

> **Registrado no OSF em 05/12/2026: https://osf.io/q4fdk** (embargo até 05/12/2027). Modelo: OSF Preregistration, dados secundários. Versão registrada (v3, 2026-12-05). O orientador ainda não foi designado: o plano foi fechado pelo pesquisador e será apresentado ao orientador quando houver designação; qualquer mudança depois do registro vai para `desvios.md` ou para um novo registro, antes de ver os desfechos. Decisões fechadas: ADR-0001 (CNCT 4ª edição), ADR-0004 (referência LLM) e ADR-0005 (índices). Nenhum efeito foi estimado.

## 1. Título e autores
*Aderência territorial dos cursos técnicos da Rede Federal e evasão: presencial × EaD*. Bruno Kobi (IFSul; ORCID [0009-0009-1957-8690](https://orcid.org/0009-0009-1957-8690)). Orientação: a designar.

## 2. Hipóteses (spec 00)
Desfecho principal: **evasão** do ciclo. Desfecho secundário: **conclusão**.
- **H1a (pertencimento):** maior aderência estrutural Q → menor evasão (β₁ < 0) e maior conclusão.
- **H1b (custo de oportunidade):** choque de demanda S durante o ciclo → maior evasão (β₂ > 0), mais forte em cursos subsequentes (β₄ > 0).
- **H2 (modalidade):** a associação de Q com a evasão é mais fraca na EaD (β₃ > 0). **Secundária**, pelo poder limitado (seção 8).

## 3. Dados
- **PNP, eficiência acadêmica, edições 2018–2023:** cada ciclo aparece uma vez, na edição seguinte ao fim previsto, com a situação final das matrículas. Ciclos técnicos de 2011 a 2022 somam 22.316 ciclos, 1.855 deles EaD. Em 2018 o código do ciclo foi reconstruído (spec 01).
- **RAIS, vínculos ativos em 31/12, 2012–2025:** agregados por região imediata do IBGE × subclasse CNAE 2.3 (harmonizada) × ano. A harmonização de 24 códigos antigos foi conferida com as tabelas oficiais do IBGE: 4 diferem em sucessores parciais, somando 0,37% dos vínculos de 2012–2017, e foram mantidos (P21).
- **CNCT 4ª ed.** (ADR-0001; a 5ª edição não estava publicada em versão final quando o plano foi fechado), mapa CNAE → curso pelo classificador T (spec 02). O eixo principal foi avaliado no teste: macro-F1 0,83 [0,75; 0,88] contra a referência LLM. Uma anotação cega por um terceiro LLM de 80 subclasses do teste concorda com a referência (alfa 0,86); a validação humana dessa subamostra é reportada quando disponível. Os pesos multicurso vêm da segunda passada (ADR-0005). O caminho O (CBO) entra como robustez.
- **Inclusão:** ciclo de curso técnico (integrado, concomitante, subsequente e PROEJA) com curso casado ao CNCT (99,99%), Q definido (L > 0; 98% dos ciclos e 96% dos EaD, ADR-0005) e **≥ 5 matrículas** (exclui 1,5%).

## 4. Conhecimento prévio dos dados
Antes do registro, o pesquisador viu:
- descritivas da PNP (número de ciclos e ofertas, taxas médias de evasão e conclusão);
- totais da RAIS;
- distribuição, cobertura e correlações dos índices Q, S e B entre si e entre variantes (`docs/resultados/indices.json`);
- métricas do classificador;
- simulação de poder com Q **sorteado** e o desfecho real;
- perfil dos ciclos excluídos e Q de territórios com e sem oferta (sem desfechos);
- o pipeline dos modelos rodado com desfechos **simulados** (`run_models.py --simulado`), incluindo o F de primeiro estágio de S em B (≈ 47) e os diagnósticos de choque, que não usam desfechos: 30.371 choques, número efetivo ≈ 1.418, maior peso 1%; no balanço, os choques se correlacionam com o Q do ano base (t ≈ −3,6) e não com as demais covariáveis (|t| < 2).

Ele **não** viu nenhuma relação entre desfecho e Q, S ou B.

## 5. Variáveis
- **Desfechos:** `evasao` e `conclusao`, proporções do ciclo com denominador nas matrículas.
- **Q** = ln QL(r, c, t₀−1), em que QL é a participação do emprego ligado ao curso no território dividida pela participação nacional. Território = região imediata do campus. Padronizado (dp = 1) na amostra analítica.
- **S** = ln L(r,c,t₁) − ln L(r,c,t₀). **B** = Bartik *leave-one-out* sobre o emprego ligado ao curso (ADR-0005).
- **EaD** = modalidade da oferta. **Subsequente** = tipo de oferta.
- **Controles X:** ln(matrículas do ciclo) e duração prevista do ciclo em anos. Território, campus e curso entram pelos efeitos fixos.

## 6. Modelos (spec 04)
- **H1a e H2:** logit fracionário ponderado por matrículas, `Λ(β₁Q + β₃Q×EaD + γX + δ_campus×t + η_curso×t)`, com t = ano de início. LPM com os mesmos efeitos fixos (linearmodels) como espelho.
- **H1b:** `Λ(β₂S + β₄S×Subsequente + γX + α_oferta + τ_t)`. Oferta = campus × curso × modalidade. Modelo principal em 2SLS linear com B instrumentando S; reportar F de primeiro estágio (Montiel Olea–Pflueger), pesos de Rotemberg e teste de choques (Borusyak et al.).
- Oferta com um único ciclo não contribui para H1b (efeito fixo de oferta).
- Observações isoladas num grupo de efeito fixo (*singletons*) são removidas antes da estimação.
- Para H1a e H2 reportam-se também os **efeitos marginais médios** de Q (em p.p., ponderados por matrículas) no presencial e na EaD.
- **Implementação congelada:** `src/tcc_aderencia/models/` e `scripts/run_models.py` (testados com dados simulados, `tests/test_models.py`). O script só roda com os desfechos reais depois que o link do OSF estiver preenchido neste arquivo.

## 7. Inferência
- α = 0,05, bicaudal.
- Holm entre H1a, H1b e H2 no desfecho evasão. A conclusão é reportada como secundária, com Holm separado.
- **Erros agrupados por região imediata** (CR1). p-valores de H1a e H1b: estatística t agrupada com G − 1 graus de liberdade (logit fracionário para H1a; 2SLS para H1b).
- Para H2: **bootstrap selvagem por cluster restrito** (WCR, pesos de Webb, 9.999 réplicas, H₀: β₃ = 0 imposta), aplicado ao **espelho linear (LPM)** com os mesmos efeitos fixos, e p-valor de **inferência por randomização** (1.000 permutações da EaD entre as ofertas do mesmo campus) (P15).
- Critério para H2: β₃ > 0 com p de Holm < 0,05 pelo bootstrap selvagem. Um resultado nulo é interpretado à luz do MDE.

## 8. Poder (efeito mínimo detectável a 80%)
Simulação por injeção de efeito com a estrutura real (relatório de viabilidade, §9). A fração idiossincrática do Q real (variância que sobra após os efeitos fixos de campus × t e curso × t) é **f = 0,38** (0,40 no caminho O; 0,37 por eixo). O MDE por 1 dp de Q fica:

| Hipótese | Evasão (p.p.) | Conclusão (p.p.) |
|---|---|---|
| H1a | 1,3 | 1,6 |
| H2 (diferença de inclinação EaD) | 7,5 | 6,9 |

## 9. Robustez (spec 03)
| ID | Variante |
|---|---|
| R1 | Participação bruta (ln P) |
| R2 | Caminho O (CBO) |
| R3 | Nível de eixo |
| R5 | Território = região intermediária |
| R-zero | Ciclos com L = 0 incluídos com ln(QL + ε) + dummy (ADR-0005) |
| R-2019 | Sem os ciclos de DF e SE que usam a RAIS 2019 (P16) |
| R-conf | Só subclasses com consenso entre os dois LLMs |
| R-T1 | w_T da primeira passada (um ou poucos cursos por subclasse) em vez do multicurso |

Cada variante reestima o logit fracionário de H1a/H2 com Q da variante, padronizado na amostra da variante. Diagnósticos do Bartik em H1b: F de primeiro estágio por variável endógena; os 10 maiores pesos de Rotemberg; e o enfoque no nível dos choques de Borusyak, Hull e Jaravel (choque = subclasse × período t₀→t₁): número efetivo de choques, maior peso, balanço dos choques contra Q, ln(matrículas), duração, EaD e subsequente, e a estimativa equivalente no nível dos choques com erro-padrão robusto à exposição, reportada ao lado do erro agrupado por região.

Placebos (spec 04), estimados no LPM para viabilizar os sorteios:
- território sorteado em outra UF (1.000 sorteios; p empírico = fração dos placebos com |β| ≥ |β real|);
- Q de curso de outro eixo, no mesmo território (100 sorteios);
- S do ciclo seguinte da mesma oferta (pré-tendência), na especificação de H1b.

Seleção da oferta: comparação descritiva de Q entre territórios com e sem oferta, por eixo.

## 10. Exploratório (rotulado como tal)
- Heterogeneidade por eixo, região e tipo de oferta: inclinação de q por grupo no logit fracionário de H1a (grupos com menos de 200 ciclos agrupados em "outros"), p-valores ajustados por Benjamini–Hochberg entre todos os grupos.
- Estudo de evento.
- SHAP.

## 11. Dados faltantes e outliers
- Ciclos sem Q, sem S ou sem B saem só das análises que usam o índice.
- Reportar a comparação das características observáveis dos ciclos excluídos (`scripts/describe_sample.py`, `docs/resultados/amostra.json`). Já visto antes do registro: os 360 ciclos sem Q têm mais EaD (19% contra 8%) e mais Norte (34% contra 11%) que os incluídos.
- Se o logit fracionário não convergir, o LPM com os mesmos efeitos fixos passa a ser o modelo principal da hipótese (registrado como desvio). Se o F de primeiro estágio de H1b ficar abaixo de 10, H1b é reportada pela forma reduzida e o 2SLS fica como secundário.
- Sem *winsorização* dos desfechos (proporções). S e B são *winsorizados* a 1%/99% como sensibilidade, não no modelo principal.

## 12. Desvios
Registrar em `docs/pre-registro/desvios.md`. Texto pronto para o formulário do OSF, campo a campo: `docs/pre-registro/osf-formulario.md`.

Link OSF: https://osf.io/q4fdk (Secondary Data Preregistration, registrado em 05/12/2026 às 12:55, embargo até 05/12/2027)
