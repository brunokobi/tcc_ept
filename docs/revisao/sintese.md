# Revisão sistemática: busca, triagem e síntese preliminar

> Versão 1.3, 2026-11-28 (v1 em 2026-11-21; em 2026-11-28: bola de neve para trás e para frente, revisão dos excluídos pela leitura dos resumos, EduCAPES e BDTD). Triagem por título e resumo feita por LLM (Claude Opus 5.5), nos moldes da ADR-0004. Precisa ser revisada pelo pesquisador e completada com as bases que exigem acesso manual (seção 5). As afirmações sobre cada estudo vêm só do título e do resumo; o texto completo ainda não foi lido.

## 1. Busca (reproduzível)
- **Base:** OpenAlex (indexa SciELO, periódicos com DOI, BDTD/RCAAP/LA Referencia e repositórios). Script em `scripts/search_literature.py`; registros brutos em `docs/revisao/busca/`.
- **Campo:** título + resumo, publicações de 2008 em diante. Até 200 registros por string, ordenados por relevância (a paginação profunda exige chave da API).
- **Strings:**

| ID | Foco | Na base | Baixados |
|---|---|---|---|
| S1 | (evasão OR permanência OR conclusão…) AND (APL OR território OR mercado de trabalho…) AND (instituto federal OR educação profissional OR curso técnico…) | 384 | 200 |
| S2 | evasão AND (EaD) AND (curso técnico OR instituto federal OR e-Tec…) | 152 | 152 |
| S3 | (dropout OR attrition…) AND (vocational/technical education…) AND (local labor market OR labor demand OR skills mismatch…) | 44 | 44 |
| S4 | (dropout OR enrollment OR attainment…) AND (local labor demand OR Bartik OR shift-share OR labor market shock…) | 82 | 82 |

## 2. Critérios
**Incluir** estudos empíricos ou revisões, de 2008 em diante, que atendam a pelo menos uma das condições:
- **A:** relacionam evasão, permanência ou oferta da EPT técnica brasileira ao território, à estrutura produtiva ou ao mercado de trabalho local;
- **B:** medem evasão ou eficiência na Rede Federal em escala multicampi ou nacional;
- **C:** estudam evasão em cursos técnicos EaD (contexto de H2);
- **D:** estimam o efeito de choques de demanda de trabalho local sobre escolarização ou evasão (mecanismo de H1b e método).

**Excluir:**
- estudos só do ensino superior;
- estudos de caso de um curso ou de um campus sem variável territorial ou de mercado;
- relatos de prática;
- textos sem relação com evasão ou com contexto produtivo;
- duplicatas.

## 3. Fluxo PRISMA

| Etapa | n |
|---|---|
| Registros identificados (4 strings) | 478 |
| Após remover duplicatas | 471 |
| Excluídos pelo título | 405 |
| Resumos avaliados | 66 |
| Excluídos pelo resumo | 23 |
| Incluídos pela busca | 43 (A 10, B 7, C 12, D 14) |
| Bola de neve: candidatos (referências dos incluídos + estudos conhecidos, `scripts/snowball_literature.py`) | 118 |
| Bola de neve: excluídos pelo título | 104 |
| Bola de neve: incluídos | 14 (A 1, B 3, D 10), depois 17 com a revisão de 3 exclusões (abaixo) |
| Bola de neve para frente: candidatos (estudos que citam os incluídos, `snowball_literature.py --frente`) | 525 |
| Para frente: lista curta pelos termos dos critérios (os demais excluídos pelo título) | 59 |
| Para frente: incluídos | 33 (A 1, B 11, C 2, D 19) |
| Subtotal após a bola de neve | 93 (A 12, B 21, C 14, D 46) |
| Revisão por resumo: excluídos pelo título com resumo na OpenAlex | 852 de 998 |
| Revisão por resumo: lista curta (resumo com termos dos critérios), lidos um a um | 362 |
| Revisão por resumo: incluídos | 39 (A 7, B 6, C 12, D 14) |
| EduCAPES (`search_literature_br.py`): recuperados / novos únicos / incluídos | 400 / 298 / 10 (A 3, B 6, C 1) |
| BDTD: incluídos | 1 (A), achado no teste da API; a busca completa foi bloqueada (HTTP 403) |
| **Total incluído** | **143** (A 23, B 33, C 25, D 62) |

