---
name: aulas
description: Use quando pedirem uma aula da Clinic Cursos em PowerPoint a partir de conteúdo, a adaptação de um deck ou slide ao design system, ou um slide avulso ou corrigido.
---

# Aulas Clinic Cursos: design system de apresentações

Transforma qualquer material (texto solto, artigo, apostila, dump de ideias) numa aula pronta em **PowerPoint (.pptx)** na identidade da **Clinic Cursos**. Os templates são usados por vários professores da escola: **nunca coloque nome de professor nem registro profissional** nos slides, a não ser que peçam.

Esta skill é **independente da julie-bae-social**. Não use DM Serif, linho nem outra identidade pessoal aqui.

Público: profissionais da estética em formação (biomédicos, dentistas, enfermeiros). Linguagem técnica, didática e direta.

## Estilos

### Modelo mestre

O modelo mestre v1 é permanente. Todos os slides seguem o modelo do estilo escolhido, inclusive o conteúdo copiado por `preservado`. No estilo `ousado`, siga a fonte, a paleta, os fundos e as composições do modelo mestre v1. Se o conteúdo não couber, ajuste o roteiro ou divida o conteúdo em mais slides.

Só o Alify pode abrir uma nova versão explícita do modelo. Para o modelo v2, crie arquivos novos ao lado dos arquivos da v1 e mantenha a v1 intacta e disponível.

### Escolha do estilo

Declare `estilo` no roteiro. Para roteiros antigos sem esse campo, a ferramenta usa `padrao`. Um pedido para "refazer no design system novo" usa `ousado`. Se a pessoa pedir explicitamente o estilo padrão, use `padrao`.

- **`padrao`**: formato 16:9, tipografia Montserrat, tarja escura ou cabeçalho editorial e a identidade descrita abaixo. Sem transição Morph nem animações de entrada.
- **`ousado`**: modelo mestre v1. Alterna fundos noite `#1C1212`, creme `#FAF6F4` e vinho `#9C4C48`, com Montserrat em títulos grandes, fotos sangradas e o arco do logo. Os slides têm transição Morph, animação de entrada e elementos nomeados como `!!fundo` e `!!logo`.

## Identidade do estilo padrão

- **Cores do logo:** vinho `#9C4C48` (principal), rosé `#B68B85` (apoio), cinza `#6E6F73` (texto secundário). Apoio: vinho escuro `#6E2F2C`, rosé claro `#F4ECEA` (caixas de destaque), texto `#404040`, preto `#141211`.
- **Verde `#6AA84F`:** só no selo "Conheça nosso curso…" (herdado do template).
- **Vermelho `#D32F2F`:** só em intercorrências e alertas.
- **Sem azul-petróleo, amarelo ou outras cores fora da paleta.**
- **Fonte:** Montserrat em tudo; Montserrat ExtraBold nos títulos. Títulos de tarja em CAIXA ALTA. Destaques no corpo em **negrito vinho**.
- **Formato:** 16:9 (10 × 5,625 pol).
- **Tarja escura de título** (recorte da foto do template) com fio vinho embaixo e logo branco à direita. É o cabeçalho padrão dos slides de conteúdo.
- **Cabeçalho editorial** (variação refinada, vinda dos slides novos do HOF): fundo branco, título vinho, grade de pontinhos à esquerda e fio vinho fino. Usado em texto + imagem, artigo e caso clínico, para dar respiro.
- **Capa, módulo e encerramento:** foto escura do template com logo branco.
- **Grafismos do logo:**
  - arco do "C" (anel parcial vinho ou rosé) nas capas, na frase de impacto e no encerramento;
  - colchete do logo emoldurando a conclusão de artigos;
  - grade de pontinhos (o "DNA") como marcador de título e KPI.
- Rodapé discreto só com o nome do curso, **sem número de página** (exceto em capa, módulo, frase, parcerias e encerramento). Capa **sem data nem turma**; o subtítulo é só "Módulo N".

## Repertório de slides (campo `tipo`)

