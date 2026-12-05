# Declaração de uso de inteligência artificial (rascunho)

> Rascunho v2, 2026-12-05 (inclui a estimação dos modelos e a redação dos resultados). A revisar com o orientador e ajustar ao modelo da instituição, se houver. Vale para o TCC, o artigo e o pré-registro. O princípio é que um leitor consiga saber, para cada parte do trabalho, o que foi feito por modelo de IA e o que foi decidido ou conferido pelo autor.

## Texto curto (para o artigo ou o TCC)

Este trabalho usou modelos de linguagem em duas funções. **Como método de pesquisa**, eles fizeram parte da medição: o mapeamento entre subclasses da CNAE e cursos do CNCT foi feito por um classificador que combina TF-IDF, *embeddings* (multilingual-e5-base) e dois modelos de linguagem (ERNIE 5.5 Flash e Nemotron 3 Ultra, via OpenRouter). A amostra de referência usada para avaliá-lo foi anotada por outro modelo (Claude Opus 5.5) e conferida às cegas, numa subamostra, por um terceiro (Claude Sonnet 5.5). Essas etapas, suas métricas e suas limitações estão descritas na seção de métodos e nas decisões registradas no repositório (ADR-0004 e ADR-0005). **Como assistente de trabalho**, um assistente de programação (Claude Code, modelo Claude Opus 5.5) foi usado para escrever código, buscar e triar a literatura, e redigir rascunhos da documentação e do texto. O autor definiu a pergunta, as hipóteses e o desenho, tomou as decisões metodológicas, revisou o código e os textos e é responsável por todo o conteúdo. Os modelos de efeito foram estimados uma única vez, depois do pré-registro no OSF, com código escrito e testado antes dele; o rascunho dos resultados e da discussão foi redigido com o assistente e revisado pelo autor. Nenhum resultado de efeito foi estimado antes do pré-registro, e nenhum dado pessoal foi enviado a serviços de IA: todos os dados usados são públicos e agregados.

## Detalhe por etapa

| Etapa | Uso de IA | Papel do autor | Onde está registrado |
|---|---|---|---|
| Pergunta, hipóteses e desenho | Discussão de alternativas com o assistente | Escolha da pergunta, das hipóteses e do desenho | `docs/preprojeto/`, `docs/spec/00` |
| Mapa CNAE → curso (classificador T) | ERNIE 5.5 Flash e Nemotron 3 Ultra classificam as 1.332 subclasses; regra de combinação fixada no conjunto de desenvolvimento antes do teste; segunda passada (ERNIE) dá os pesos multicurso | Aprovação do protocolo e das regras; avaliação única no teste | spec 02, ADR-0005, `docs/resultados/avaliacao-classificador-t.json` |
| Amostra de referência (300 subclasses) | Anotada por Claude Opus 5.5 sem ver as saídas do classificador; chamada de "referência LLM", não de gabarito humano | Decisão de usar referência LLM (ADR-0004), declarada como limitação | ADR-0004, `data/reference/gold_v1.csv` |
| Conferência da referência | 80 subclasses do teste anotadas às cegas por Claude Sonnet 5.5 (alfa 0,86 com a referência). Complemento, não validação humana | Validação humana da mesma subamostra: pendente (P12) | `docs/resultados/validacao-llm-independente.json` |
| Revisão sistemática | Buscas automatizadas (OpenAlex, EduCAPES, BDTD); triagem por título e resumo e síntese preliminar feitas por Claude Opus 5.5 | Conferência humana de uma amostra da triagem e leitura do texto completo: pendentes | `docs/revisao/sintese.md`, `triagem.csv` |
| Código (ingestão, índices, modelos, figuras, site) | Escrito com o assistente de programação | Especificação, revisão, testes (`pytest`) e decisões de modelagem | Histórico do git |
| Estimação dos modelos (após o OSF) | O assistente rodou `run_models.py` e diagnosticou a não convergência do logit; propôs a remoção de grupos com desfecho constante | Aprovação do desvio antes de ver resultados convergidos; registro em `desvios.md` | `reports/modelos/resultados.json`, `docs/pre-registro/desvios.md` |
| Resultados e discussão do artigo | Rascunho redigido pelo assistente a partir de `resultados.json` | Revisão da interpretação e aprovação final (pendente) | `paper/artigo.md` (seções 6, 7 e 9) |
| Texto (artigo, docs, pré-registro) | Rascunhos redigidos com o assistente | Revisão, reescrita e aprovação final | `paper/`, `docs/` |

## O que não foi feito por IA

- A decisão sobre hipóteses, modelos e critérios de inferência, congelada no pré-registro.
- A aprovação da interpretação dos resultados: o rascunho da discussão foi redigido com o assistente, mas a leitura final e as conclusões são do autor.
- A decisão sobre o único desvio do plano (separação no logit), tomada antes de qualquer resultado convergido.
- Nenhum dado foi inventado ou completado por modelo de linguagem: as variáveis vêm da PNP, da RAIS, do CNCT e do IBGE.

## Limitações declaradas

- As métricas do classificador medem concordância com uma referência anotada por LLM, não acurácia contra julgamento humano.
- A triagem da revisão por LLM pode ter erros de inclusão e exclusão até a conferência humana.
- Modelos de linguagem podem errar com confiança. A convergência do índice com a construção independente pela CBO (Spearman 0,65) e os testes de robustez R2 e R-conf servem de checagem.
- O mapa final está congelado no repositório (`data/reference/map_cnae_curso_v1.parquet`), então os índices podem ser refeitos sem chamar os modelos de novo. As respostas brutas dos LLMs ficam num cache local (`.cache/llm`), fora do git.

## A conferir

- Se a instituição exige um modelo próprio de declaração ou um campo no formulário de entrega.
- Se o orientador quer a declaração no corpo do texto (métodos), em nota ou em apêndice.