Revisão de consistência (2026-11-28): três estudos sobre choques de mercado de trabalho e evasão ou matrícula no ensino superior, excluídos na bola de neve para trás como "só ensino superior", foram incluídos em D, porque a categoria D abrange todos os níveis (como Charles, Hurst e Notowidigdo, 2018). A regra "excluir estudos só do ensino superior" vale para as categorias A a C. Na bola de neve para frente, 466 dos 525 candidatos saíram por um filtro automático de termos dos critérios aplicado ao título.

Revisão pela leitura dos resumos (2026-11-28): todos os 998 registros excluídos só pelo título tiveram o resumo buscado na OpenAlex (852 têm resumo). Os 362 cujo título ou resumo contém termos dos critérios foram lidos um a um; os demais ficaram excluídos (os sem resumo mantêm a decisão pelo título). A triagem continua feita por LLM e precisa de conferência humana numa amostra.

Detalhe por registro: `docs/revisao/triagem.csv`.

## 4. Síntese preliminar
**A. Território × EPT.** Os estudos brasileiros que ligam evasão ao território ou ao mercado de trabalho são **qualitativos ou locais**:
- Brose e Pereira (2025), subsequentes no RS e desenvolvimento regional;
- Souza e Lima (2026), leitura crítica de território, trabalho e abandono;
- Santos (2026), evasão como expressão das contradições do mercado de trabalho;
- Oliveira Neto (2025), paradoxo entre demanda e evasão no PROEJA Agropecuária;
- Silva (2023), mão de obra no setor sucroenergético e oferta de cursos;
- Hellmann (2016), observatório de indicadores do IFPR para planejar a oferta;
- (bola de neve) estudo sobre a expansão da Rede Federal e o desenvolvimento regional no Ceará (2025).

O mais próximo, em método, é Silva et al. (2025). Eles cruzam dados acadêmicos do IFCE com RAIS e CBO, mas o desfecho é a inserção no emprego, não a evasão. **Nenhum estudo brasileiro encontrado mede a aderência curso × estrutura produtiva do território com dados administrativos em escala nacional e a relaciona à evasão.** Essa é a lacuna do TCC. O paralelo internacional mais próximo, achado na bola de neve para frente, é Díaz-Serrano e Nilsson (2018; 2020), que relacionam a evasão escolar na Espanha à estrutura setorial e de qualificação dos mercados de trabalho locais, sem o vínculo curso a curso.

**B. Evasão na Rede Federal.**
- Silveira (2017), IFSP;
- Duarte (2019), permanência na Rede;
- Alves (2019), eficiência de cursos técnicos;
- Oliveira e Lima (2026), 10 anos da política de permanência e êxito.

A bola de neve acrescentou Dore e Lüscher (2011), evasão no ensino técnico de MG em escala estadual, uma análise da auditoria do TCU sobre evasão na Rede Federal (2025) e uma revisão integrativa sobre evasão no PROEJA (2021).

A BDTD trouxe Mantoanelli (2016), dissertação sobre desenvolvimento regional e evasão no Instituto Federal Catarinense, o estudo brasileiro mais próximo do tema em escala multicampi. A revisão por resumo trouxe um estudo sobre evasão no técnico subsequente em Mineração do IFMG num contexto de demanda regional favorável, o mecanismo de H1b num caso brasileiro, e o EduCAPES, um estudo sobre a relação entre oferta e procura nos cursos do IFAP e a evasão e outro sobre os indicadores de evasão da Rede Federal de 2003 a 2015.

A bola de neve para frente trouxe estudos de escala nacional ou de rede, todos descritivos e sem variável territorial: evasão na EPT dos institutos federais de 2014 a 2022 (SCHWERZ et al., 2022), motivos de abandono da EPT no Brasil (FERNANDES; SILVA, 2024), um *data warehouse* da evasão com dados da PNP (OLIVEIRA et al., 2024) e revisões sobre evasão na EPT e nos IFs.

Castro et al. (2020) comparam a eficiência acadêmica de cursos subsequentes EaD e presenciais, de forma descritiva. É o antecedente direto de H2.