| tipo | quando usar | campos |
|---|---|---|
| `capa` | abertura da aula | titulo, curso, subtitulo (só "Módulo N") |
| `modulo` | divisória entre módulos | numero, titulo, descricao, selo |
| `sumario` | tópicos / conteúdo programático | titulo, info (horários), itens[], destaque (índice) |
| `texto_imagem` | conceito com 2–4 pontos + imagem clínica | kicker, titulo, topicos[] (str ou {titulo, texto}), imagem, legenda, lado (direita/esquerda), destaque. No estilo ousado, foto usa `imagem_modo: "sangrar"` (padrão), enquanto diagrama, print e infográfico usam `imagem_modo: "conter"`. |
| `anatomia` | imagem anatômica grande com marcações | titulo, imagem, legenda, marcacoes[{nome, x, y, desc}] (x,y de 0 a 1 sobre a imagem), nota |
| `passo_a_passo` | técnica em etapas | titulo, passos[{titulo, texto}], imagem (opcional → layout vertical), dica |
| `antes_depois` | resultado comparativo | titulo, antes, depois, rotulo_antes, rotulo_depois, legenda (produto · técnica · tempo) |
| `artigo` | print de artigo com conclusão em destaque | titulo, kicker, imagem (print), conclusao, comentario ("Na prática clínica"), referencia |
| `grafico` | dados de estudo, evolução, proporções | titulo, tipo_grafico (coluna/barra/linha/pizza), categorias[], series[{nome, valores[]}], destaque{valor, texto}, fonte |
| `tabela` | comparativo (ex.: tipos de fios) | titulo, colunas[], linhas[[...]], destacar_coluna, nota |
| `caso_clinico` | caso real com dados e fotos | titulo, kicker, paciente{sexo, idade, queixa}, avaliacao, plano, resultado, imagens[] (até 3), legenda |
| `alerta` | intercorrências / riscos | titulo, intercorrencia, sinais[], conduta[], urgente |
| `frase` | pausa, frase de impacto | frase, autor, fundo (vinho/foto/claro) |
| `referencias` | bibliografia | titulo, refs[] (Vancouver) |
| `custos` | composição do preço (6 blocos de custo) | titulo, kicker, custos[{titulo, exemplos}] (até 6), formula |
| `precificacao` | tabela de lucratividade editável | titulo, kicker, estrategias[{nome, texto}], procedimentos[{nome, estrategia (Upsell/Downsell/Cross-sell), produto, preco, custo_fixo, insumos}], rotulos, taxa_pct (3), imposto_pct (8), nota |
| `parceria` | parceria comercial (Galderma, Ilikia…) | parceiro, kicker, titulo, destaque_titulo, texto, beneficios[], validade, logo, qr, contato[], qr_legenda |
| `continue_evolucao` | vitrine ClinicPlus · Residência · Pós · MBA | cards[{titulo, texto, icone, qr, selo}], frase1, frase2 |
| `encerramento` | contato e próximos passos | titulo, mensagem, contatos[], qr (imagem ou null para espaço reservado), qr_legenda, selo |

Todo slide aceita `notas` (vai para as notas do apresentador). Nos campos com marcação de texto, `**trecho**` aplica negrito quando os delimitadores abrem e fecham um trecho na mesma string. Um `**` sem par aparece literalmente. Para forçar a exibição dos dois asteriscos, use `\*\*` no texto (no JSON, escreva `"\\*\\*"`).

Nos dois estilos, o gerador usa espaços não separáveis entre números e suas unidades, entre símbolos de aproximação ou comparação e seus valores e nos espaços ao redor do hífen em faixas numéricas. Escreva as medidas com os espaços e hífens habituais.

## Campos no estilo ousado

Use [o roteiro de exemplo](references/exemplo_ousado.json) como ponto de partida. Na raiz, declare `estilo` como `"ousado"` e forneça `slides`, uma lista de objetos. O `titulo` da raiz é opcional e identifica a aula no arquivo de prompts. O booleano opcional `avulso` impede as inserções automáticas quando vale `true`. Em aulas completas, os booleanos opcionais `precificacao` e `parcerias` controlam essas inserções e valem `true` por padrão.

Cada slide precisa de `tipo`. Todos aceitam `notas`, texto opcional para o apresentador. Os campos da tabela são opcionais para o gerador, salvo os indicados como obrigatórios. Use texto simples quando o formato não estiver indicado. As quantidades e linhas são recomendações de espaço. Na produção, mantenha cerca de 40 palavras em slides de conteúdo e confira a prévia.

