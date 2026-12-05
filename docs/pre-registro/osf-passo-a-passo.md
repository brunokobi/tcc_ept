# Registro no OSF, passo a passo

> Leva uns 30 minutos. O texto de cada campo está em `osf-formulario.md`. A tela do OSF muda de vez em quando: se um botão tiver outro nome, siga pelo sentido do passo.

## Antes de começar
- Abra `docs/pre-registro/osf-formulario.md` no GitHub (https://github.com/brunokobi/tcc_ept/blob/main/docs/pre-registro/osf-formulario.md) para copiar os blocos.
- Confira que a tag `osf-v1` existe: https://github.com/brunokobi/tcc_ept/releases/tag/osf-v1 (ou em *Tags* no repositório). É o retrato do projeto no dia do registro.
- **Não rode nenhuma análise com os desfechos antes de enviar.** O valor do registro é a data anterior à análise.

## 1. Criar a conta
1. Entre em https://osf.io e clique em **Sign Up**. Pode usar o e-mail institucional ou o pessoal; o ORCID também serve para entrar.
2. Confirme o e-mail.
3. (Opcional) Em *Settings → Profile*, coloque "IFSul" como instituição.

## 2. Criar o projeto
1. Em **My Projects**, clique em **Create new project**.
2. Título: *Aderência territorial dos cursos técnicos da Rede Federal e evasão: presencial × EaD*.
3. Deixe o projeto **privado** por enquanto.
4. Na página do projeto, em *Add-ons* ou *Wiki*, cole o link do GitHub: https://github.com/brunokobi/tcc_ept.

## 3. Iniciar o registro
1. Dentro do projeto, clique em **Registrations** → **New registration**. Também é possível começar por https://osf.io/registries → **Add New**.
2. Escolha o modelo **Preregistration Template for Secondary Data Analysis**. Se não aparecer, use **OSF Preregistration**; a tabela no fim do `osf-formulario.md` diz qual bloco vai em cada campo.

## 4. Preencher
Copie cada bloco do `osf-formulario.md` para o campo de mesmo assunto:

| Parte do formulário | O que colar |
|---|---|
| Study information | Título, autores, perguntas de pesquisa, hipóteses |
| Data description | Conjuntos de dados, disponibilidade, identificadores (link da tag `osf-v1`), data de acesso, coleta, dicionários |
| Variables | Manipuladas (nenhuma), medidas, índices |
| Knowledge of data | Publicações anteriores e conhecimento prévio do autor |
| Analyses | Modelos, tamanho de efeito, poder, inferência, pressupostos, robustez, exploratório |
| Statement of integrity | Declaração de integridade |

Dicas:
- Fórmulas com símbolos (β, Λ, ×) podem ser coladas como estão. Se o campo estragar, escreva por extenso (beta1, Lambda, x).
- Tabelas em Markdown podem virar texto corrido; tudo bem, desde que os números estejam lá.
- Se houver campo de anexos, anexe o PDF do `plano-osf.md`: no GitHub, abra o arquivo e use *Imprimir → Salvar como PDF*.
- Contribuidores: só você. O orientador entra depois como colaborador do projeto. O registro em si não muda.

## 5. Embargo ou público
Na hora de enviar, o OSF pergunta se o registro fica público já ou em **embargo**, que é privado até uma data (no máximo 4 anos). A data do registro vale nos dois casos.

- **Embargo** (recomendado enquanto não há orientador): ninguém vê a página do OSF até a data escolhida. Você pode encerrar o embargo antes.
- **Público:** mais transparente, mas sem volta.

O repositório do GitHub já é público, então o plano em si já está visível lá. O embargo serve só para segurar a página do OSF até o orientador conhecer o projeto. Sugestão: embargo de 12 meses, encerrado quando o artigo estiver pronto.

## 6. Enviar
1. Revise e clique em **Register**. Se o OSF pedir aprovação de contribuidores, você é o único, então aprove.
2. Pode levar até 48 horas para o registro ficar ativo.
3. Copie o link do registro: algo como `https://osf.io/abcde`, ou o DOI do tipo `10.17605/OSF.IO/ABCDE`.

## 7. Depois do registro
1. Mande o link para o Claude, ou cole você mesmo em `Link OSF:` no fim de `docs/pre-registro/plano-osf.md`.
2. Com o link preenchido, o `scripts/run_models.py` destrava e os modelos rodam com os dados reais.
3. Quando o orientador for designado, adicione-o como colaborador do projeto e mostre o registro. Mudanças que ele pedir:
   - antes de rodar os modelos: novo registro (v2) explicando a mudança;
   - depois: entram como desvio em `desvios.md` ou como análise exploratória.
