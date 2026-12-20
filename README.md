<a href="https://ykauttiz.github.io/fecha-a-conta/"><img src=".github/overview.svg" width="100%" alt="Fecha a Conta · pedido, repasse e depósito"></a>

**Quanto a loja vendeu, quanto a plataforma declarou e quanto chegou ao banco?** Confira os três valores por pedido ou lote, com a memória de cálculo ligada às linhas dos CSVs.

[**Abrir a conferência ↗**](https://ykauttiz.github.io/fecha-a-conta/) · [Testes](https://github.com/ykauttiz/fecha-a-conta/actions) · [Contribuir](CONTRIBUTING.md) · [Portfólio](https://ykauttiz.github.io/contratempo/portfolio/)

## Siga o dinheiro do pedido 0019

Abra **Exemplo fictício**, procure **0019** e selecione o pedido. Há duas diferenças independentes.

| Registro | Valor | O que conferir |
| --- | ---: | --- |
| [Pedido](exemplos/pedidos-lote.csv) | R$ 40,00 | Valor previsto após os ajustes do pedido |
| [Repasse](exemplos/repasses-lote.csv) | R$ 38,50 | R$ 1,50 abaixo do previsto |
| [Depósito](exemplos/depositos-lote.csv) | R$ 38,00 | R$ 0,50 abaixo do repasse declarado |

A diferença total é **R$ 2,00**. Para ver um caso que fecha, abra o lote **L01**. Os dois depósitos de R$ 60,00 e R$ 39,80 cobrem os R$ 99,80 previstos.

[![Painel de conferência com os pedidos da loja fictícia](assets/demonstracao.webp)](https://ykauttiz.github.io/fecha-a-conta/)

Em **Caminho do dinheiro**, compare a diferença de cada etapa. O total entre depósito e previsto só aparece quando os dois pares são comparáveis. Se duas diferenças se anularem, o painel ainda sinaliza a compensação.

## Importar seus arquivos

1. Para usar seus extratos, escolha o CSV de pedidos e/ou o de repasses. Opcionalmente, acrescente um CSV bancário cujos registros tenham identificadores de pedido ou lote correspondentes. Se reunir várias lojas ou plataformas, identifique-as nos arquivos ou nos campos da importação.
2. Prepare a prévia, associe cada campo a sua coluna e confira a primeira linha. A importação valida todas as linhas antes de atualizar o fechamento. A primeira importação própria substitui o exemplo.
3. Clique no pedido ou lote para abrir a memória de cálculo. Registre o motivo de uma revisão, baixe as evidências CSV ou imprima a seleção inteira para PDF.
4. Baixe um backup JSON antes de fechar a aba. O backup inclui os dados originais e as notas de revisão em texto legível. Para retomá-lo, abra **Restaurar um fechamento**. O site processa os arquivos no navegador, sem cadastro.

> [!IMPORTANT]
> O extrato bancário é opcional. Sem ele, a conferência termina no valor declarado pela plataforma. Um registro ausente continua pendente, mesmo quando a soma dos outros pedidos fecha.

<details>
<summary><strong>Esquema do CSV, mapeamento e formatos de plataformas</strong></summary>

## Colunas e valores

| Campo | O que informar |
|---|---|
| pedido, lote | Pelo menos um por linha. Identificadores textuais preservam zeros. Com lote, a comparação usa o lote dos dois lados. Sem lote, usa o pedido. |
| valor | BRL com até 18 dígitos inteiros e dois decimais. Use 1234,56 ou 1234.56. Em CSV separado por vírgula, envolva valores com vírgula em aspas. |
| evento | Identificador estável daquele lançamento no lado, loja e plataforma. Necessário para somar várias linhas do mesmo grupo com confiança. Parcelas e ajustes têm IDs próprios. |
| tipo | No previsto, use venda, comissao, tarifa, desconto_loja, subsidio, ajuste, estorno ou liquido. No recebido, use repasse. Sem tipo, o previsto é tratado como líquido informado. |
| data | Data do evento em AAAA-MM-DD. A competência e o pagamento podem cair em meses diferentes. |
| loja, plataforma | Mantêm registros de origens diferentes separados. Os valores das colunas prevalecem sobre os dados gerais do arquivo. |

Os modelos simples [pedidos.csv](pedidos.csv) e [repasses.csv](repasses.csv) continuam aceitos. No formato simples, o valor previsto já é líquido. Para depósitos bancários, use `tipo=deposito` quando houver coluna `tipo`, ou omita-a para assumir depósito; mantenha chaves de pedido ou lote compatíveis com os repasses. Uma linha bancária sem vínculo verificável não é distribuída por aproximação. Aceitamos UTF-8 com ou sem BOM, ponto e vírgula ou vírgula, aspas duplas escapadas e quebras de linha em campos entre aspas. O limite é 4 MiB e 50 mil linhas por arquivo, até 50 arquivos e 16 milhões de caracteres por sessão.

## iFood e 99Food

O iFood descreve um relatório mensal atualizado por eventos. A 99Food documenta pagamentos divididos. Ambos os casos motivam o uso de lotes, datas de eventos e importação incremental. A importação disponível é por mapeamento de CSV. A escolha da plataforma identifica a origem. O terceiro arquivo bancário é opcional e deve usar as mesmas chaves e escopo para comparação. Para homologar um layout específico, ainda são necessárias amostras autorizadas e anonimizadas com totais conhecidos. Não há conexão com contas ou API das plataformas. Os valores do lado **recebido** são informados nos arquivos importados; o sistema não verifica depósitos bancários automaticamente.

[Relatório de conciliação do iFood](https://blog-parceiros.ifood.com.br/relatorio-de-conciliacao/) · [Pagamento dividido da 99Food](https://99app.com/99food/restaurantes/guias/como-acompanhar-seus-repasses-e-entender-o-novo-pagamento-dividido/)

</details>

<details>
<summary><strong>Regras de cálculo, duplicidades e depósitos</strong></summary>

## Como os valores são conferidos

- Venda e subsídio somam. Comissão, tarifa, cupom custeado pela loja e estorno subtraem o módulo do valor. Ajustes, valores líquidos e depósitos preservam o sinal informado. Uma reversão de débito pode ser informada como ajuste positivo.
- A comissão opcional incide sobre cada venda bruta do arquivo. Informe o percentual do contrato aplicável ao período, com até duas casas decimais. O cálculo arredonda meio centavo para cima por venda. Separe os arquivos se a regra mudar. Uma comissão explícita no mesmo grupo que uma comissão calculada leva o grupo para revisão.
- Valores e somas usam inteiros exatos em centavos. A diferença é recebido menos previsto. Recebido a menos e a mais aparecem em indicadores separados.
- Loja, plataforma, tipo de chave e identificador precisam corresponder. Um depósito sem a chave de lote correspondente permanece pendente. O sistema não distribui um depósito entre pedidos por estimativa.
- O mesmo arquivo, lado, loja e plataforma é ignorado por SHA-256 do texto decodificado. Retire o arquivo antes de trocar seu mapeamento. Reexportações com ID e conteúdo financeiro idênticos contam uma vez. IDs em conflito, duplicatas ambíguas e mistura de líquido com componentes ficam pendentes. Sem ID de evento, use uma linha por lado por grupo.
- O filtro de data seleciona o grupo se **qualquer evento** estiver no período e mantém o grupo completo. Valores sem par e grupos ambíguos ficam fora dos totais comparáveis. Uma revisão humana anota a investigação e preserva a diferença calculada.

## Garantias de isolamento e importação

Conflitos de identificadores são analisados **por origem**. Um evento duplicado somente no CSV bancário não apaga uma comparação correta entre previsão e repasse declarado; um conflito na previsão não invalida a comparação independente entre repasse e depósito informado. Já um conflito no repasse declarado torna ambas as comparações inconclusivas.

Cabeçalhos canônicos normalizados duplicados, como `Pedido` e `pedido`, precisam ser mapeados manualmente.

## Terceiro nível: plataforma × banco (CSV opcional)

O relatório da plataforma e o extrato do banco são **fontes diferentes**. O campo "Repasses declarados" representa o que o arquivo importado informa; ele não confirma dinheiro creditado na conta. Para comparar com os depósitos, importe um CSV separado de banco na terceira entrada. O sistema soma depósitos por identificador de pedido ou lote, loja e plataforma, aceita depósitos divididos com IDs de evento exclusivos e informa diferenças em centavos.

O painel **Plataforma × banco** apresenta valores somente quando há uma correspondência verificável. Depósitos sem correspondência ou duplicidades ambíguas permanecem pendentes, sem imputar pagamento indevido ou omissão do banco. Os dados são processados no navegador; não existem conexões bancárias, integração OFX automática ou autorização de débito. O backup JSON continua compatível com versões anteriores e agora pode incluir a terceira origem.

**Atenção:** se um extrato bancário não identifica pedido ou lote, será necessário obter uma referência de conciliação legítima. O programa não adivinha vínculos por valor, data ou semelhança.

</details>

<details>
<summary><strong>Investigar pendências, filtrar e exportar</strong></summary>

## Painel de análise e interface

As pendências agora aparecem agrupadas por motivo, com atalho para filtrar apenas os registros que precisam de investigação. Nenhuma revisão é aplicada automaticamente.

O painel também permite baixar um CSV dos indicadores e das contagens, sem exportar dados bancários nem reinterpretar os cálculos. O arquivo registra encargos em **centavos**, com indicação explícita de que não são cobranças indevidas.

O painel apresenta gráficos de situação, distribuição dos grupos e contagem de lançamentos por data de evento, todos calculados a partir da **seleção filtrada**. A seção de encargos exibe valores explicitamente tipificados nos registros de previsão, sem afirmar que constituem cobranças indevidas. Datas não significam previsão de depósitos. Sem dados, os componentes exibem estados vazios em vez de números fictícios.

O design recebeu uma camada visual tecnológica, com superfícies premium, novas hierarquias, efeitos suaves de entrada, microinterações, temas refinados e layout específico para telas menores. Animações respeitam movimento reduzido.

## Central de comandos, navegação e investigação

A interface agora possui **central de comandos** acessível pelo botão do cabeçalho, por **Ctrl/⌘ + K** ou pela tecla **/** quando o foco não estiver em um campo. Pesquise ações, pedidos ou lotes da sessão. É possível abrir diretamente as evidências de um grupo, navegar entre seções, exportar um backup e alternar os temas sem sair da tela.

Os **filtros rápidos** permitem isolar divergentes, pendentes ou conferidos. Uma faixa de **próxima ação** indica a maior diferença absoluta entre os grupos filtrados, sem insinuar fraude ou cobrança indevida. O formulário acompanha as etapas de importação, validação de colunas e investigação.

A camada adicional de navegação e animações fica em `experience.js` e `experience.css`, isolada do motor financeiro e dos estilos-base. As animações foram ampliadas com transições progressivas, realces e feedbacks sem dependências externas. Movimento reduzido continua respeitado, e os atalhos não interferem na digitação em campos.

## Revisão da experiência e dos backups

O resultado de cada pedido ou lote agora exibe também o **estado bancário em um selo separado** quando foi fornecido um CSV bancário, evitando que a palavra “Conferido” na plataforma seja interpretada como confirmação de depósito. O destaque de próxima ação diferencia divergências do **repasse declarado** e do **CSV bancário**, sem declarar uma seleção conferida quando existe alguma pendência bancária. Há um filtro adicional por situação bancária e um comando específico para investigá-la. Nenhum desses indicadores equivale à confirmação automática de um depósito.

A restauração também valida o tamanho e a estrutura das observações, impedindo a inclusão de registros de revisão malformados sem substituir a sessão atual.

## Aparência e navegação

No cabeçalho, escolha **Sistema**, **Claro** ou **Escuro**. Sistema acompanha o aparelho. O navegador guarda a escolha localmente para a próxima visita. Use Tab para chegar ao atalho de conteúdo e aos controles. As transições respeitam a preferência de movimento reduzido.

Filtre por tipo de lançamento, sentido da diferença e valor mínimo em reais. O filtro por tipo seleciona o grupo completo: ao procurar comissão, você continua vendo os depósitos e o previsto daquele lote. Os limites em centavos são inclusivos e valem também para os totais, a impressão e o CSV.

Ordene pedidos e lotes por maior diferença absoluta ou maior repasse recebido. A ordem também vale para o CSV e a impressão. Use **Limpar filtros e ordenação** para voltar à seleção completa.

Em **Comparar repasses**, alterne entre plataforma e loja. O quadro acompanha os filtros e soma apenas os grupos comparáveis. Pedidos e lotes sem comparação aparecem na última coluna. Um travessão indica que nenhum valor pôde ser comparado.
O resumo por loja ou plataforma exibe até 25 linhas por página. **Baixar comparação CSV** inclui todas as linhas do resumo filtrado.

Na prévia, o sistema sugere também alguns cabeçalhos genéricos equivalentes (como “Número do pedido”, “Valor líquido” e “Data do evento”), sem presumir formatos oficiais de plataformas. Duas alternativas ambíguas exigem escolha manual. Confirme sempre o mapeamento antes da importação.

Na prévia de um CSV, guarde o mapeamento das colunas e reaplique-o quando plataforma, cabeçalho e tipo de arquivo coincidirem. O modelo guarda a correspondência dos campos.

[Ver testes e capturas de celular e computador](https://github.com/ykauttiz/fecha-a-conta/actions/workflows/conferencia.yml). Na execução, abra o artefato **capturas-chromium** ou **capturas-firefox**. As imagens usam dados fictícios.

A impressão do fechamento inclui totais comparáveis, diferenças a mais e a menos e quantidade de grupos pendentes, junto das linhas de evidência da seleção.

</details>

## Privacidade, segurança e contribuição

Os extratos são lidos e calculados no navegador e não são enviados a nenhum servidor. O backup JSON inclui os dados originais importados e as notas de revisão: guarde-o como um arquivo financeiro. Nunca publique extratos reais em issues ou pull requests.

Para relatar uma falha, veja [SECURITY.md](SECURITY.md). Para propor mudanças, veja [CONTRIBUTING.md](CONTRIBUTING.md). Use somente dados fictícios ou anonimizados em issues e pull requests.

## Desenvolvimento

Abra index.html para uso offline ou rode `python -m http.server 8000 --bind 127.0.0.1` para servir a pasta. Na versão HTTP local ou HTTPS, a conferência roda em um Web Worker. Com o arquivo HTML aberto diretamente, o cálculo roda na página.

- `book.js` lê CSV, valida lançamentos, agrupa por origem e calcula as diferenças. `worker.js` executa esse motor fora da interface.
- `app.js` gerencia importações, seleção, histórico e exportação. `core.js` mantém a API JavaScript anterior para consumidores do comparador simples.
- `node --test` executa os testes do motor e da análise, incluindo 10 mil pedidos. A integração contínua testa o navegador em 375 e 1280 px, além do fluxo de backup e restauração.

<details>
<summary><strong>Publicar uma versão</strong></summary>

Atualize `RELEASE.md` com as mudanças verificadas. Para marcar uma entrega, use na branch principal um commit com o título `release(vAAAA.MM.DD) Título da atualização`. Para uma segunda edição no mesmo dia, acrescente um número à versão, como `vAAAA.MM.DD.1`. O GitHub Actions publica a release após a aprovação dos testes. Commits comuns continuam atualizando o site.

</details>

[Histórico de mudanças](CHANGELOG.md)