| Tipo | Campos e formato | Limite prático | Sem imagem fornecida |
|---|---|---|---|
| `capa` | `curso`, `titulo`, `titulo_secundario`, `subtitulo` (só "Módulo N"). | Uma linha para cada campo. | Foto de fundo da casa, sem quadro. |
| `sumario` | `titulo` (padrão "Conteúdo programático"), `itens` (lista de textos com numeração automática), `resumo`, `info` (texto com quebras de linha, aceita `**negrito**`). | Até 12 itens curtos em duas colunas. Use menos itens na coluna quando houver várias linhas por item. Resumo de até duas linhas e até três linhas de horários. | Sem quadro. |
| `modulo` | `numero` (opcional na aula completa, inteira ou texto numérico exibido com pelo menos dois dígitos; o gerador numera pela posição; obrigatório no slide avulso), `titulo`, `descricao`, `selo`. | Dois dígitos e uma linha por campo de texto. | Sem quadro. |
| `frase` | `frase`, `autor`, `selos` (lista de rótulos). | Frase de até quatro linhas, autor em uma linha e até três selos curtos lado a lado. | Sem quadro. |
| `pilares` | Campos de imagem abaixo. `kicker` (rótulo acima do título), `titulo`, `destaque_titulo` (trecho exato do título), `info` (sobre a base da imagem, aceita `**negrito**`), `pilares` (lista de objetos com `titulo` e `texto`), `selo` (chamada opcional no rodapé), `referencia`. | Até três pilares curtos. Com painel, cada item cresce com o texto e a faixa de `info` cresce para acomodar mais linhas. Use até duas linhas para o título do slide e uma para cada um dos campos `selo` e `referencia`. | Quadro à esquerda com `prompt_imagem`. Sem os dois campos, texto em largura inteira. |
| `texto_imagem` | Campos de imagem abaixo. `kicker`, `titulo`, `destaque_titulo` (trecho exato do título), `seta` (booleano, exibida ao lado do painel), `texto`, `topicos` (lista de textos ou objetos com `titulo` e `texto`), `destaque` (texto final), `referencia` (nota bibliográfica opcional de uma linha no rodapé), `imagem_modo` (`"sangrar"` usa a faixa lateral do modelo por padrão, `"conter"` centraliza a imagem inteira sem corte). | Em `"conter"` sem corpo, o kicker fica acima do título, na posição do slide 8 do modelo mestre v1. Use um título de uma linha. A fonte reduz até 18 pt e o `conferir` sinaliza títulos que excedem o espaço nesse tamanho. A imagem usa a maior escala proporcional na área logo abaixo do título, até a margem inferior. Com corpo, o título tem até duas linhas, a coluna usa a menor largura que comporta o texto entre 20% e 40% da largura útil, e a imagem ocupa a área restante. Prefira de dois a quatro tópicos curtos e conte o texto inicial e o destaque no orçamento de 40 palavras. | Com `prompt_imagem`, o quadro segue a área reservada à imagem em cada modo. Sem `imagem` nem `prompt_imagem`, texto em largura inteira. |
| `passo_a_passo` | Campos de imagem abaixo. `kicker`, `titulo`, `destaque_titulo` (trecho exato do título), `passos` (lista de objetos com `titulo` e `texto`), `dica`. | Até cinco passos curtos. Título e texto de cada passo podem ocupar várias linhas conforme o espaço disponível. Com painel, o título do slide ocupa até duas linhas e a lista começa abaixo dele. Sem painel, use título de uma linha. Dica de uma linha. | Quadro à direita com `prompt_imagem`. Sem os dois campos, lista em largura inteira. |
| `numero` | `kicker`, `valor` (número ou texto, pode incluir unidade), `legenda` (abaixo do valor), `texto`. | Prefira valores curtos. O gerador reduz a fonte conforme a contagem de caracteres e a largura disponível dentro do arco. Use uma linha para a legenda e até duas para o texto. | Sem quadro. |
| `duas_colunas` | `titulo`, `colunas` (lista de objetos com `titulo` e `itens`, uma lista de textos), `nota`. | Até duas colunas com até cinco itens curtos em cada uma. Títulos de coluna e itens com várias linhas consomem mais espaço da coluna. Nota de uma linha. | Sem quadro. |
| `anatomia` | Campos de imagem abaixo. `kicker`, `titulo`, `marcacoes` (lista de objetos com `nome` e `desc`), `passos` (lista de textos que substitui a lista de descrições quando preenchida), `indicador` (objeto com `valor`, número ou texto, e `texto`), `nota`. Os nomes aparecem juntos acima da lista numerada. | Até cinco descrições ou passos curtos, de uma linha cada com indicador. Nomes juntos em uma linha, valor de até três caracteres para manter a fonte grande e nota de uma linha. | Painel obrigatório. Sem `imagem`, forneça `prompt_imagem` para o quadro à esquerda. |
| `comparativo` | Campos de imagem abaixo. `titulo`, `destaque_titulo` (trecho exato do título), `colunas` (lista de objetos com `titulo` e `itens`, uma lista de textos que aceitam `**negrito**`), `nota` (faixa de atenção), `imagem_modo` (`"sangrar"` preenche a faixa superior e pode recortar a imagem, `"conter"` centraliza a imagem inteira na faixa). O padrão é `"sangrar"`. | Até duas colunas com quatro itens curtos em cada uma. Itens com várias linhas ocupam mais espaço. Título do slide, títulos das colunas e nota de uma linha. | Painel obrigatório. Sem `imagem`, forneça `prompt_imagem` para o quadro na faixa superior. |
| `alerta` | Campos de imagem abaixo. `intercorrencia` (rótulo acima do título), `titulo`, `itens` (lista de objetos com `titulo` e `texto`), `sinais` e `conduta` (listas de textos usadas quando `itens` está vazio ou ausente), `urgente`. | Até três blocos curtos. Título e texto de cada bloco podem ocupar várias linhas conforme o espaço disponível. Forneça sinais e conduta em dois blocos ou nas listas equivalentes. Use uma linha para `urgente`. | Quadro à direita com `prompt_imagem`. Sem os dois campos, texto em largura inteira. |
| `numeros` | `kicker`, `titulo`, `destaque_titulo` (trecho exato do título), `itens` (lista de objetos com `valor`, número ou texto, e `texto`), `nota`. | Até três indicadores na mesma linha, valores de até cinco caracteres e textos de até duas linhas. Nota de uma linha. | Sem quadro. |
| `encerramento` | `titulo`, `mensagem`, `contatos` (lista de textos, um por linha), `qr` (caminho da imagem), `qr_legenda` (só com `qr` preenchido, padrão "Material de apoio"), `selo`. | Título de uma linha, mensagem de até duas e até três contatos. Legenda e selo de uma linha cada. | Foto de fundo da casa. Sem `qr` ou com `null`, nada é reservado para o QR. Caminho inválido gera um espaço com o rótulo "QR code". |
| `preservado` | `deck` (caminho de um PowerPoint existente) e `slide` (inteiro a partir de 1, dentro do deck) são obrigatórios. `titulo` e `kicker` compõem o cabeçalho. | Até duas linhas de título e uma de kicker. A composição original é redimensionada para caber sob o cabeçalho, sem copiar o título identificado nem as decorações reconhecidas. | Sem quadro. Usa as imagens presentes nas formas copiadas. Texto e marcador de lista só mantêm uma cor fora da paleta se ela corresponder à de uma marcação sem texto no mesmo slide (seta, linha ou desenho de até 2% da área do slide), com ajuste de contraste quando necessário. |

