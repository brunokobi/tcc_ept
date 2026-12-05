# Texto do formulário do OSF, campo a campo

> Para copiar e colar no OSF. Passo a passo da submissão: `docs/pre-registro/osf-passo-a-passo.md`. A fonte de verdade é `plano-osf.md`: se mudar algo lá, mudar aqui também.
>
> **Modelo recomendado:** *Preregistration Template for Secondary Data Analysis* (van den Akker et al., 2021, *Meta-Psychology* 5). É feito para dados que já existem e tem a seção de conhecimento prévio dos dados, que é o ponto sensível deste estudo. Os títulos abaixo seguem os blocos e as perguntas desse modelo. A numeração e o texto exato das perguntas podem variar um pouco na tela do OSF: copie pelo assunto. Se o OSF só oferecer o modelo padrão (*OSF Preregistration*), a tabela no fim faz o de/para.
>
> **Registrado:** https://osf.io/q4fdk em 05/12/2026 (modelo *Secondary Data Preregistration*, embargo até 05/12/2027). O texto enviado segue este arquivo, com pequenos acréscimos de redação feitos na tela do OSF (definição curta de Q e S nas hipóteses, limitações da RAIS na coleta, poder em um parágrafo); o conteúdo do plano não mudou.
>
> Idioma: o texto está em português. O OSF aceita, mas uma versão em inglês aumenta o alcance e pode ser gerada a partir desta.

---

## Parte 1. Informações do estudo

**Título provisório**
Aderência territorial dos cursos técnicos da Rede Federal e evasão: presencial × EaD