**C. EaD técnica.** Predominam:
- levantamentos de causas: Faveret Filho et al., 2019a, b; Coelho et al., 2020; Neves e Moura, 2021; Lima et al., 2021;
- modelos preditivos com dados do AVA: Queiroga et al., 2017, 2018; Tamada, 2022.

O foco é o aluno e a plataforma, não o contexto econômico.

**D. Choques de demanda e escolarização.** Há evidência internacional consistente de que o custo de oportunidade importa:
- von Simson (2014): mercados de trabalho locais e evasão no ensino médio, Noruega;
- Atkin (2012/2016): empregos na indústria exportadora e abandono escolar, México;
- Shah e Steinberg (2015): emprego garantido e escolarização, Índia;
- Carrillo (2019): ciclos do café, Colômbia;
- Manacorda et al. (2010): demanda local, trabalho infantil e escola, Brasil;
- Saad e Fallah (2020);
- Demirci e Poyraz (2024);
- Chuan e Zhang (2025), com instrumentos shift-share.

A bola de neve acrescentou Charles, Hurst e Notowidigdo (2018), Cascio e Narayan (fracking), Jensen (2012), Oster e Steinberg (2013), Aparicio (boom imobiliário na Espanha), Clark (2011, desemprego juvenil na Inglaterra), Emery, Ferrer e Green (2012, booms de recursos), Shah e Steinberg (2017, choques de chuva), o estudo dos cassinos indígenas (2008) e um estudo de ciclo econômico e conclusão do ensino médio (2014). Black, McKinnish e Sanders (2005) é anterior ao recorte e entra só como referência clássica. Goldsmith-Pinkham et al. (2020) e Borusyak et al. (2022) entram no método, não na revisão.

A bola de neve para frente acrescentou 19 estudos em D, entre eles booms de petróleo e gás e escolaridade nos EUA, condições do mercado de trabalho local e transição para a formação profissional na Alemanha e na Áustria, desemprego local e decisões pós-obrigatórias no Reino Unido e o desemprego da área do curso como preditor de evasão. A revisão por resumo acrescentou, entre outros, a abertura comercial brasileira (instrumento *shift-share*) e a evasão no ensino superior, a demanda por trabalho na piscicultura de salmão e a conclusão do ensino médio na Noruega, booms de petróleo no Texas e de mineração no Chile e o mercado de trabalho local e o abandono escolar na França.

Isso fundamenta H1b e o uso de Bartik. Bessey e Backes-Gellner (2008) e LaForest (2022) tratam de evasão e escolha na educação profissional.

**Implicação para o TCC:**
- H1b tem base teórica e empírica internacional;
- H1a (pertencimento/aderência) e H2 (EaD) não têm teste quantitativo nacional anterior no Brasil;
- a contribuição é o índice de aderência com mapeamento validado e o desenho pré-registrado.

## 5. Pendências da revisão
1. **Bases com acesso manual:** Portal de Periódicos CAPES (login institucional), BDTD (a API bloqueou a busca automática com HTTP 403; exportar pela interface web) e Google Scholar (sem acesso automatizado). Rodar as mesmas strings e acrescentar os registros novos em `triagem.csv`, com base = nome da base. O EduCAPES já foi buscado.
2. **Bola de neve (feita em 2026-11-28 na OpenAlex, referências diretas dos incluídos; falta a bola de neve para frente e o Acórdão 506/2013 do TCU, que não está indexado):** itens originalmente listados: itens conhecidos do pesquisador ou citados nos incluídos que as strings não captaram:
   - Black, McKinnish e Sanders (2005, *ILR Review*), boom do carvão e evasão;
   - Charles, Hurst e Notowidigdo (2018, *AER*), booms imobiliários e ensino superior;
   - Cascio e Narayan (2022, *ILR Review*), fraturamento hidráulico e escolaridade;
   - Dore e Lüscher (2011, *Cadernos de Pesquisa*), evasão no ensino técnico em MG;
   - TCU, Acórdão 506/2013-Plenário, auditoria da evasão na Rede Federal;
   - os estudos listados em `referencias.md` como "a localizar".
3. **Revisão humana da triagem:** conferir os 43 incluídos e uma amostra dos excluídos pelo título (sugestão: 50, sorteio com seed fixa) e reportar a concordância.
4. **Leitura do texto completo** dos incluídos das categorias A e B e extração de desenho, dados, escala e resultado.