Se o texto de um slide `preservado` continuar sem caber após as tentativas de ajuste, o gerador termina os demais slides e grava um rascunho editável com “revisar” no nome, na pasta de saída. O arquivo solicitado fica intacto. O comando indica quais slides precisam de revisão e termina com código 1. Divida o conteúdo entre parágrafos no roteiro e gere a aula novamente. Não entregue o rascunho como versão final.

Em `preservado`, os preenchimentos e contornos sólidos de formas com texto ou com área superior a 2% do slide final adotam o tom mais próximo do estilo em luminância e saturação. A regra inclui as células quando a tabela atende a esse critério. Tons claros vão para o creme, médios para o rosé e escuros para noite, preto ou vinho. O texto editável usa Montserrat com contraste de pelo menos 4,5:1 sobre fundo sólido conhecido. Imagens, formas sem texto de até 2% do slide, setas, linhas desenhadas e formas sem texto sobre imagens mantêm suas cores para preservar o significado clínico das marcações.

Em `sumario`, `duas_colunas`, `comparativo` e nas variantes com painel de `pilares`, `passo_a_passo` e `alerta`, as caixas crescem conforme a estimativa de linhas e deslocam os itens seguintes. Se a lista exceder a área útil, o gerador reduz a fonte do corpo em passos de até 1 pt até o piso de 8 pt. Os tamanhos iniciais dos itens de `duas_colunas`, `comparativo` e `pilares` com painel são os do modelo, de 11, 9,5 e 9,5 pt, respectivamente. Se ainda faltar espaço no piso, o texto excedente permanece editável fora do slide e o `conferir` reprova. Reduza o texto ou divida o conteúdo entre slides.

Os campos de imagem são `imagem` (caminho de arquivo), `prompt_imagem` (uma ou duas frases sobre a cena), `legenda` (texto de reserva para arquivo de imagem ausente), `alerta_imagem` (aviso curto de validação) e `estilo_imagem` (`"foto"` para fotografia, `true` ou omitido para ilustração da casa, `false` para omitir o texto de estilo). O caminho de `imagem`, `qr` ou `deck` pode ser absoluto ou relativo à pasta do roteiro.

Em `pilares`, `passo_a_passo`, `alerta` e `texto_imagem`, omita `imagem` e `prompt_imagem` para usar toda a largura útil com texto. Ao refazer um slide que era só texto, mantenha os dois campos ausentes. Para reservar espaço para uma imagem nova, forneça `prompt_imagem`. Em `comparativo` e `anatomia`, forneça pelo menos um dos dois campos.

