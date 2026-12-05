# Índice da documentação

| Documento | Conteúdo |
|---|---|
| [preprojeto/preprojeto.md](preprojeto/preprojeto.md) | Pré-projeto completo (transcrição do PDF original, ao lado) |
| [cronograma.md](cronograma.md) | Etapas, meses e marcos |
| [pendencias.md](pendencias.md) | Pontos a verificar e decisões em aberto |
| [prospeccao/relatorio-viabilidade.md](prospeccao/relatorio-viabilidade.md) | Prospecção inicial dos dados (viabilidade) |
| [prospeccao/verificacao-dados-completos.md](prospeccao/verificacao-dados-completos.md) | Verificação final de viabilidade com todos os dados (RAIS 2012–2025 + PNP 2019–2023) |
| [../reports/figures/](../reports/figures/) | Figuras descritivas (classificador, mapa do Q, convergência, distribuições, PRISMA); página em `reports/pagina/`, publicada em https://tccept.brunokobi.tech |
| [resultados/validacao-llm-independente.json](resultados/validacao-llm-independente.json) | Anotação cega de 80 subclasses por um terceiro LLM (Sonnet 5.5) contra a referência e o classificador; complemento da validação humana (ADR-0004) |
| [resultados/amostra.json](resultados/amostra.json) | Ciclos incluídos × excluídos e seleção da oferta (Q com e sem oferta, por eixo), sem desfechos |
| [resultados/indices.json](resultados/indices.json) | Índices Q, S, B por ciclo: cobertura, distribuição, convergência T × O e robustez |
| [resultados/avaliacao-classificador-t.json](resultados/avaliacao-classificador-t.json) | Avaliação única do classificador T no teste (marco G2): métricas, alfa inter-LLM, convergência T × O |
| [preprojeto/preprojeto-v2.md](preprojeto/preprojeto-v2.md) | Pré-projeto v2 (revisão para A1) |
| [../paper/artigo.md](../paper/artigo.md) | Rascunho v1 do artigo, completo (resultados pré-registrados, discussão e conclusão) |
| **Specs** | |
| [spec/00-visao-geral.md](spec/00-visao-geral.md) | Pergunta, hipóteses, objetivos e arquitetura do pipeline |
| [spec/01-fontes-de-dados.md](spec/01-fontes-de-dados.md) | Fontes, chaves de junção, granularidade e harmonização |
| [spec/02-classificador-cnae-cnct.md](spec/02-classificador-cnae-cnct.md) | Amostra de referência, classificador IA, avaliação |
| [spec/03-indice-aderencia.md](spec/03-indice-aderencia.md) | Definição formal do índice de aderência |
| [spec/04-modelagem-identificacao.md](spec/04-modelagem-identificacao.md) | Modelos, estratégia de identificação, robustez, SHAP |
| [spec/05-produto-tecnico.md](spec/05-produto-tecnico.md) | Painel, servidor MCP, chat e sua avaliação |
| [spec/06-ciencia-aberta-etica.md](spec/06-ciencia-aberta-etica.md) | OSF, Zenodo, ética (CNS 510/2016), limitações |
| **Decisões (ADR)** | |
| [adr/0000-template.md](adr/0000-template.md) | Modelo de ADR |
| [adr/0001-edicao-cnct.md](adr/0001-edicao-cnct.md) | Qual edição do CNCT (4ª × 5ª) — *proposta* |
| [adr/0002-definicao-territorio.md](adr/0002-definicao-territorio.md) | Unidade territorial — *proposta* |
| [adr/0003-stack.md](adr/0003-stack.md) | Stack técnica — *aceita* |
| [adr/0004-avaliador-unico.md](adr/0004-avaliador-unico.md) | Amostra de referência anotada por LLM — *proposta* |
| [adr/0005-indices-q-s-b.md](adr/0005-indices-q-s-b.md) | Definições operacionais de Q, S e B (Bartik sobre emprego ligado, Q com L = 0, w_T esparso) — *proposta* |
| [adr/0006-pagina-descritiva-antes-do-g4.md](adr/0006-pagina-descritiva-antes-do-g4.md) | Página pública só descritiva (tccept.brunokobi.tech) antes do G4 — *aceita*; cumprida: depois do G4 o site passou a mostrar os resultados |
| **Pré-registro e revisão** | |
| [pre-registro/plano-osf.md](pre-registro/plano-osf.md) | Pré-registro, versão para o OSF (v3) |
| [pre-registro/osf-formulario.md](pre-registro/osf-formulario.md) | Texto do formulário do OSF campo a campo, pronto para colar |
| [pre-registro/osf-passo-a-passo.md](pre-registro/osf-passo-a-passo.md) | Passo a passo da submissão no OSF (conta, modelo, embargo, link) |
| [pre-registro/email-coordenacao.md](pre-registro/email-coordenacao.md) | Rascunho de e-mail à coordenação sobre avançar sem orientador |
| [pre-registro/desvios.md](pre-registro/desvios.md) | Registro de desvios do plano |
| [defesa/resumo-orientador.md](defesa/resumo-orientador.md) | Resumo de uma página para o orientador: pergunta, dados, desenho, resultados e onde precisa de orientação |
| [defesa/slides.md](defesa/slides.md) | Slides da apresentação em Markdown (Marp), exportáveis para PPTX |
| [declaracao-uso-ia.md](declaracao-uso-ia.md) | Declaração de uso de IA (rascunho): o que foi feito por modelo e o que foi decidido pelo autor |
| [revisao/protocolo-revisao.md](revisao/protocolo-revisao.md) | Protocolo da revisão sistemática |
| [revisao/sintese.md](revisao/sintese.md) | Busca (OpenAlex), triagem PRISMA e síntese preliminar da revisão |
| [revisao/referencias.md](revisao/referencias.md) | Referências iniciais (ABNT, a conferir) |