**Autores**
Bruno Kobi (IFSul; ORCID [0009-0009-1957-8690](https://orcid.org/0009-0009-1957-8690)). Orientação: a designar (o curso está no início; o plano foi fechado pelo autor e será apresentado ao orientador quando houver designação, com eventuais mudanças registradas como desvio ou em novo registro antes da análise dos desfechos).

**Perguntas de pesquisa**
1. Cursos técnicos ofertados em territórios onde o emprego ligado ao curso é relativamente concentrado têm menos evasão e mais conclusão?
2. Choques de demanda por trabalho no setor do curso, durante o ciclo, aumentam a evasão (custo de oportunidade), sobretudo nos cursos subsequentes?
3. A associação entre aderência territorial e evasão é mais fraca na educação a distância do que no presencial?

**Hipóteses**
Desfecho principal: proporção de evasão do ciclo. Desfecho secundário: proporção de conclusão.
- **H1a (pertencimento):** maior aderência estrutural Q → menor evasão (β₁ < 0) e maior conclusão.
- **H1b (custo de oportunidade):** choque de demanda S durante o ciclo → maior evasão (β₂ > 0), mais forte em cursos subsequentes (β₄ > 0).
- **H2 (modalidade):** a associação de Q com a evasão é mais fraca na EaD (β₃ > 0). Hipótese secundária, pelo poder limitado (ver Poder).

Todas as hipóteses são direcionais; os testes são bicaudais com α = 0,05 e correção de Holm (ver Critérios de inferência).

---

## Parte 2. Descrição dos dados

**Conjuntos de dados**
1. **Plataforma Nilo Peçanha (PNP), microdados de eficiência acadêmica, edições 2018 a 2023** (MEC/SETEC). Cada ciclo de matrícula aparece uma vez, na edição seguinte ao fim previsto, com a situação final das matrículas. Subconjunto usado: ciclos de cursos técnicos (integrado, concomitante, subsequente e PROEJA) iniciados de 2011 a 2022: 22.316 ciclos, 1.855 deles EaD.
2. **RAIS, vínculos ativos em 31/12, 2012 a 2025** (MTE/PDET), agregados por região imediata do IBGE × subclasse CNAE 2.3 harmonizada × ano. Os 24 códigos antigos foram harmonizados para a CNAE 2.3 e conferidos com as tabelas oficiais do IBGE; 4 diferem em sucessores parciais, somando 0,37% dos vínculos de 2012–2017, e foram mantidos.
3. **Catálogo Nacional de Cursos Técnicos (CNCT), 4ª edição** (MEC; a 5ª edição não estava publicada em versão final), **CNAE 2.3** e **divisão regional de 2017** (IBGE).
4. **Mapa CNAE → curso** construído pelo autor (classificador T, spec 02), congelado em `data/reference/map_cnae_curso_v1.parquet`.

**Disponibilidade e acesso**
Todos os dados são públicos e agregados, sem dados pessoais. PNP: https://dadosabertos.mec.gov.br/pnp (licença ODbL). RAIS: microdados públicos do PDET/MTE. CNCT, CNAE e malhas: sites oficiais do MEC e do IBGE. Não há termo de uso restrito.

**Identificadores**
Repositório do projeto (código, dados derivados e mapa CNAE → curso): https://github.com/brunokobi/tcc_ept. Retrato do projeto no registro: tag `osf-v1`, https://github.com/brunokobi/tcc_ept/tree/osf-v1.

**Data de acesso**
PNP baixada em 18/11/2026. RAIS 2012–2025 baixada em 18 e 19/11/2026. CNCT 4ª edição (alteração de 29/11/2024).

**Coleta dos dados de origem**
A PNP é declarada pelas instituições da Rede Federal ao MEC (registros administrativos de matrícula). A RAIS é declarada pelos empregadores ao MTE. Nenhum dado foi coletado pelo autor.

**Dicionários**
Dicionário da PNP no portal de dados abertos do MEC; layout da RAIS no PDET. A construção das variáveis está em `docs/spec/01` a `04` do repositório.

---

## Parte 3. Variáveis

**Variáveis manipuladas**
Nenhuma (estudo observacional com dados secundários).

**Variáveis medidas**
- **Desfechos:** `evasao` e `conclusao`, proporções do ciclo com denominador nas matrículas do ciclo.
- **Q (aderência estrutural)** = ln QL(r, c, t₀ − 1), em que QL é a participação do emprego ligado ao curso c no território r dividida pela participação nacional, no ano anterior ao início do ciclo. Território = região imediata do IBGE do município da unidade, nas duas modalidades: a PNP registra as ofertas EaD na unidade, sem polo nem residência (ADR-0002). Na EaD, H2 mede a diferença no vínculo com o território da unidade. Padronizado (dp = 1) na amostra analítica.
- **S (choque durante o ciclo)** = ln L(r, c, t₁) − ln L(r, c, t₀), em que L é o emprego ligado ao curso no território, t₀ o início e t₁ o fim previsto do ciclo.
- **B (instrumento)** = Bartik *leave-one-out*: participações das subclasses no emprego ligado ao curso no território (ano base) × crescimento nacional de cada subclasse excluindo o próprio território.
- **EaD:** modalidade da oferta (1 = a distância). **Subsequente:** tipo de oferta.
- **Controles:** ln(matrículas do ciclo) e duração prevista do ciclo em anos. Território, campus e curso entram pelos efeitos fixos.

**Índices**
O emprego ligado ao curso é L(r, c, t) = Σ_k w(k, c) · E(r, k, t), em que E é o emprego da subclasse k e w(k, c) é o peso da subclasse no curso dado pelo mapa CNAE → curso. O mapa foi feito por um classificador (TF-IDF, embeddings e dois LLMs, com regra de combinação fixada no conjunto de desenvolvimento) e avaliado uma única vez no teste: macro-F1 de 0,83 [0,75; 0,88] no eixo, contra uma referência anotada por LLM. Uma anotação cega por um terceiro LLM em 80 subclasses do teste concorda com a referência (alfa de Krippendorff 0,86). A validação humana dessa subamostra será reportada se for feita. Pesos multicurso vêm de uma segunda passada do LLM (ADR-0005). Um caminho alternativo pela CBO (caminho O) entra como robustez.

---

## Parte 4. Conhecimento dos dados

**Publicações e trabalhos anteriores com estes dados**
O autor não publicou trabalhos com estes dados. Há literatura com a PNP e com a RAIS separadamente (revisão sistemática do projeto, `docs/revisao/sintese.md`, 143 estudos incluídos), mas nenhum estudo encontrado relaciona a aderência territorial CNAE → curso técnico com a evasão na PNP.

**Conhecimento prévio do autor**
Antes do registro, o autor viu:
- descritivas da PNP: número de ciclos e ofertas, taxas médias de evasão e conclusão;
- totais da RAIS e a conferência com o estoque oficial;
- distribuição, cobertura e correlações dos índices Q, S e B entre si e entre as variantes;
- métricas do classificador CNAE → curso;
- uma simulação de poder com Q **sorteado** e o desfecho real (não informa a relação real entre Q e evasão);
- perfil dos ciclos excluídos e Q de territórios com e sem oferta, sem desfechos. Os 360 ciclos sem Q têm mais EaD (19% contra 8%) e mais Norte (34% contra 11%) que os incluídos;
- o pipeline completo dos modelos rodado com desfechos **simulados**, com efeito conhecido. Isso inclui o F de primeiro estágio de S em B (≈ 47) e os diagnósticos de choques do Bartik, que não usam desfechos: 30.371 choques, número efetivo ≈ 1.418, maior peso 1%. No balanço, os choques se correlacionam com o Q do ano base (t ≈ −3,6) e não com as demais covariáveis (|t| < 2).

O autor **não** viu nenhuma relação entre desfecho (evasão ou conclusão) e Q, S ou B. O código de estimação tem uma trava: só roda com os desfechos reais depois que o link deste registro estiver no plano versionado.

---

## Parte 5. Análises

**Modelos estatísticos**
- **H1a e H2:** logit fracionário ponderado por matrículas, `Λ(β₁Q + β₃Q×EaD + γX + δ_campus×t + η_curso×t)`, com t = ano de início do ciclo. Modelo de probabilidade linear (LPM) com os mesmos efeitos fixos como espelho.
- **H1b:** `β₂S + β₄S×Subsequente + γX + α_oferta + τ_t`, em que oferta = campus × curso × modalidade. Modelo principal: 2SLS linear, com B instrumentando S e B × Subsequente instrumentando S × Subsequente. Forma reduzida reportada ao lado.
- Ofertas com um único ciclo não contribuem para H1b. Observações isoladas num grupo de efeito fixo (*singletons*) são removidas antes da estimação.
- **Implementação congelada** antes do registro: `src/tcc_aderencia/models/` e `scripts/run_models.py`, testados com dados simulados (`tests/test_models.py`).

**Tamanho de efeito de interesse**
Para H1a e H2: efeitos marginais médios de 1 dp de Q, em pontos percentuais, ponderados por matrículas, no presencial e na EaD. Para H1b: efeito de 1 dp de S em p.p.

**Poder estatístico**
Efeito mínimo detectável a 80%, por simulação com injeção de efeito na estrutura real (Q sorteado). A fração da variância de Q que sobra depois dos efeitos fixos de campus × t e curso × t é f = 0,38.

| Hipótese | Evasão (p.p.) | Conclusão (p.p.) |
|---|---|---|
| H1a | 1,3 | 1,6 |
| H2 (diferença de inclinação EaD) | 7,5 | 6,9 |

**Critérios de inferência**
- α = 0,05, bicaudal. Correção de Holm entre H1a, H1b e H2 no desfecho evasão; a conclusão é secundária, com Holm separado.
- Erros-padrão agrupados por região imediata (CR1), estatística t com G − 1 graus de liberdade.
- **H2:** bootstrap selvagem por cluster restrito (WCR, pesos de Webb, 9.999 réplicas, H₀: β₃ = 0 imposta) no espelho LPM, e p-valor de inferência por randomização (1.000 permutações da EaD entre as ofertas do mesmo campus). Critério: β₃ > 0 com p de Holm < 0,05 pelo bootstrap selvagem.
- Um resultado nulo é interpretado à luz do efeito mínimo detectável, não como ausência de efeito.

**Violação de pressupostos e não convergência**
- Se o logit fracionário não convergir, o LPM com os mesmos efeitos fixos passa a ser o modelo principal da hipótese, e isso é registrado como desvio.
- Se o F de primeiro estágio de H1b ficar abaixo de 10, H1b é reportada pela forma reduzida (B direto) e o 2SLS fica como secundário.
- Ciclos sem Q, S ou B saem só das análises que usam o índice. Sem *winsorização* dos desfechos (proporções). S e B *winsorizados* a 1%/99% só como sensibilidade.
- Qualquer desvio vai para `docs/pre-registro/desvios.md`, com data, motivo e impacto.

**Confiabilidade e robustez**
Variantes que reestimam o logit fracionário de H1a/H2 com o Q da variante, padronizado na amostra da variante:
R1 participação bruta (ln P); R2 caminho O (CBO); R3 nível de eixo; R5 território = região intermediária; R-zero ciclos com L = 0 incluídos com ln(QL + ε) + dummy; R-2019 sem os ciclos de DF e SE que usam a RAIS 2019; R-conf só subclasses com consenso entre os dois LLMs; R-T1 pesos da primeira passada do classificador.

Diagnósticos do Bartik em H1b: F de primeiro estágio por variável endógena; os 10 maiores pesos de Rotemberg; o enfoque no nível dos choques de Borusyak, Hull e Jaravel (choque = subclasse × período): número efetivo de choques, maior peso, balanço dos choques contra Q, ln(matrículas), duração, EaD e subsequente, e a estimativa equivalente com erro-padrão robusto à exposição.

Placebos, estimados no LPM: território sorteado em outra UF (1.000 sorteios, p empírico); Q de curso de outro eixo no mesmo território (100 sorteios); S do ciclo seguinte da mesma oferta (pré-tendência).

Seleção da oferta: comparação descritiva de Q entre territórios com e sem oferta, por eixo.

**Análises exploratórias** (rotuladas como tal no texto)
Heterogeneidade por eixo, região e tipo de oferta (inclinação de Q por grupo; grupos com menos de 200 ciclos agrupados em "outros"; p-valores ajustados por Benjamini–Hochberg); estudo de evento; SHAP.

---

## Parte 6. Declaração de integridade

Os autores declaram que as respostas acima são verdadeiras e completas, que nenhuma relação entre os desfechos e as variáveis de interesse foi examinada antes deste registro e que qualquer desvio do plano será reportado de forma transparente no trabalho final.

---

## De/para com o modelo padrão *OSF Preregistration*

| Campo do modelo padrão | Usar o bloco |
|---|---|
| Title / Description | Título provisório + Perguntas de pesquisa |
| Hypotheses | Hipóteses |
| Study type | *Observational study* |
| Blinding | *No blinding is involved in this study* |
| Study design | Painel de ciclos × território, com efeitos fixos (resumo de Modelos estatísticos) |
| Randomization | Não se aplica |
| Existing data | *Registration prior to analysis of the data* |
| Explanation of existing data | Conhecimento prévio do autor |
| Data collection procedures | Conjuntos de dados + Coleta dos dados de origem |
| Sample size | 22.316 ciclos técnicos 2011–2022 (1.855 EaD), antes das exclusões |
| Sample size rationale | Poder estatístico |
| Stopping rule | Não se aplica (dados já existentes, amostra completa) |
| Manipulated variables | Variáveis manipuladas |
| Measured variables | Variáveis medidas |
| Indices | Índices |
| Statistical models | Modelos estatísticos |
| Transformations | Variáveis medidas (log, padronização) |
| Inference criteria | Critérios de inferência |
| Data exclusion | Inclusão: técnico, curso casado ao CNCT (99,99%), Q definido (98%), ≥ 5 matrículas (exclui 1,5%) |
| Missing data | Violação de pressupostos (ciclos sem índice) |
| Exploratory analysis | Análises exploratórias |
| Other | Confiabilidade e robustez + Declaração de integridade |