No layout `pilares`, a foto preenche todo o painel com recorte centralizado e mantém a proporção. O recorte desconsidera faixas quase brancas no topo e na base quando ambas já vêm no arquivo.

Se o caminho de `imagem` aponta para um arquivo que não existe, o quadro usa o primeiro texto disponível entre `prompt_imagem`, `legenda` e `titulo`, ou "Imagem do slide". O quadro também gera registro nas notas e no arquivo de prompts. Para `preservado`, mantenha `deck` e `slide` do rascunho de `extrair` com acesso ao PowerPoint original. O exemplo é autônomo e omite esse tipo.

No exemplo, `passo_a_passo` usa título de duas linhas e quadro de prompt. `comparativo` usa `"conter"` e inclui um item de várias linhas. Em `anatomia`, `passos` está vazio para mostrar as descrições das marcações. Em `alerta`, `itens` está vazio para mostrar as listas de sinais e conduta.

Sem painel, `pilares`, `passo_a_passo`, `alerta` e `texto_imagem` usam o maior tamanho de corpo que cabe na área útil estimada, entre 8 e 18 pt, em passos de 1 pt. Cinco itens curtos de uma linha ficam com pelo menos 14 pt. Os títulos dos itens usam 120% do tamanho do corpo, e o espaçamento acompanha a fonte. Em `texto_imagem` sem painel, o título do slide tem até duas linhas e usa de 18 a 40 pt. Com painel, o título começa em 46 pt no modo `"sangrar"` e em 36 pt no modo `"conter"`, com mínimo de 18 pt. O corpo usa de 8 a 11 pt. Se o título ou o corpo ainda exceder o espaço no piso, o texto inteiro segue para o `conferir`.

Os tipos `tabela`, `grafico`, `antes_depois`, `artigo`, `caso_clinico` e `referencias` usam a moldura de conteúdo claro do modelo mestre v1 com Morph. O cabeçalho aceita `kicker` e destaca em vinho os trechos do `titulo` entre `**`. Os tipos `custos`, `precificacao`, `parceria` e `continue_evolucao` seguem os layouts aprovados pela Julie com Morph. Todos aceitam os campos da tabela do repertório. `tabela`, `grafico`, `referencias`, `custos` e `precificacao` ficam sem quadro. `antes_depois`, `artigo` e `caso_clinico` reservam espaços rotulados para as imagens ausentes. `parceria` e `continue_evolucao` reservam espaço rotulado para QR ausente. Esses espaços não são quadros de prompt.

## Escolha a entrada

1. **Aula do zero com conteúdo.** Leia os materiais e monte o roteiro JSON seguindo a seção abaixo. Rode `gerar`.
2. **Deck ou slide de referência.** Rode `extrair` no PowerPoint recebido. Use `--slides` para selecionar números ou intervalos. A ferramenta grava `roteiro-rascunho.json` e a pasta `img/`. As imagens PNG e JPEG saem com o recorte do slide original e recebem `"recortada": true` no rascunho quando o recorte é aplicado. No rascunho, cada item de `imagens` traz `caminho` e `decorativa`. Use a lista diretamente nos tipos que recebem `imagens`, como `caso_clinico`, nos dois estilos. O gerador aceita também caminhos em texto, resolve caminhos relativos à pasta do roteiro e ignora itens com `"decorativa": true`.
   - Confira a ordem e a integridade dos textos e declare o estilo.
   - Escolha primeiro um tipo nativo do modelo. O `extrair` sugere `preservado` quando encontra no conteúdo a copiar uma marcação desenhada sobre imagem (inclusive ilustração anatômica), uma tabela ou pelo menos três imagens de conteúdo. Para uma ou duas imagens sem marcação ou tabela, use `texto_imagem` com `imagem_modo` ou outro tipo nativo adequado.
   - Rode `gerar` com o roteiro ajustado. O rascunho vem com `"avulso": true` para conservar a seleção sem inserções automáticas.
3. **Slide avulso ou pontual a corrigir.** Monte um roteiro só com os slides pedidos e use `"avulso": true`. Informe no roteiro o `numero` de cada módulo avulso. Para correção, parta do roteiro da versão a corrigir ou use `extrair` com a seleção do slide. Se a pessoa pediu o deck inteiro corrigido, mantenha os demais slides no roteiro e gere o deck completo.

`"avulso": true` funciona nos dois estilos e gera só os slides declarados. Inclua capa, encerramento, precificação ou parcerias no roteiro apenas se fizerem parte da seleção pedida.

## Modos da frente Slides

