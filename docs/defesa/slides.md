---
marp: true
paginate: true
title: Aderência territorial e evasão na Rede Federal
---

<!-- Slides em Markdown (Marp). Para exportar: extensão "Marp for VS Code" ou `npx @marp-team/marp-cli docs/defesa/slides.md --pptx`. -->

# Aderência territorial e evasão nos cursos técnicos da Rede Federal

Presencial × EaD · evidência nacional com pré-registro

Bruno Kobi · Especialização em EaD na EPT · IFSul · 2026

---

## O problema

- A Lei 11.892/2008 manda orientar a oferta para os **arranjos produtivos locais**
- Não há medida nacional dessa aderência, só estudos de caso
- A evasão nos ciclos técnicos fica em torno de **44%**
- **A aderência ao território retém o estudante? Ou o mercado aquecido o puxa para fora?**

---

## Dois mecanismos, três hipóteses

| | Mecanismo | Previsão |
|---|---|---|
| **H1a** | Pertencimento: o curso faz sentido no lugar | Mais aderência estrutural (Q) → menos evasão |
| **H1b** | Custo de oportunidade | Choque de emprego no setor (S) → mais evasão, sobretudo no subsequente |
| **H2** | Modalidade | O efeito de Q é mais fraco na EaD |

O **nível** da aderência e a **variação** de curto prazo são separados pelo desenho.

---

## Dados

- **PNP** 2018–2023: 22.316 ciclos técnicos (1.855 EaD)
- **RAIS** 2012–2025: emprego por região imediata × subclasse CNAE
- **CNCT** 4ª ed. e IBGE
- Todos públicos e agregados, sem dados pessoais

---

## Medida: mapa CNAE → curso com modelos de linguagem

![h:360](../../reports/figures/fig1_classificador.png)

Macro-F1 de **0,83** no teste, contra 0,46 do TF-IDF. Concorda com a construção pela CBO (Spearman **0,65**).

---

## O índice Q no território

![h:420](../../reports/figures/fig3_mapa_q.png)

---

## Desenho e pré-registro

- **H1a/H2:** logit fracionário, efeitos fixos de campus × ano e curso × ano
- **H1b:** 2SLS com instrumento Bartik (F = 47)
- **H2:** bootstrap selvagem por cluster e randomização
- **Registrado no OSF antes de estimar:** osf.io/q4fdk (05/12/2026)
- Código congelado; um desvio documentado (separação no logit)

---

## Resultados

![h:330](../../reports/figures/fig9_resultados.png)

Efeito de 1 desvio-padrão, em p.p., com IC 95%. Ponto cheio: o intervalo exclui zero.

---

## H1a: o território estrutural não explica a evasão

- Presencial: **−0,16 p.p.** [−0,70; 0,38]
- O intervalo **exclui** o efeito mínimo detectável (1,3 p.p.): o nulo é informativo
- 8 variantes de robustez e 3 placebos confirmam
- H2: não há diferença detectável na EaD (p = 0,72), mas o poder é limitado

---

## H1b: o mercado puxa o aluno do subsequente

- **Subsequente:** +1 dp de crescimento do emprego no setor → **+9,8 p.p. de evasão** e **−8,6 p.p. de conclusão**
- Integrado e concomitante: sem efeito na evasão; a conclusão **sobe** (+6,5 p.p.), o contrário do previsto
- Cautela: 25% da identificação vem da construção de edifícios

---

## O que isso significa

- Alinhar a oferta ao território **não é, por si, política de permanência**
- No subsequente, o risco está na **conjuntura**: quando o setor contrata, o estudante sai
- Respostas possíveis: horários compatíveis com o trabalho, auxílio, certificação intermediária
- A EaD continua em aberto: faltam a localização do estudante e poder estatístico

---

## Limitações e próximos passos

- Referência do classificador anotada por IA: a validação humana está pendente, com planilha pronta
- RAIS só cobre o emprego formal
- Concentração do instrumento Bartik
- Triagem da revisão por IA: a conferência humana está pendente, com planilha pronta

**Material:** github.com/brunokobi/tcc_ept · tccept.brunokobi.tech
