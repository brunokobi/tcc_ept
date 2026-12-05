# Aderência territorial e evasão nos cursos técnicos da Rede Federal: evidência nacional para presencial e EaD

> **Rascunho v1 (2026-12-05).** Seções 1 a 5 escritas antes do pré-registro, com resultados descritivos. Seções 6 e 7 com os modelos pré-registrados no OSF (<https://osf.io/q4fdk>, 05/12/2026), rodados uma vez sobre os dados reais (`reports/modelos/resultados.json`). Modelo de formatação do IFSul pendente (P7).

**Autor:** Bruno Kobi (IFSul; ORCID [0009-0009-1957-8690](https://orcid.org/0009-0009-1957-8690)). **Orientação:** a designar.

## Resumo

A Lei 11.892/2008 determina que os Institutos Federais orientem sua oferta para os arranjos produtivos locais, mas não há medida sistemática dessa aderência nem evidência nacional sobre sua relação com a evasão. A relação também não tem direção óbvia: um curso ligado à economia local pode dar sentido à formação e reter o estudante, ou um mercado aquecido no setor do curso pode puxá-lo para o emprego antes da conclusão. Este estudo constrói um índice de aderência territorial para os 22.316 ciclos de cursos técnicos da Rede Federal registrados na Plataforma Nilo Peçanha (edições 2018–2023), combinando a RAIS 2012–2025 com um mapeamento entre as 1.332 subclasses da CNAE e os 189 cursos civis do Catálogo Nacional de Cursos Técnicos feito por modelos de linguagem. O classificador atinge macro-F1 de 0,83 [IC 95%: 0,75; 0,88] no conjunto de teste, contra 0,46 de uma linha de base por TF-IDF, e o índice resultante concorda com uma construção independente pelas ocupações da CBO (Spearman 0,65). Com hipóteses e modelos pré-registrados, estima-se a associação da aderência estrutural com a evasão (logit fracionário com efeitos fixos de campus × ano e curso × ano), o efeito de choques de demanda no setor do curso (painel com instrumento *shift-share*) e a diferença entre presencial e EaD. A aderência estrutural não se associa à evasão: um desvio-padrão a mais do índice muda a evasão em −0,16 ponto percentual [IC 95%: −0,70; 0,38], intervalo que exclui o efeito mínimo detectável de 1,3 ponto, e não há diferença entre presencial e EaD. Choques de demanda no setor do curso não alteram a evasão nos cursos integrados e concomitantes, mas nos subsequentes um desvio-padrão a mais de crescimento do emprego eleva a evasão em 9,8 pontos [5,1; 14,4] e reduz a conclusão em 8,6 pontos, coerente com o custo de oportunidade de quem já concluiu o ensino médio. O vínculo com o território, medido pela estrutura do emprego, não explica a evasão; o ciclo do mercado de trabalho, sim, para o público que pode trocar a escola pelo emprego.

**Palavras-chave:** educação profissional e tecnológica; evasão; educação a distância; arranjos produtivos locais; mercado de trabalho local; modelos de linguagem.

## 1. Introdução

A territorialidade faz parte da identidade legal da Rede Federal. A Lei 11.892/2008 (art. 6º, IV) atribui aos Institutos Federais a tarefa de orientar sua oferta "em benefício da consolidação e fortalecimento dos arranjos produtivos, sociais e culturais locais", e as Diretrizes Curriculares Nacionais Gerais da EPT (Resolução CNE/CP 1/2021) reforçam o vínculo entre itinerários formativos e o mundo do trabalho. A expansão da Rede foi defendida como instrumento de desenvolvimento regional (PACHECO, 2011), mas a evidência empírica sobre a aderência da oferta ao território vem de estudos de caso, um campus por vez. Não há medida padronizada dessa aderência nem teste, em escala nacional, de sua relação com os resultados acadêmicos.

A evasão dá urgência à questão. Nos ciclos técnicos analisados aqui, a evasão média é próxima de 40% no presencial e mais alta na educação a distância (relatório de viabilidade do projeto). Os estudos nacionais associam a evasão a características do estudante, do curso e da instituição, mas não à estrutura econômica do lugar onde o curso é ofertado (seção 2).

A pergunta não tem resposta óbvia. Se a aderência aumentar a permanência, a diretriz legal ganha respaldo empírico e a gestão ganha um critério para planejar a oferta. Se mercados fortes no setor do curso puxarem estudantes para o trabalho antes da conclusão, a resposta adequada é outra: certificação intermediária, horários flexíveis, oferta subsequente ou EaD para trabalhadores.

Este artigo faz três contribuições. A primeira é uma medida nacional da aderência territorial da oferta técnica da Rede Federal, calculada para cada ciclo a partir de dados administrativos públicos. A segunda é metodológica: um mapeamento entre atividades econômicas (CNAE 2.3) e cursos técnicos (CNCT) construído com modelos de linguagem, avaliado contra uma amostra de referência e validado por uma construção independente pelas ocupações da CBO, publicado como dado aberto. A terceira é o teste pré-registrado de dois mecanismos com previsões opostas, pertencimento e custo de oportunidade, e da diferença entre presencial e EaD.

As hipóteses, registradas no OSF antes de qualquer estimação, são:

- **H1a (pertencimento):** maior aderência estrutural está associada a menor evasão e maior conclusão.
- **H1b (custo de oportunidade):** choques positivos de demanda por trabalho no setor do curso, durante o ciclo, estão associados a maior evasão, mais fortes nos cursos subsequentes.
- **H2 (modalidade):** a associação da aderência estrutural com a evasão é mais fraca na EaD.

H1a e H1b não se excluem: o desenho separa o **nível** da aderência, que é a estrutura do território, da **variação** de curto prazo da demanda, que é o choque, e cada um corresponde a um mecanismo.

Os resultados separam os dois mecanismos. A aderência estrutural não se associa à evasão, e o intervalo de confiança exclui efeitos acima de 0,7 ponto percentual por desvio-padrão. Os choques de demanda não alteram a evasão nos cursos integrados e concomitantes, mas a elevam fortemente nos subsequentes, em que o estudante já pode trocar a escola pelo emprego. Não há diferença detectável entre presencial e EaD.

## 2. Referencial e revisão da literatura

### 2.1 EPT, território e a crítica ao ajuste ao mercado

A tradição crítica da EPT brasileira recusa a formação subordinada às demandas imediatas do mercado e defende o trabalho como princípio educativo (FRIGOTTO; CIAVATTA; RAMOS, 2005). Este estudo adota uma noção de aderência que não é ajuste da escola ao empregador, mas vínculo do curso com a economia do território onde o estudante vive e trabalha, e trata essa tensão como objeto: se a aderência aumentar a evasão por custo de oportunidade, o resultado reforça a crítica de que o mercado compete com a escola pelo estudante trabalhador.

### 2.2 Evasão e permanência

O modelo de integração de Tinto (1975) explica a evasão pela integração acadêmica e social do estudante à instituição. Para estudantes não tradicionais, mais velhos, que trabalham ou estudam a distância, Bean e Metzner (1985) mostram que fatores externos, entre eles as oportunidades de emprego, pesam mais que a integração social. Kember (1989) e Rovai (2003) estendem esses modelos à educação a distância. No Brasil, Dore e Lüscher (2011) descrevem a evasão na educação técnica de nível médio em Minas Gerais como processo ligado à trajetória escolar e à inserção no trabalho. A aderência territorial entra nesses modelos como variável de ambiente: positiva quando dá sentido ao percurso, negativa quando o emprego no setor compete com a escola.

### 2.3 Revisão sistemática

A revisão seguiu um protocolo PRISMA (`docs/revisao/`). A busca principal foi feita na OpenAlex, que indexa SciELO, periódicos com DOI e repositórios de teses e dissertações. Usou quatro expressões de busca em título e resumo, para publicações de 2008 em diante, e identificou 478 registros (471 sem duplicatas), dos quais 43 atenderam aos critérios. A essa busca somaram-se a bola de neve para trás (referências dos incluídos) e para frente (estudos que os citam), a releitura pelos resumos de todos os registros excluídos pelo título e as buscas no EduCAPES e na BDTD. O total chegou a 143 estudos em quatro categorias:

| Categoria | Estudos | O que a literatura mostra | O que falta |
|---|---|---|---|
| A. Território e EPT | 23 | Vínculo entre oferta, desenvolvimento regional e evasão, em estudos qualitativos ou de um campus | Medida padronizada e escala nacional |
| B. Evasão na Rede Federal | 33 | Diagnósticos institucionais e séries nacionais descritivas, inclusive com a PNP | Variável territorial ou de mercado de trabalho |
| C. Evasão em cursos técnicos EaD | 25 | Causas declaradas e modelos preditivos com dados do ambiente virtual | Contexto econômico do estudante |
| D. Choques de demanda e escolarização | 62 | Efeito do custo de oportunidade sobre matrícula, conclusão e evasão, com desenhos quase experimentais | Vínculo entre cada curso e os setores que ele atende |

A triagem por título e resumo foi feita por modelo de linguagem e ainda não foi conferida pelo pesquisador. A conferência de uma amostra e a leitura do texto completo dos incluídos estão previstas, e as afirmações abaixo sobre cada estudo vêm do resumo.

**Território e EPT (A).** Os estudos brasileiros que ligam a evasão ao território ou ao mercado de trabalho são qualitativos ou locais. Eles tratam de cursos subsequentes no Rio Grande do Sul e o desenvolvimento regional (BROSE; PEREIRA, 2025), de leituras críticas de território, trabalho e abandono (SOUZA; LIMA, 2026; SANTOS, 2026), do paradoxo entre demanda e evasão no PROEJA (OLIVEIRA NETO, 2025) e da relação entre a mão de obra do setor sucroenergético e a oferta de cursos (SILVA, 2023). Dois casos se aproximam das hipóteses deste estudo. Diniz (2023) investiga a evasão alta num curso técnico subsequente em Mineração do IFMG, num contexto de demanda regional favorável à área, que é o mecanismo de H1b num caso brasileiro. Sena e Dias (2026) relacionam oferta e procura dos cursos de um campus do IFAP à evasão. Mantoanelli (2016) estuda desenvolvimento regional e evasão no Instituto Federal Catarinense, em escala multicampi, e Carvalho, Zotti e Brandt (2025) analisam a relação entre arranjos produtivos locais e cursos integrados num campus do IFC. Na direção inversa, Silva e Cavalcante (2025) estimam, com painel de municípios cearenses, o efeito da presença da Rede Federal sobre o desenvolvimento local. O estudo mais próximo em método cruza dados acadêmicos do IFCE com RAIS e CBO, mas o desfecho é a inserção no emprego, não a evasão (SILVA et al., 2025).

**Evasão na Rede Federal (B).** Há diagnósticos institucionais (SILVEIRA, 2017), estudos sobre permanência na Rede (DUARTE, 2019), sobre eficiência de cursos técnicos (ALVES, 2019) e sobre a política de permanência e êxito (OLIVEIRA; LIMA, 2026). Dore e Lüscher (2011) tratam a evasão no ensino técnico de Minas Gerais em escala estadual, e Oliveira e Carmo (2021) revisam a evasão no PROEJA. Estudos de escala nacional ou de rede descrevem a evasão nos institutos federais ao longo do tempo (SCHWERZ et al., 2022), seus motivos (FERNANDES; SILVA, 2024) e a organização dos dados da PNP para analisá-la (OLIVEIRA et al., 2024), sem variável territorial. Castro et al. (2020) comparam de forma descritiva a eficiência acadêmica de cursos subsequentes EaD e presenciais, antecedente direto de H2.

**EaD técnica (C).** Predominam levantamentos de causas da evasão (FAVERET FILHO et al., 2019; COELHO et al., 2020; NEVES; MOURA, 2021; LIMA et al., 2021) e modelos preditivos com dados do ambiente virtual (QUEIROGA et al., 2017; 2018; TAMADA, 2022). O foco é o estudante e a plataforma, não o contexto econômico. Isso deixa sem resposta a pergunta de H2: se o vínculo com a economia do território da unidade pesa menos quando o estudante não frequenta o campus.

**Choques de demanda e escolarização (D).** A evidência internacional mostra que o custo de oportunidade afeta a decisão de estudar, nos dois sentidos.
- *Mercados aquecidos afastam da escola.* O *boom* do carvão nos Estados Unidos reduziu a matrícula de jovens (BLACK; MCKINNISH; SANDERS, 2005). A abertura de cassinos em reservas indígenas elevou o emprego pouco qualificado e o abandono do ensino médio (EVANS; KIM, 2008). Booms imobiliários reduziram o ingresso no ensino superior (CHARLES; HURST; NOTOWIDIGDO, 2018) e aumentaram o abandono do ensino médio na Espanha (APARICIO, 2010). Booms de petróleo, gás e *fracking* reduziram a escolaridade de homens jovens (CASCIO; NARAYAN, 2022; ZUO; SCHIEFFER; BUCK, 2019; KUMAR, 2015). A expansão da piscicultura de salmão reduziu a conclusão do ensino médio na Noruega (NYHUS, 2020), e empregos industriais de exportação elevaram o abandono escolar no México (ATKIN, 2016). Os efeitos podem durar: booms de recursos naturais deixaram coortes menos escolarizadas no Canadá (EMERY; FERRER; GREEN, 2012) e ciclos do café, na Colômbia (CARRILLO, 2020).
- *Desemprego local retém na escola.* O desemprego juvenil local mantém estudantes na escola na Inglaterra (CLARK, 2011), e a conclusão do ensino médio na Noruega é contracíclica (REILING; STRØM, 2015). Mercados locais explicam parte da evasão no ensino médio norueguês (VON SIMSON, 2015).
- *A evidência não é uniforme.* No *boom* do petróleo em Dakota do Norte, o ingresso em cursos superiores de quatro anos caiu, mas a conclusão do ensino médio não mudou (NIEKAMP, 2025). Isso sugere que o efeito depende de qual etapa compete com o emprego.

Na educação profissional, as condições regionais do mercado de trabalho afetam a transição para a formação profissional na Alemanha (WEßLING; HARTUNG; HILLMERT, 2015; HILLMERT; HARTUNG; WEßLING, 2017). O desemprego regional pesa na escolha entre estudar e trabalhar dos egressos das escolas técnicas austríacas (BINDER; HAAG; THALER, 2025). A evasão na aprendizagem suíça é uma das formas de revisão da escolha educacional (BESSEY; BACKES-GELLNER, 2008). No Brasil, Manacorda et al. (2010) relacionam a demanda local por trabalho ao trabalho infantil. O paralelo mais próximo da aderência estrutural medida aqui é Díaz-Serrano e Nilsson (2018; 2020). Eles relacionam a evasão escolar na Espanha à estrutura setorial e de qualificação dos mercados de trabalho locais, mas sem o vínculo entre cada curso e os setores que ele atende. Esses estudos sustentam H1b e o desenho *shift-share* (BARTIK, 1991; GOLDSMITH-PINKHAM; SORKIN; SWIFT, 2020; BORUSYAK; HULL; JARAVEL, 2022).

**Lacuna.** A revisão aponta três lacunas, que correspondem às contribuições deste estudo:
1. Nenhum estudo brasileiro encontrado mede a aderência entre o curso e a estrutura produtiva do território com dados administrativos em escala nacional.
2. Os estudos de evasão na Rede Federal, inclusive os que usam a PNP, não incluem variável territorial.
3. A literatura sobre choques de demanda trata o mercado de trabalho local de forma agregada, ou por qualificação, e não pelo setor ligado ao curso que o estudante frequenta.

H1b tem base internacional consistente, ainda que heterogênea. H1a e H2 não têm teste quantitativo nacional anterior no Brasil.

### 2.4 Modelos de linguagem como instrumento de medida

Revisões sobre IA na educação apontam o predomínio de aplicações preditivas e o uso raro da IA para construir medidas (ZAWACKI-RICHTER et al., 2019). Modelos de linguagem usados como anotadores alcançam concordância comparável à humana em várias tarefas de classificação de texto (GILARDI; ALIZADEH; KUBLI, 2023; ZIEMS et al., 2024), desde que avaliados contra uma referência e com a concordância medida (KRIPPENDORFF, 2004). Aqui o modelo de linguagem não prediz o desfecho: ele constrói a ponte entre duas classificações oficiais, e essa ponte é validada antes de qualquer análise de efeito.

## 3. Dados

**Ciclos e desfechos.** Os microdados de eficiência acadêmica da Plataforma Nilo Peçanha (PNP), edições 2018 a 2023, registram cada matrícula com sua situação final. Cada ciclo (turma de um curso numa unidade, com início e fim previstos) aparece uma vez, na edição seguinte ao fim previsto. Na edição 2018, que não traz o código do ciclo, ele foi reconstruído a partir das colunas que o identificam. O painel tem 22.316 ciclos de cursos técnicos iniciados entre 2011 e 2022, 1.855 deles na EaD. Os desfechos são a evasão e a conclusão do ciclo, proporções com denominador nas matrículas. O curso de cada ciclo foi casado ao CNCT em 99,99% dos casos. A PNP informa só o município da unidade de ensino; na EaD, o polo do estudante não é identificado (ADR-0002).

**Estrutura produtiva.** Os microdados públicos da RAIS (vínculos ativos em 31 de dezembro, 2012 a 2025) foram agregados por região imediata do IBGE (510 territórios) e subclasse da CNAE 2.3 (1.332 subclasses), com as subclasses antigas (CNAE 2.0 a 2.2, cerca de 1% dos vínculos de 2012 a 2017) harmonizadas para a 2.3. Os totais nacionais coincidem com o estoque oficial em todos os anos, com diferença inferior a 0,03%, exceto em 2019, quando faltam vínculos da administração pública do Distrito Federal e de Sergipe (−1,76% no total). Uma análise de sensibilidade exclui os ciclos afetados.

**Cursos.** O CNCT, 4ª edição, descreve 189 cursos técnicos civis em 13 eixos tecnológicos, com perfil profissional, campo de atuação e ocupações da CBO associadas (164 dos 189 cursos).

**Amostra analítica.** Entram os ciclos com curso casado ao CNCT, índice de aderência definido e pelo menos cinco matrículas: 21.630 ciclos. Os 360 ciclos sem índice definido (nenhum emprego ligado ao curso no território) têm mais EaD (19% contra 8%) e mais ciclos do Norte (34% contra 11%) que os incluídos; os 326 com menos de cinco matrículas concentram-se em cursos concomitantes e subsequentes (`docs/resultados/amostra.json`).

## 4. Método

### 4.1 Mapeamento CNAE → curso

Para medir quanto do emprego de um território está ligado a um curso, cada subclasse da CNAE precisa ser ligada aos cursos que formam para ela. O mapeamento foi construído por dois caminhos independentes.

**Caminho T (texto).** Cada subclasse foi descrita pelo seu nome, pelas notas "compreende" e pelas atividades da CNAE; cada curso, pelo nome, perfil e campo de atuação do CNCT. Dois modelos de linguagem gratuitos, ERNIE 5.5 Flash como principal e Nemotron 3 Ultra como segundo provedor, classificaram todas as 1.332 subclasses no eixo tecnológico principal, com os cursos mais próximos por TF-IDF como sugestão. A regra de decisão foi fixada no conjunto de desenvolvimento antes da avaliação: vale o eixo do modelo principal, e a concordância entre os dois serve como indicador de confiança. Numa segunda passada, o modelo principal listou, para cada subclasse, todos os cursos do CNCT que formam para a atividade, com pesos que somam um (ADR-0005). O resultado é o peso `w_T(s, c)` de cada subclasse *s* em cada curso *c*: em média 4,7 cursos por subclasse, com 188 dos 189 cursos civis cobertos.

**Caminho O (ocupações).** O peso `w_O(s, c)` é a fração dos vínculos nacionais da subclasse que está nas ocupações CBO associadas ao curso pelo próprio CNCT. Esse caminho não usa texto nem modelo de linguagem e serve para validar o caminho T.

**Avaliação.** Uma amostra de 300 subclasses, estratificada por seção da CNAE e faixa de emprego, foi dividida antes de qualquer ajuste em desenvolvimento (99) e teste (201). Na falta de um segundo avaliador humano, a amostra foi anotada por um modelo de linguagem diferente dos usados no classificador, sem acesso às saídas dele (ADR-0004). As métricas medem, portanto, a concordância com essa referência, não com julgamento humano. Para verificar se a referência depende do modelo que a gerou, uma subamostra de 80 subclasses do teste foi anotada às cegas por um terceiro modelo de linguagem, de outra versão, sem acesso à referência nem ao classificador: a concordância com a referência foi alta (alfa de Krippendorff de 0,86; 94% aceitando os eixos secundários), com divergências concentradas em eixos vizinhos. A validação humana da mesma subamostra está em andamento [preencher].

### 4.2 Índices

**Aderência estrutural.** O emprego ligado ao curso *c* no território *r* no ano *t* é `L(r,c,t) = Σ_s w(s,c)·E(r,s,t)`, em que *E* são os vínculos da subclasse. O índice é o logaritmo do quociente locacional,

`Q(r,c,t) = ln[ (L(r,c,t) / E(r,t)) / (L(Brasil,c,t) / E(Brasil,t)) ]`,

medido no ano anterior ao início do ciclo. Zero indica a mesma participação do emprego ligado ao curso que a média do país.

**Choque de demanda.** `S = ln L(r,c,t₁) − ln L(r,c,t₀)` é o crescimento do emprego ligado ao curso entre o início e o fim previsto do ciclo.

**Instrumento.** O choque observado pode refletir fatores locais que também afetam a evasão. O instrumento *shift-share* `B = Σ_s z(r,c,s)·g₋ᵣ(s)` combina a participação de cada subclasse no emprego ligado ao curso no território, no ano base (`z`), com o crescimento nacional da subclasse fora do território (`g₋ᵣ`, *leave-one-out*). B é o crescimento que o emprego ligado ao curso teria se cada setor local crescesse como no resto do país (ADR-0005).

### 4.3 Estratégia de identificação

O índice Q é muito estável no tempo dentro de um território, de modo que efeitos fixos de oferta não identificariam H1a. Por isso H1a e H1b usam fontes de variação diferentes.

**H1a e H2.** Logit fracionário ponderado pelas matrículas (PAPKE; WOOLDRIDGE, 1996):

`E[y] = Λ(β₁·q + β₃·q×EaD + γ·X + δ_{campus×t} + η_{curso×t})`,

com q = Q padronizado, t = ano de início e controles X (logaritmo das matrículas e duração prevista). O efeito fixo de campus × ano absorve tudo o que é do campus e do território no ano; o de curso × ano, tudo o que é do curso no país. β₁ compara, portanto, o mesmo curso em campi onde seu setor pesa mais ou menos, relativamente aos outros cursos do mesmo campus. Um modelo de probabilidade linear com os mesmos efeitos fixos é o espelho.

**H1b.** Painel com efeitos fixos de oferta (campus × curso × modalidade) e de ano, em que S e S × subsequente são instrumentados por B e B × subsequente, por mínimos quadrados em dois estágios.

**Inferência.** Erros agrupados por região imediata. Correção de Holm entre H1a, H1b e H2 no desfecho evasão. Como os ciclos EaD se concentram em poucos territórios, H2 é testada por bootstrap selvagem por cluster com a hipótese nula imposta (pesos de Webb, 9.999 réplicas) e por inferência por randomização, permutando a modalidade entre as ofertas do mesmo campus.

**Robustez e placebos.** Q pela participação bruta, pelo caminho O, no nível do eixo, com a região intermediária como território, incluindo os ciclos sem emprego ligado, sem os ciclos afetados pela RAIS 2019, só com subclasses de consenso entre os dois modelos e com os pesos da primeira passada. Placebos: Q de um território sorteado em outra UF (1.000 sorteios), Q de um curso de outro eixo e S do ciclo seguinte da mesma oferta (pré-tendência).

**Poder.** Uma simulação com a estrutura real dos dados e Q sorteado indica efeito mínimo detectável, a 80% de poder, de 1,3 ponto percentual de evasão por desvio-padrão de Q em H1a e de 7,5 pontos na diferença de inclinação da EaD em H2. Por isso H2 foi registrada como hipótese secundária.

**Pré-registro.** Hipóteses, variáveis, modelos, inferência, robustez e regras para dados faltantes foram registrados no OSF (<https://osf.io/q4fdk>, 05/12/2026) antes de qualquer estimação com os desfechos reais. O código dos modelos foi escrito e testado com dados simulados antes do registro, e o script de estimação só roda com os desfechos reais depois que o link do registro é informado.

## 5. Validação do índice

**Classificador.** No conjunto de teste, o classificador T acerta o eixo de 89% das subclasses, com macro-F1 de 0,83 [0,75; 0,88]. As linhas de base ficam abaixo de 0,50 e o intervalo do classificador não se sobrepõe ao delas (Tabela 1, Figura 1). Os dois modelos concordam entre si com alfa de Krippendorff de 0,89; quando concordam (182 de 201 subclasses), a acurácia é 0,91, e quando divergem cai a 0,68, o que faz da concordância um bom indicador de confiança.

**Tabela 1.** Classificação do eixo tecnológico no conjunto de teste (201 subclasses).

| Método | Acurácia | Macro-F1 [IC 95%] |
|---|---|---|
| TF-IDF (linha de base) | 0,52 | 0,46 [0,39; 0,53] |
| Embeddings | 0,52 | 0,47 [0,40; 0,55] |
| Caminho O (CBO) | 0,59 | 0,45 [0,38; 0,53] |
| Nemotron (segundo modelo) | 0,85 | 0,76 [0,68; 0,81] |
| **Classificador T (ERNIE)** | **0,89** | **0,83 [0,75; 0,88]** |

Fonte: `docs/resultados/avaliacao-classificador-t.json`. Referência anotada por modelo de linguagem (ADR-0004).

**Cobertura.** Q está definido em 98% dos ciclos (96% dos EaD). Os demais não têm nenhum emprego ligado ao curso no território e entram só na análise de sensibilidade.

**Convergência T × O.** O Q calculado pelo caminho T e o calculado pelo caminho O, que não compartilham nenhuma informação além da RAIS, têm correlação de Spearman de 0,65 nos ciclos e mediana de 0,59 por curso (Figura 4). Para o choque S, a correlação é 0,53.

**Validade de face.** O Q de Agropecuária cresce com o peso da agropecuária no emprego do território: −1,19 no tercil menos agrícola, 0,46 no intermediário e 1,32 no mais agrícola (Figura 6). O mapa do índice (Figura 3) reproduz padrões conhecidos: Agropecuária acima da média no Centro-Oeste e no interior do Sul, Informática concentrada nas metrópoles.

**Instrumento.** S e B têm correlação de 0,42, e o F de primeiro estágio na especificação de H1b é cerca de 47 (sem desfechos).

**A oferta segue o território?** Uma pergunta da própria Lei 11.892/2008 pode ser respondida de forma descritiva antes de qualquer análise de efeito: os cursos estão onde há emprego ligado a eles? Para cada eixo, a Figura 8 compara o Q mediano de todos os pares território × curso nos territórios que têm o curso e nos que não têm (ano base 2018). Em 10 dos 12 eixos o Q mediano é maior onde há oferta. As maiores diferenças estão em Produção Industrial (−0,10 contra −0,99), Recursos Naturais (0,32 contra −0,40) e Segurança (−0,17 contra −0,86). Nos eixos Informação e Comunicação e Desenvolvimento Educacional e Social não há diferença. O padrão se repete no ano base 2014 (`docs/resultados/amostra.json`). A oferta acompanha, em parte, a estrutura produtiva, como pede a lei, mas a sobreposição está longe de ser completa: a maioria dos eixos tem Q mediano negativo mesmo onde há oferta, ou seja, o emprego ligado ao curso fica abaixo da média nacional na maior parte dos territórios onde ele é ofertado. A comparação é descritiva e não causal. Ela não compromete H1a, que compara cursos dentro do mesmo campus e ano, mas limita a generalização para territórios sem oferta.

**Figura 8.** Q mediano por eixo, em territórios com e sem oferta do curso (ano base 2018). Fonte: RAIS e PNP; `reports/figures/fig8_selecao_oferta.png`.

## 6. Resultados

Os modelos foram estimados uma única vez sobre os desfechos reais, depois do registro, com o código congelado na tag `osf-v1`. Houve um desvio: o logit fracionário não convergia porque cerca de 40 ciclos estão em grupos de efeito fixo com evasão toda 0 ou toda 1; esses grupos foram removidos, como fazem `fixest` e `ppmlhdfe`, e o desvio está documentado com data e motivo em `docs/pre-registro/desvios.md`. A evasão média por ciclo é de 44% e a conclusão, de 43%, o que dá a escala dos efeitos abaixo.

### 6.1 Aderência estrutural (H1a) e modalidade (H2)

A Tabela 2 resume H1a e H2. No presencial, um desvio-padrão a mais de Q muda a evasão em −0,16 ponto percentual (erro-padrão 0,28; IC 95%: −0,70 a 0,38) e a conclusão em +0,35 ponto (−0,27 a 0,97). Os sinais são os previstos, mas os efeitos são próximos de zero e não significativos. Como o intervalo da evasão exclui o efeito mínimo detectável de 1,3 ponto, o resultado nulo é informativo: se a aderência estrutural reduz a evasão, o efeito é pequeno. O modelo de probabilidade linear dá o mesmo resultado.

Na EaD, o efeito de Q é de +0,50 ponto na evasão (erro-padrão 1,42) e −0,33 na conclusão (1,21). A diferença de inclinação entre EaD e presencial (H2) não é significativa: p = 0,72 no bootstrap selvagem e p = 0,39 na inferência por randomização, na evasão; 0,57 e 0,19 na conclusão. Como previsto no registro, o poder para H2 é limitado (efeito mínimo detectável de 7,5 pontos), e o resultado não permite afirmar nem negar uma diferença moderada.

**Tabela 2.** Efeito de 1 dp de Q, em pontos percentuais (efeito marginal médio do logit fracionário; erro-padrão agrupado por região imediata).

| | Evasão | Conclusão |
|---|---|---|
| Presencial | −0,16 (0,28) | +0,35 (0,32) |
| EaD | +0,50 (1,42) | −0,33 (1,21) |
| H2: diferença de inclinação, p bootstrap selvagem | 0,72 | 0,57 |
| H2: p randomização | 0,39 | 0,19 |
| Ciclos / clusters | 20.942 / 370 | 20.914 / 370 |

Fonte: `reports/modelos/resultados.json`.

**Robustez e placebos.** As oito variantes pré-registradas mantêm o coeficiente de Q próximo de zero e não significativo nos dois desfechos (Tabela 5). A mais próxima de significância é o mapa no nível do eixo (R3), com p = 0,06, na mesma direção. O placebo de território sorteado em outra UF dá p empírico de 0,65 na evasão e 0,36 na conclusão; o de curso de outro eixo tem média próxima de zero; e o S do ciclo seguinte não antecipa a evasão (p = 0,20), sem sinal de pré-tendência.

**Tabela 5.** Coeficiente de q no logit fracionário por variante (erro-padrão).

| Variante | Evasão | Conclusão |
|---|---|---|
| Principal | −0,007 (0,013) | +0,016 (0,015) |
| R1 participação bruta | −0,010 (0,021) | +0,023 (0,025) |
| R2 caminho O (CBO) | −0,006 (0,013) | +0,007 (0,013) |
| R3 nível do eixo | −0,023 (0,012) | +0,028 (0,014) |
| R5 região intermediária | −0,009 (0,013) | +0,011 (0,014) |
| R-zero ciclos com L = 0 | −0,008 (0,013) | +0,016 (0,015) |
| R-2019 sem DF e SE | −0,008 (0,013) | +0,016 (0,015) |
| R-conf subclasses de consenso | −0,008 (0,013) | +0,017 (0,015) |
| R-T1 primeira passada | −0,004 (0,014) | +0,013 (0,014) |

### 6.2 Choques de demanda (H1b)

O instrumento é forte: F de primeiro estágio de 47 para S e de 62 para S × subsequente. A Tabela 3 traz os efeitos em pontos percentuais por desvio-padrão de S (0,35, isto é, cerca de 35% de variação do emprego ligado ao curso durante o ciclo).

Nos cursos integrados, concomitantes e PROEJA, o choque não altera a evasão: +0,2 ponto (erro-padrão 1,0; p = 0,82). Esse é o coeficiente que entrou na correção de Holm, e por ele H1b não se confirma (p de Holm = 1). Nos **subsequentes**, porém, o efeito é grande e na direção prevista: um desvio-padrão a mais de crescimento do emprego no setor do curso eleva a evasão em **9,8 pontos** (IC 95%: 5,1 a 14,4) e reduz a conclusão em **8,6 pontos** (−12,3 a −4,9). A interação com subsequente fazia parte da hipótese registrada ("mais forte em cursos subsequentes", β₄ > 0), mas não da família de Holm; seu p-valor (< 0,0001) sobreviveria a qualquer correção. A forma reduzida, com B no lugar de S, tem os mesmos sinais e significância.

No desfecho conclusão há um resultado na direção **oposta** à hipótese: nos cursos não subsequentes, o crescimento do emprego no setor **aumenta** a conclusão, em 6,5 pontos por desvio-padrão (4,3 a 8,8), significativo após Holm (p = 1,1 × 10⁻⁷). A hipótese previa sinal negativo, simétrico ao da evasão.

**Tabela 3.** Efeito de 1 dp de S, em pontos percentuais (2SLS com instrumento Bartik; erro-padrão agrupado).

| | Evasão | Conclusão |
|---|---|---|
| Integrado, concomitante e PROEJA (β₂) | +0,2 (1,0) | +6,5 (1,2) |
| Subsequente (β₂ + β₄) | +9,8 (2,4) | −8,6 (1,9) |
| F de primeiro estágio (S; S × subsequente) | 47; 62 | 47; 62 |
| p de Holm de β₂ | 1,00 | 1,1 × 10⁻⁷ |
| Ciclos / clusters | 20.853 / 370 | 20.853 / 370 |

**Figura 9.** Efeitos pré-registrados, em pontos percentuais por 1 dp de Q ou de S, com IC 95%; ponto cheio quando o intervalo exclui zero. Fonte: `reports/figures/fig9_resultados.png`.

**Diagnósticos do Bartik.** O instrumento combina 30.371 choques (subclasse × período), com número efetivo de cerca de 1.418 e maior peso de 0,8%, o que afasta a dependência de poucos choques. Pelos pesos de Rotemberg, porém, a construção de edifícios (CNAE 4120-4/00) responde por 25% da identificação, seguida por telecomunicações (7%). A estimativa equivalente no nível dos choques (BORUSYAK; HULL; JARAVEL, 2022), que agrega S sem separar os subsequentes, é de 0,05 (erro-padrão 0,03) na evasão e 0,08 (0,04) na conclusão. No balanço, os choques se correlacionam com o Q do ano base (t ≈ −3,6), o que já estava declarado no registro; não se correlacionam com matrículas, duração, EaD nem tipo de oferta.

### 6.3 Análises exploratórias

Previstas no registro e rotuladas como exploratórias, as inclinações de Q por eixo tecnológico, região e tipo de oferta não mostram heterogeneidade: depois do ajuste de Benjamini–Hochberg, nenhum grupo tem p abaixo de 0,36 em nenhum dos dois desfechos. As maiores estimativas pontuais (Turismo, Hospitalidade e Lazer; Nordeste) apontam na direção de H1a nos dois desfechos, menos evasão e mais conclusão, mas com intervalos amplos e sem significância após o ajuste. O estudo de evento e a decomposição por SHAP, também listados como exploratórios, não foram executados nesta versão: o primeiro depende de uma fonte de eventos de abertura e fechamento de estabelecimentos ainda não definida (pendência P6).

## 7. Discussão

**O território estrutural não explica a evasão.** O resultado central é um nulo bem medido. Comparando o mesmo curso em campi onde seu setor pesa mais ou menos, a evasão praticamente não muda, e o intervalo de confiança exclui efeitos acima de 0,7 ponto, pequenos diante de uma evasão média de 44%. O mecanismo de pertencimento, em que o curso ligado à economia local dá sentido à formação e retém o estudante, não aparece nos dados com essa medida. Duas leituras são compatíveis com isso. A primeira é substantiva: a decisão de evadir depende mais de fatores individuais, institucionais e pedagógicos, que a literatura de permanência destaca (seção 2.2), do que da estrutura produtiva do lugar. A segunda é de medida: Q captura o emprego formal no setor, não a percepção do estudante sobre suas chances, nem o emprego informal. O nulo vale para a aderência como a lei a descreve, isto é, a estrutura produtiva do território, e não exclui que vínculos mais diretos (estágios, parcerias com empresas) importem.

**O mercado de trabalho puxa o estudante subsequente.** O efeito dos choques aparece só onde a teoria do custo de oportunidade prevê. O aluno do subsequente já concluiu o ensino médio, costuma ser mais velho e tem acesso direto ao emprego; quando o setor do curso contrata, sair da escola para trabalhar fica mais vantajoso, e a evasão sobe. No integrado e no concomitante, em que o estudante ainda está no ensino médio, o mesmo choque não aumenta a evasão e **aumenta** a conclusão. Uma interpretação possível, que este estudo não testa, é que o mercado aquecido valoriza o diploma técnico para quem ainda não pode trabalhar em tempo integral, aumentando o retorno esperado de concluir. O sinal contrário à hipótese na conclusão deve ser lido com cautela até ser replicado.

**Magnitude e cautela.** Os efeitos nos subsequentes são grandes e vêm de um instrumento forte, mas há três razões para não tomá-los pelo valor exato. Um quarto da identificação vem da construção de edifícios, um setor de ciclo marcado; a estimativa no nível dos choques, que não separa os subsequentes, é menor e só marginalmente significativa; e os choques se correlacionam com o Q de partida. O sinal e a heterogeneidade por tipo de oferta são mais robustos que a magnitude.

**EaD.** Não há evidência de que a aderência funcione de outro modo na EaD, mas o estudo não tem poder para diferenças moderadas, e o território da EaD é medido na unidade, não no polo nem no domicílio do estudante. A pergunta continua aberta e depende de dados que a PNP não traz.

**Implicações.** Para o planejamento da oferta (Lei 11.892/2008), o resultado sugere que alinhar os cursos à estrutura produtiva local, por si, não reduz a evasão, embora possa ter outros méritos (empregabilidade, desenvolvimento regional) que este estudo não mede. Para a permanência, o recado é mais específico: nos cursos subsequentes, períodos de aquecimento do setor são momentos de risco, e políticas de permanência (horários compatíveis com o trabalho, auxílio, reconhecimento de experiência) podem ser direcionadas a eles. Isso dialoga com a crítica ao ajuste da escola ao mercado (seção 2.1): o mercado afeta a trajetória escolar não pela composição da oferta, mas pela conjuntura que disputa o tempo do estudante.

## 8. Limitações

- **Referência por modelo de linguagem.** As métricas do classificador medem concordância com uma referência anotada por modelo de linguagem; a validação humana de uma subamostra reduz, mas não elimina, esse limite (ADR-0004).
- **Território da EaD.** A PNP não informa o polo nem o município do estudante; o índice da EaD é medido no território da unidade, o que tende a atenuar a associação (é parte da hipótese H2, mas também um erro de medida).
- **Emprego formal.** A RAIS cobre só o emprego formal; em territórios com muita informalidade, Q mede a aderência ao setor formal.
- **Edição do CNCT.** O mapeamento usa a 4ª edição; cursos renomeados ou criados depois dependem do casamento de nomes (P2).
- **Associação, não causalidade, em H1a.** Os efeitos fixos cruzados controlam o que é do campus e do curso, mas não o que varia por curso dentro do campus e se correlaciona com o setor local.
- **Concentração do instrumento.** Um quarto da identificação de H1b vem de uma subclasse (construção de edifícios); a magnitude dos efeitos nos subsequentes depende desse setor.
- **Desvio do plano.** O logit fracionário remove grupos de efeito fixo com desfecho constante (separação), regra não prevista no registro; afeta cerca de 0,2% dos ciclos e só esse modelo.
- **Triagem da revisão por modelo de linguagem**, ainda sem conferência humana; a conferência de uma amostra e a leitura do texto completo dos incluídos estão previstas.

## 9. Conclusão

Este estudo mediu, pela primeira vez em escala nacional, a aderência territorial da oferta técnica da Rede Federal, com um mapeamento entre atividades econômicas e cursos feito por modelos de linguagem e validado por um caminho independente, e testou sua relação com a evasão sob um plano pré-registrado. A aderência estrutural, isto é, o peso do setor do curso no emprego do território, não explica a evasão: o efeito estimado é próximo de zero, com precisão suficiente para descartar efeitos relevantes. O que se associa à evasão é a conjuntura: nos cursos subsequentes, o crescimento do emprego no setor durante o ciclo eleva a evasão e reduz a conclusão, como prevê o custo de oportunidade. Nos cursos integrados e concomitantes, o mesmo crescimento não aumenta a evasão e se associa a mais conclusão, resultado contrário ao previsto que pede replicação.

Para a gestão da Rede, a lição é dupla. Alinhar a oferta ao território pode ter outros méritos, mas não é, por si, uma política de permanência. E a permanência no subsequente depende de reconhecer que o estudante disputa seu tempo com o mercado, sobretudo quando o setor contrata. Ficam abertas a pergunta sobre a EaD, para a qual faltam dados de localização do estudante e poder estatístico, e a validação humana do mapeamento, que reforçaria a principal contribuição metodológica.

## Disponibilidade de dados e código

Código, mapeamento CNAE → CNCT e dados derivados agregados: <https://github.com/brunokobi/tcc_ept> [DOI do Zenodo]. Resultados descritivos interativos: <https://tccept.brunokobi.tech>. Pipeline reproduzível por `scripts/reproduzir.sh`.

## Referências

> Referências do pré-projeto (ABNT conferida) e da revisão sistemática (metadados da OpenAlex, a conferir no texto completo antes da submissão).

ALVES, L. B. *Proposição de um procedimento para avaliação da eficiência de cursos técnicos nas escolas federais*. 2019. Dissertação (Mestrado). DOI: 10.22409/ppga.2019.mp.08487802648.

APARICIO, A. High-school dropouts and transitory labor market shocks: the case of the Spanish housing boom. *SSRN Electronic Journal*, 2010. DOI: 10.2139/ssrn.1663179.

ATKIN, D. Endogenous skill acquisition and export manufacturing in Mexico. *American Economic Review*, v. 106, n. 8, p. 2046-2085, 2016.

BARTIK, T. J. *Who benefits from state and local economic development policies?* Kalamazoo: W. E. Upjohn Institute, 1991.

BEAN, J. P.; METZNER, B. S. A conceptual model of nontraditional undergraduate student attrition. *Review of Educational Research*, v. 55, n. 4, p. 485-540, 1985.

BESSEY, D.; BACKES-GELLNER, U. *Dropping out and revising educational decisions: evidence from vocational education*. Zurich: University of Zurich, 2008. (Working paper). DOI: 10.5167/uzh-48531.

BINDER, D. C.; HAAG, N.; THALER, B. Study or work? The impact of social background and unemployment rates on the decision of vocational high school graduates in Austria. *Social Inclusion*, 2025. DOI: 10.17645/si.9772.

BLACK, D. A.; MCKINNISH, T. G.; SANDERS, S. G. Tight labor markets and the demand for education: evidence from the coal boom and bust. *ILR Review*, v. 59, n. 1, p. 3-16, 2005.

BORUSYAK, K.; HULL, P.; JARAVEL, X. Quasi-experimental shift-share research designs. *The Review of Economic Studies*, v. 89, n. 1, p. 181-213, 2022.

BRASIL. Conselho Nacional de Educação. Resolução CNE/CP nº 1, de 5 de janeiro de 2021. *Diário Oficial da União*, Brasília, 6 jan. 2021.

BRASIL. Lei nº 11.892, de 29 de dezembro de 2008. *Diário Oficial da União*, Brasília, 30 dez. 2008.

BRASIL. Ministério da Educação. *Catálogo Nacional de Cursos Técnicos*. 4. ed. Brasília: MEC, 2020 (conteúdo alterado em 29 nov. 2024).

BROSE, M. E.; PEREIRA, J. G. Evasão escolar nos cursos subsequentes de educação profissional e tecnológica. In: SEMINÁRIO INTERNACIONAL SOBRE DESENVOLVIMENTO REGIONAL, 2025. *Anais* [...]. 2025.

CARRILLO, B. Present bias and underinvestment in education? Long-run effects of childhood exposure to booms in Colombia. *Journal of Labor Economics*, v. 38, n. 4, 2020. DOI: 10.1086/706535.

CARVALHO, M. T.; ZOTTI, S. A.; BRANDT, A. G. A relação dos arranjos produtivos locais e os cursos técnicos integrados: o caso do Instituto Federal Catarinense – Campus Camboriú. *Revista Brasileira da Educação Profissional e Tecnológica*, v. 1, n. 25, e16800, 2025. DOI: 10.15628/rbept.2025.16800.

CASCIO, E. U.; NARAYAN, A. Who needs a fracking education? The educational response to low-skill-biased technological change. *ILR Review*, v. 75, n. 1, p. 56-89, 2022.

CASTRO, G. N. V. et al. Análise de eficiência acadêmica dos cursos subsequentes, nas modalidades à distância e presencial. *Research, Society and Development*, v. 9, n. 8, 2020. DOI: 10.33448/rsd-v9i8.5262.

CHARLES, K. K.; HURST, E.; NOTOWIDIGDO, M. J. Housing booms and busts, labor market opportunities, and college attendance. *American Economic Review*, 2018. DOI: 10.1257/aer.20151604.

CLARK, D. Do recessions keep students in school? The impact of youth unemployment on enrolment in post-compulsory education in England. *Economica*, 2011. DOI: 10.1111/j.1468-0335.2009.00824.x.

COELHO, M. G. S. C. et al. Evasão nos cursos da educação profissional técnica de nível médio na modalidade a distância. *Research, Society and Development*, v. 9, n. 9, 2020. DOI: 10.33448/rsd-v9i9.6306.

DÍAZ-SERRANO, L.; NILSSON, W. *School dropouts and the local labor markets: the role of the skills structure of the employment*. Working paper, 2018.

DÍAZ-SERRANO, L.; NILSSON, W. The regional anatomy of school dropouts in Spain: the role of the industry structure of local labour markets. *SSRN Electronic Journal*, 2020. DOI: 10.2139/ssrn.3596687.

DINIZ, E. M. Evasão na educação profissional: olhares sobre o curso técnico subsequente em mineração do IFMG – Campus Congonhas. *Observatorio de la Economía Latinoamericana*, v. 21, n. 6, 2023. DOI: 10.55905/oelv21n6-023.

DORE, R.; LÜSCHER, A. Z. Permanência e evasão na educação técnica de nível médio em Minas Gerais. *Cadernos de Pesquisa*, v. 41, n. 144, p. 770-789, 2011.

DUARTE, A. M. S. *A cartografia da permanência estudantil nos cursos de nível médio da Rede Federal de Educação*. 2019.

EMERY, J. C. H.; FERRER, A. M.; GREEN, D. A. Long-term consequences of natural resource booms for human capital accumulation. *Industrial and Labor Relations Review*, v. 65, n. 3, 2012. DOI: 10.1177/001979391206500310.

EVANS, W. N.; KIM, W. *The impact of local labor market conditions on the demand for education: evidence from Indian casinos*. 2008. (Working paper).

FAVERET FILHO, P. S. C. et al. Evasão escolar em cursos de educação profissional a distância: um levantamento de suas principais causas. *Brazilian Journal of Development*, 2019. DOI: 10.34117/bjdv5n7-014.

FERNANDES, T.; SILVA, E. M. Desafios ocultos: o que leva estudantes a abandonarem a educação profissional e tecnológica no Brasil? *Revista Educação, Cultura e Sociedade*, v. 14, n. 2, 2024. DOI: 10.30681/ecs.v14i2.12931.

FRIGOTTO, G.; CIAVATTA, M.; RAMOS, M. (org.). *Ensino médio integrado: concepção e contradições*. São Paulo: Cortez, 2005.

GILARDI, F.; ALIZADEH, M.; KUBLI, M. ChatGPT outperforms crowd workers for text-annotation tasks. *Proceedings of the National Academy of Sciences*, v. 120, n. 30, e2305016120, 2023.

GOLDSMITH-PINKHAM, P.; SORKIN, I.; SWIFT, H. Bartik instruments: what, when, why, and how. *American Economic Review*, v. 110, n. 8, p. 2586-2624, 2020.

HILLMERT, S.; HARTUNG, A.; WEßLING, K. A decomposition of local labour-market conditions and their relevance for inequalities in transitions to vocational training. *European Sociological Review*, 2017. DOI: 10.1093/esr/jcx057.

KEMBER, D. A longitudinal-process model of drop-out from distance education. *The Journal of Higher Education*, v. 60, n. 3, p. 278-301, 1989.

KRIPPENDORFF, K. *Content analysis: an introduction to its methodology*. 2. ed. Thousand Oaks: Sage, 2004.

KUMAR, A. Oil boom lowers human capital investment in Texas. In: [livro a conferir]. New York: Palgrave Macmillan, 2015. DOI: 10.1057/9781137530172_6.

LIMA, C. T. A. et al. Agentes condicionadores de evasão acadêmica nos cursos técnicos de educação à distância de um Instituto Federal. *Brazilian Journal of Development*, 2021. DOI: 10.34117/bjdv7n8-668.

MANACORDA, M. et al. Local labor demand and child work. *Research in Labor Economics*, v. 31, 2010. DOI: 10.1108/S0147-9121(2010)0000031014.

MANTOANELLI, I. *A relação entre o desenvolvimento regional e a evasão no Instituto Federal Catarinense*. 2016. Dissertação (Mestrado em Desenvolvimento Regional) – Universidade Regional de Blumenau, Blumenau, 2016.

NEVES, J. M.; MOURA, D. L. Evasão escolar na educação a distância: evidências de uma instituição federal de ensino. *TICs & EaD em Foco*, v. 7, n. 1, 2021. DOI: 10.18817/ticsead.v7i1.520.

NIEKAMP, P. Bakken out of education? Effects of the North Dakota oil boom on educational attainment. *Applied Economics*, 2025. DOI: 10.1080/00036846.2025.2518274.

NYHUS, O. H. *When outside options bite: labor demand in the Norwegian salmon farming industry and educational investments*. 2020. (Working paper).

OLIVEIRA NETO, J. C. *O paradoxo da demanda versus o insucesso e evasão dos cursos de formação – PROEJA no IFPA*. 2025.

OLIVEIRA, I. S.; ANDRADE, F. G.; et al. Construção de um data warehouse para uma análise multidimensional da evasão escolar: estudo de caso da Plataforma Nilo Peçanha. *Revista Principia*, 2024. DOI: 10.18265/1517-0306a2022id7235.

OLIVEIRA, P. L.; CARMO, N. C. A temática evasão escolar no contexto do PROEJA: uma revisão integrativa. *Revista Ponto de Vista*, v. 10, n. 1, 2021. DOI: 10.47328/rpv.v10i1.11880.

OLIVEIRA, W. N.; LIMA, R. S. 10 anos da política de permanência e êxito da Rede Federal: elementos iniciais de avaliação. In: SEMINÁRIO DE INICIAÇÃO CIENTÍFICA E TECNOLÓGICA DO IFG. *Anais* [...]. 2026.

PACHECO, E. (org.). *Institutos Federais: uma revolução na educação profissional e tecnológica*. Brasília: Fundação Santillana; São Paulo: Moderna, 2011.

PAPKE, L. E.; WOOLDRIDGE, J. M. Econometric methods for fractional response variables with an application to 401(k) plan participation rates. *Journal of Applied Econometrics*, v. 11, n. 6, p. 619-632, 1996.

QUEIROGA, E. M. et al. Modelo de predição da evasão de estudantes em cursos técnicos a distância a partir da contagem de interações. *Revista Thema*, v. 15, 2018. DOI: 10.15536/thema.15.2018.425-438.868.

QUEIROGA, E. M. et al. Predição de estudantes com risco de evasão em cursos técnicos a distância. In: SIMPÓSIO BRASILEIRO DE INFORMÁTICA NA EDUCAÇÃO, 2017. *Anais* [...]. DOI: 10.5753/cbie.sbie.2017.1547.

REILING, R. B.; STRØM, B. Upper secondary school completion and the business cycle. *Scandinavian Journal of Economics*, v. 117, n. 1, 2015. DOI: 10.1111/sjoe.12088.

ROVAI, A. P. In search of higher persistence rates in distance education online programs. *The Internet and Higher Education*, v. 6, n. 1, p. 1-16, 2003.

SANTOS, R. P. Educação profissional e empregabilidade: a evasão escolar como expressão das contradições do mercado de trabalho. *Revista Científica Multidisciplinar Núcleo do Conhecimento*, 2026. DOI: 10.5281/zenodo.23028921.

SCHWERZ, D. L. et al. "Este aluno não vem mais, professor!": um estudo sobre evasão escolar na educação profissional tecnológica dos institutos federais – 2014 a 2022. *Enciclopédia Biosfera*, 2022. DOI: 10.18677/encibio_2022d35.

SENA, K. C.; DIAS, C. A. G. M. *Relação entre oferta e procura nos cursos do Instituto Federal do Amapá (IFAP) em Pedra Branca do Amapari e sua influência na evasão escolar*. EduCAPES, 2026.

SILVA, C. R. M.; CAVALCANTE, J. M. Expansão da Rede Federal de Educação Profissional, Científica e Tecnológica no Estado do Ceará: qual o impacto no desenvolvimento local? *Revista Brasileira da Educação Profissional e Tecnológica*, 2025. DOI: 10.15628/rbept.2025.16120.

SILVA, J. D. *A necessidade de mão de obra qualificada no setor sucroenergético e os cursos técnicos no interior do estado de São Paulo*. 2023. Dissertação (Mestrado) – Universidade de São Paulo. DOI: 10.11606/d.74.2023.tde-09092024-104814.

SILVA, M. C. B. et al. Evasão acadêmica e empregabilidade: a influência do tempo de permanência na inserção profissional de egressos. In: ESCOLA REGIONAL DE INFORMÁTICA DO ESPÍRITO SANTO, 2025. DOI: 10.5753/eries.2025.16021.

SILVEIRA, F. R. *A evasão de estudantes no Instituto Federal de Educação, Ciência e Tecnologia de São Paulo*. 2017. Tese (Doutorado) – Unicamp. DOI: 10.47749/t/unicamp.2017.988985.

SOUZA, A. G. R.; LIMA, R. D. Território, trabalho e abandono escolar: uma leitura crítica da evasão nos cursos técnicos subsequentes. Even3, 2026. DOI: 10.29327/5990232.1-7.

TAMADA, M. M. *Predição de evasão de cursos técnicos em EaD através de técnicas de aprendizado de máquina em duas etapas*. 2022. Tese (Doutorado em Informática) – Universidade Federal do Amazonas, Manaus, 2022.

TINTO, V. Dropout from higher education: a theoretical synthesis of recent research. *Review of Educational Research*, v. 45, n. 1, p. 89-125, 1975.

VON SIMSON, K. Explaining upper secondary school dropout: new evidence on the role of local labor markets. *Empirical Economics*, 2015. DOI: 10.1007/s00181-014-0829-3.

WEßLING, K.; HARTUNG, A.; HILLMERT, S. Spatial structure counts: the relevance of regional labour-market conditions for educational transitions to vocational training. *Empirical Research in Vocational Education and Training*, v. 7, 2015. DOI: 10.1186/s40461-015-0024-6.

ZAWACKI-RICHTER, O. et al. Systematic review of research on artificial intelligence applications in higher education – where are the educators? *International Journal of Educational Technology in Higher Education*, v. 16, art. 39, 2019.

ZIEMS, C. et al. Can large language models transform computational social science? *Computational Linguistics*, v. 50, n. 1, p. 237-291, 2024.

ZUO, N.; SCHIEFFER, J.; BUCK, S. C. The effect of the oil and gas boom on schooling decisions in the U.S. *Resource and Energy Economics*, v. 55, 2019. DOI: 10.1016/j.reseneeco.2018.10.002.