- **Produção:** crie uma aula do zero a partir do material. A estrutura e a densidade de cerca de 40 palavras por slide de conteúdo descritas nesta skill valem neste modo.
- **Refatoração ou verificação de deck enviado:** preserve o conteúdo integralmente, sem reduzir, cortar, alterar, reordenar nem desviar o sentido. Se não couber, divida em mais slides do modelo, sempre entre parágrafos e nunca no meio de um parágrafo, pois `conferir --origem` procura cada parágrafo inteiro em um slide. A checagem não detecta a troca de ordem entre parágrafos no mesmo slide; o revisor confere a ordem pela prévia. Na refatoração, rode `conferir` com `--origem <deck enviado>` e só entregue com 100% de fidelidade de conteúdo. Na verificação sem refazer, confira o deck enviado e devolva o placar do modelo, seus gaps e a fidelidade de conteúdo.
- Na refatoração, `conferir --origem` também compara as imagens de conteúdo. Ícones com menos de 2% da área do slide são ignorados; a ausência de uma imagem que cubra 90% ou mais gera aviso. Imagem só pode ser omitida por decisão do Editor-Chefe, registrada na ficha e informada como `--imagens-omitidas slide:índice`; o índice é o mesmo do arquivo correspondente em `img/` criado por `extrair`. Isso inclui imagens que contêm texto transcrito no roteiro, como uma referência. Confira no relatório as imagens mantidas e omitidas. Ele também informa `pending_images`, os quadros de prompt de imagem ainda pendentes, por slide e no total, para constarem na entrega.
- **Ajuste pontual:** mude somente o campo pedido. Parta do roteiro da versão anterior, rode `conferir` com `--origem <versão anterior>` e explique cada divergência como consequência da mudança pedida.

Em qualquer modo, só entregue quando `model_score.min` for 100. Abaixo de 100, complete pelo roteiro o que falta no modelo e gere novamente. Nunca mude o modelo para fechar o placar.

## Como transformar o material em aula

1. **Leia tudo** e identifique o tema, os módulos naturais (introdução, anatomia, materiais, mecanismo, indicações, planejamento, técnica, pós, intercorrências, resultados…) e o que for dado, técnica, caso, alerta ou referência.
2. **Estrutura padrão:** capa → sumário → para cada módulo: `modulo` + slides de conteúdo → frase de impacto (opcional, no máximo 1 ou 2 por aula) → referências → **Como compor seu preço → Precificação → Galderma → Ilikia → Continue sua evolução** → encerramento.
   - Nos dois estilos, `gerar` valida o esqueleto antes de criar uma aula completa e aponta cada violação por slide, inclusive uso de `preservado` fora dos critérios acima. Na aula completa, o gerador numera os módulos pela ordem em que aparecem (01, 02, 03...) e avisa se substituir um `numero` declarado. Use `"avulso": true` para gerar uma seleção sem essa validação.
   - **O esqueleto inclui precificação por padrão.** O layout é fixo e os valores mudam por curso. Preencha `procedimentos` com os procedimentos do curso. Ao declarar `precificacao` no roteiro, declare `custos` logo antes. O gerador exige o par quando a aula inclui precificação. O gerador calcula custo financeiro, imposto e lucro (preço − produto − custo fixo − insumos − taxa% − imposto%). Sem valores no material, os slides entram com "R$" e um traço no lugar do valor; nunca invente preços.
   - **Rótulos da tabela.** Para manter o texto original das linhas, inclusive os parênteses, inclua no slide de `precificacao` o objeto opcional `"rotulos": {"produto": "Material (por unidade)", "lucro": "Lucro (líquido)"}`. Use textos não vazios nas chaves `produto`, `custo_fixo`, `insumos`, `taxa`, `imposto`, `preco` e `lucro`. As linhas omitidas mantêm os rótulos padrão. Os rótulos alteram somente o texto da primeira coluna. Confira se eventuais percentuais escritos correspondem a `taxa_pct` e `imposto_pct`.
   - Inclua os 3 slides de parceria em aulas completas, salvo pedido explícito para omiti-los. O gerador já os insere sozinho antes do encerramento, com o conteúdo padrão e os QR codes oficiais.
   - Para personalizar uma parceria nesta aula, declare os slides de parceria e de continuação no roteiro com os dados e recursos aprovados.
3. **Escolha o tipo pelo conteúdo, não pelo hábito:**
   - números ou evolução no tempo → `grafico`;
   - comparação de 2 ou mais opções em vários critérios → `tabela`;
   - sequência de ações → `passo_a_passo`. No estilo padrão, até 5 passos ficam na horizontal. Com mais passos ou com foto, ficam na vertical. No ousado, a lista fica à esquerda quando há painel de imagem;
   - estrutura anatômica ou zonas de risco → `anatomia`;
   - estudo citado → `artigo`, com a conclusão em 1 ou 2 frases e "na prática clínica". Slide de evidência só usa referência verificável (estudo enviado pelo professor ou fonte conferida); sem fonte verificável, `[confirmar]`. Numa aula de projeto com o Editor Científico, as referências dele são a fonte preferida;
   - complicação → `alerta`, sempre com sinais e conduta;
   - conceito → `texto_imagem`.
   Evite mais de 2 slides seguidos do mesmo tipo.
