# Resumo do projeto para o orientador

**Bruno Kobi** (IFSul; ORCID [0009-0009-1957-8690](https://orcid.org/0009-0009-1957-8690)) · Especialização em EaD na EPT · dezembro de 2026

## Pergunta
A Lei 11.892/2008 manda os Institutos Federais orientarem a oferta para os arranjos produtivos locais. **Cursos técnicos ofertados onde o emprego ligado a eles é concentrado têm menos evasão? E o mercado de trabalho aquecido puxa o estudante para fora da escola?** A resposta muda na EaD?

## Dados (todos públicos e agregados)
- **PNP**, microdados de eficiência acadêmica, edições 2018–2023: 22.316 ciclos de cursos técnicos iniciados em 2011–2022, sendo 1.855 EaD.
- **RAIS** 2012–2025 por região imediata × subclasse CNAE.
- **Mapa CNAE → curso do CNCT**, feito por modelos de linguagem: macro-F1 de 0,83 no teste, contra 0,46 de uma linha de base. O índice resultante concorda com uma construção independente pelas ocupações da CBO (Spearman 0,65).

## Desenho
- **H1a (pertencimento):** aderência estrutural Q (quociente locacional) → menos evasão. Logit fracionário com efeitos fixos de campus × ano e curso × ano.
- **H1b (custo de oportunidade):** choque de emprego S no setor durante o ciclo → mais evasão, mais forte nos subsequentes. 2SLS com instrumento Bartik.
- **H2 (modalidade):** a associação de Q é mais fraca na EaD. Testada por bootstrap selvagem e randomização.
- **Pré-registro no OSF** antes de qualquer estimação: <https://osf.io/q4fdk> (05/12/2026, em embargo até 05/12/2027). O código foi congelado na tag `osf-v1`. Houve um desvio, documentado: a remoção de grupos com evasão constante no logit.

## Resultados (efeito de 1 desvio-padrão, em pontos percentuais; evasão média de 44%)

| | Evasão | Conclusão |
|---|---|---|
| H1a · Q no presencial | −0,16 [−0,70; 0,38] | +0,35 [−0,27; 0,97] |
| H2 · Q na EaD | +0,50 [−2,3; 3,3] | −0,33 [−2,7; 2,0] |
| H1b · S nos integrados e concomitantes | +0,2 [−1,7; 2,1] | **+6,5** [4,3; 8,8] |
| H1b · S nos subsequentes | **+9,8** [5,1; 14,4] | **−8,6** [−12,3; −4,9] |

- **O território estrutural não explica a evasão.** O nulo é informativo: o intervalo exclui o efeito mínimo detectável (1,3 p.p.), e a robustez (8 variantes) e os placebos confirmam.
- **O mercado aquecido puxa o aluno do subsequente**, como prevê o custo de oportunidade. Nos integrados e concomitantes, o choque *aumenta* a conclusão, o contrário do previsto.
- **EaD:** não há diferença detectável, mas o estudo só tinha poder para diferenças grandes.
- **Cautela:** 25% da identificação do Bartik vem da construção de edifícios, e a estimativa no nível dos choques é menor.

## Onde preciso de orientação
1. A interpretação do sinal contrário na conclusão (seção 7 do artigo) e o tom das implicações para a política.
2. A validação humana do mapa CNAE → curso: há uma planilha pronta com 80 subclasses, umas 2 h de trabalho. Um segundo anotador fortaleceria a contribuição metodológica.
3. O template do artigo do IFSul e o escopo do produto técnico.
4. A conferência humana da triagem da revisão sistemática: há uma planilha pronta com 100 registros.

**Material:** repositório <https://github.com/brunokobi/tcc_ept> · resultados interativos <https://tccept.brunokobi.tech> · artigo em `paper/artigo.md` · uso de IA declarado em `docs/declaracao-uso-ia.md`.