4. **Densidade na produção:** slide é apoio de aula. No máximo cerca de 40 palavras por slide de conteúdo, tópicos curtos, um conceito por slide. O detalhe vai para `notas`.
5. **Precisão técnica:** não invente dados, doses, calibres ou referências. Se o material não trouxer um número, deixe genérico ou marque `[confirmar]`. Prefira citar estudos que o professor enviou. Se precisar complementar evidência, busque no PubMed (se conectado) e cite.
6. **Imagens:** use os arquivos enviados (caminho em `imagem`, `antes`, `depois`, `imagens`). Sem imagem, siga a seção "Direção de imagens": prompt para ilustrações, descrição da foto para casos reais.
7. Monte o JSON do roteiro e siga a seção "Execução". Faça as correções no roteiro e gere uma nova versão.


## Direção e geração de imagens

Você atua como diretor de arte. Para cada espaço de imagem, decida o que ilustra melhor aquele conteúdo e, quando o professor não mandar a imagem, escreva o prompt em `prompt_imagem`.

- **Como usar:** preencha `prompt_imagem` com a descrição da cena nos tipos com painel de imagem. Para o estilo ousado, consulte a tabela "Campos no estilo ousado".
  - `estilo_imagem: "foto"` serve para retratos e cenas realistas; o padrão é ilustração médica 3D.
  - `alerta_imagem` traz um aviso que aparece no quadro.
- **O que o gerador faz sozinho:**
  - desenha o quadro tracejado no lugar da imagem, com o prompt completo;
  - acrescenta o **estilo da casa** (`ESTILO_CASA` ou `ESTILO_FOTO`) e o **formato certo** para o tamanho do espaço (16:9, 3:2, 1:1, 2:3, 9:16);
  - copia o prompt nas notas do apresentador;
  - salva `<nome> - prompts de imagem.md` com todos os prompts numerados. Se o gerador gravou o arquivo nesta execução, entregue-o junto com o .pptx; senão, diga que nenhum prompt foi gerado.
- **Como escrever o prompt:** em português, descrevendo a cena concreta: assunto, enquadramento, corte ou ângulo, o que está à esquerda e à direita e qual estrutura fica em vinho. Uma ideia por imagem.
- **Sem texto na imagem:** rótulos e setas com nome ficam no slide, editáveis.
- **Quando não usar imagem:** slides de número grande, frase, tabela e gráfico ficam limpos.
- **Imagens proibidas:** nunca gere prompt nem imagem para antes e depois, caso clínico ou foto de paciente: precisam ser fotos reais, e o quadro só diz qual foto colocar. Não gere imagem para print de artigo; mantenha o espaço para o print fornecido. Não invente dados, preços, doses ou referências.
- **Geração no ambiente:** depois do primeiro `gerar`, se o ambiente oferecer ferramenta de geração de imagem, gere uma imagem para cada slide com `prompt_imagem` e sem `imagem`. Use o prompt completo e o formato indicados no arquivo de prompts, salve cada imagem na pasta de trabalho (por exemplo, `img-geradas/`), preencha `imagem` no roteiro com o caminho do arquivo e rode `gerar` e `conferir` novamente. Inspecione a prévia atualizada. Se não houver ferramenta ou os arquivos gerados não chegarem à pasta onde o script roda, entregue o arquivo de prompts como hoje e informe essa limitação na entrega.
- **Validação científica:** imagens de anatomia, áreas de risco e diagramas científicos podem ser geradas. Mantenha `alerta_imagem` e, quando a imagem estiver preenchida, escreva em `notas` do slide: `Imagem gerada por IA: conferir com atlas ou professor antes de usar.` Liste cada um desses slides na entrega como pendente de validação pelo professor. A validação científica é obrigatória antes do uso.
- **Registro na entrega:** liste todas as imagens geradas por IA com número do slide e nome do arquivo, e todos os slides que ficaram apenas com prompt.
- **Anatomia, áreas de risco e diagramas científicos:** pode gerar o prompt e a imagem, mas sempre mantenha `alerta_imagem`; para imagem preenchida, inclua também o aviso nas notas e a pendência de validação na entrega, conforme acima. A IA erra trajetos de vasos e inserções musculares.

## Arquivos (ficam na própria skill)

Origem: design system das aulas enviado pela Julie em 19/11/2026 (`docs/fontes/2026-11-19-julie-design-system/`). O visual e as regras são dela; aqui só mudaram os caminhos, que passam a apontar para a pasta da skill.

- `scripts/aulas.py`: entrada única para extrair, gerar, conferir e renderizar.
- `assets/`: logos, foto de fundo, QR codes e ícones das parcerias (`assets/parcerias/`), como arquivos de imagem.
- `references/exemplo_roteiro.json`: roteiro de exemplo; mostra só o formato, e todo conteúdo clínico nele é marcador `[EXEMPLO: ...]` a substituir.
- `references/exemplo_ousado.json`: roteiro autônomo com os tipos de layout próprio do estilo ousado que dispensam um deck de origem.
- `references/modelo_hof_roteiro.json`: roteiro de referência para os tipos do modelo mestre v1. Para cada aula, use o conteúdo recebido no pedido.

Os scripts leem `assets/` pelo caminho relativo à própria pasta, então nada precisa ser montado antes de gerar. Se um asset faltar, peça ao usuário os logos e a foto de fundo da Clinic Cursos.

## Execução

No repositório:

```
uv run --locked python skills/aulas/scripts/aulas.py extrair "Referência.pptx" rascunho/ --slides 3,5-9
uv run --locked python skills/aulas/scripts/aulas.py gerar roteiro.json "Aula.pptx"
uv run --locked python skills/aulas/scripts/aulas.py conferir "Aula.pptx" --estilo ousado --json > conferir.json
uv run --locked python skills/aulas/scripts/aulas.py conferir "Aula-refatorada.pptx" --estilo ousado --origem "Deck-enviado.pptx" --json > conferir-fidelidade.json
uv run --locked python skills/aulas/scripts/aulas.py previa "Aula.pptx" previa/
```

Fora dele (skill instalada no ChatGPT, Codex ou Claude), com `python-pptx` instalado, use `python3 scripts/aulas.py` na pasta da skill, com os mesmos subcomandos.

Troque os caminhos de exemplo pelos do projeto. Remova `--slides` para extrair o deck inteiro. Em `conferir`, use o mesmo estilo do roteiro. `gerar` já executa a checagem automática. Se `gerar` ou `conferir` reprovar, corrija o roteiro e gere novamente antes de encaminhar a versão. Para a refatoração ou ajuste pontual, passe a versão correspondente em `--origem`.

No conteúdo copiado por `preservado`, o `conferir` reprova fonte fora da família Montserrat, preenchimento ou contorno sólido fora da paleta nas formas sujeitas à normalização e contraste de texto abaixo de 3:1 sobre fundo sólido conhecido. As reprovações e os avisos gerais aparecem em `findings` no JSON e em linhas individuais no terminal. Cores de marcadores pequenos e linhas sobre imagens continuam como avisos agrupados por slide e motivo no terminal, com detalhe por forma em `preserved_findings` no JSON.

Exemplo mínimo de roteiro:

```json
{"titulo": "Toxina Botulínica", "rodape": "Clinic Cursos · Toxina Botulínica",
 "slides": [
  {"tipo": "capa", "curso": "Curso de Toxina", "titulo": "Toxina botulínica aplicada", "subtitulo": "Módulo 1"},
  {"tipo": "sumario", "itens": ["Introdução", "Anatomia", "Técnica"]},
  {"tipo": "modulo", "numero": 1, "titulo": "Introdução"},
  {"tipo": "tabela", "titulo": "Marcas comerciais", "colunas": ["", "A", "B"], "linhas": [["Unidades", "100U", "500U"]]},
  {"tipo": "referencias", "refs": ["..."]},
  {"tipo": "encerramento", "contatos": ["[Instagram da escola]"]}
 ]}
```

As parcerias entram sozinhas antes do encerramento. Use `"parcerias": false` só se o usuário pedir uma aula sem elas.

**Pré-visualização:** `previa` usa `soffice` e `pdftoppm` para gerar um PNG por slide. Confira todos os PNGs para identificar texto cortado, sobreposições e QR ilegível. Se encontrar uma falha visual, corrija o roteiro e gere, confira e renderize a nova versão. Se a prévia falhar, registre o impedimento e retome em um ambiente que consiga renderizar com Montserrat.

Produza e inspecione o .pptx só com `aulas.py`. Corrija pelo roteiro em vez de escrever código python-pptx ou abrir e editar o PowerPoint por outro meio. Devolva o .pptx, o roteiro, o relatório do `conferir` e a prévia ao Editor-Chefe para encaminhar ao `revisor-aulas`.
