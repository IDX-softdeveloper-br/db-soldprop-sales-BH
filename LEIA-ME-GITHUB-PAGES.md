# Valor Imóveis BH — versão pronta para GitHub Pages

O arquivo **index.html está na raiz deste pacote**. Esta é uma aplicação estática, com HTML, CSS, JavaScript e os dados já preparados. Não depende do servidor anterior, de Cloudflare Workers, D1, Node.js ou banco de dados online para atender visitantes.

## Publicar

1. Extraia **todo o ZIP** no notebook.
2. Envie **o conteúdo extraído** para a raiz de um repositório no GitHub: `index.html`, `assets/`, `vendor/`, `dados/`, `.nojekyll` e os demais arquivos. Não envie apenas o ZIP e não envie apenas o HTML.
3. No repositório, abra **Settings → Pages → Build and deployment**.
4. Em **Source**, escolha **Deploy from a branch**. Selecione a branch **main**, pasta **/(root)**, e salve.
5. Aguarde a publicação e use o endereço informado pelo GitHub. Os caminhos relativos funcionam tanto em um domínio próprio quanto em `https://SEU_USUARIO.github.io/NOME_DO_REPOSITORIO/`.

**Se já publicou a versão anterior:** substitua a pasta `dados/` inteira por esta nova pasta. Apenas copiar os arquivos novos por cima mantém os antigos no repositório. Atualize também `assets/`, `tools/` e os demais arquivos do pacote, pois o carregador foi adaptado para os arquivos anuais.

Não é necessário um comando de build no GitHub. `.nojekyll` mantém os arquivos estáticos como estão. Não é necessário criar `CNAME`; adicione um domínio próprio depois, somente se você o possuir.

### Enviar com Git no Linux Mint

Você pode enviar os arquivos extraídos pelo Git ou pela interface do GitHub. Para usar Git no Linux Mint, siga o exemplo abaixo. Crie primeiro um repositório vazio no GitHub. Abra um terminal **na pasta que contém index.html** e execute, substituindo o usuário e o nome do repositório:

```sh
git init
git add .
git commit -m "Publica consulta de imóveis em BH"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/NOME_DO_REPOSITORIO.git
git push -u origin main
```

Conclua a autenticação do GitHub quando solicitado. Não coloque senha ou token nos arquivos do site. Se já houver um repositório, copie os arquivos para sua cópia local e faça commit/push normalmente. Preserve os arquivos que não fazem parte deste site.

## Testar antes de publicar

Abrir `index.html` com duplo clique pode impedir o carregamento dos arquivos de dados e do Web Worker. Use um servidor local:

```sh
python3 -m http.server 8000
```

Depois acesse **http://localhost:8000/** no navegador. Encerre com Ctrl+C. Esse servidor é somente para o teste no notebook; os visitantes usam o GitHub Pages.

## O que funciona

- Filtros por ano ou **Últimos 12 meses**, tipo, bairro e endereço.
- Abertura com **Últimos 12 meses** e **Residencial** selecionados.
- Contagem, valor médio por m², valor médio dos imóveis e valor total declarado sobre toda a seleção.
- Mapa com transição regional → bairro → endereço. Círculos com raios entre 5 e 24 pixels e agrupamento completo das áreas densas.
- Mapa vetorial OpenFreeMap/OpenMapTiles/OpenStreetMap e modo compatível com OpenStreetMap para navegadores sem WebGL.
- Tabela paginada, ordenação, todas as colunas, detalhes de cada transação e exportação CSV completa do filtro.
- Resumos pré-calculados, carregamento de detalhes por ano e cálculos em Web Worker, separados da interface.

Os arquivos usados pela aplicação estão em JSON, não CSV; o botão Exportar CSV continua permitindo baixar todos os resultados de um filtro. As bibliotecas JavaScript e CSS acompanham o pacote. O mapa de fundo depende da conexão com os provedores de mapas. Se o fundo não estiver disponível, os indicadores e a tabela continuam funcionando. O navegador precisa permitir JavaScript e Web Workers.

## Dados incluídos

- **514.819 transações**, de janeiro de 2008 a setembro de 2026.
- **491.515 transações localizadas** por correspondência exata e única com a referência de endereços preservada.
- 28 CSVs de origem transformados em arquivos de consulta estáticos. Todos os campos originais das transações são preservados nos arquivos de dados; não é uma amostra.
- O histórico fornecido termina em maio de 2024; os arquivos mensais seguintes começam em julho de 2024. **Junho de 2024 não foi fornecido.**
- Dicionário oficial de janeiro de 2025 em `dicionario-itbi.pdf`.
- As regionais seguem a referência preservada e podem diferir da divisão administrativa atual.

A contagem é de transações, não imóveis únicos. A data de quitação do ITBI pode diferir da data de venda. Os indicadores usam o valor declarado, sem garantir que ele seja o preço efetivamente pago. A média por m² usa a área construída e somente registros com valor e área positivos. Os valores e critérios são os mesmos do projeto anterior.

## Atualizações

O GitHub Pages atende uma cópia estática dos dados. Ele **não executa a sincronização com a Prefeitura**, nem importa dados novos permanentemente quando alguém visita a página.

Para publicar uma nova base:

1. Atualize/reconstrua o SQLite com os CSVs oficiais e as coordenadas, usando o pacote de dados/exportação do projeto. Esse banco serve só como entrada de preparação e não é enviado para o GitHub Pages.
2. Na pasta deste site, execute:

```sh
python3 tools/build_static.py --database /caminho/para/valorimoveisbh.sqlite --out .
```

3. Confira o resultado e envie ao GitHub todos os arquivos novos/alterados e a exclusão dos antigos arquivos gerados. O script atualiza o manifesto e os nomes de arquivos com hash, para evitar misturar dados antigos em cache com a nova base.

Não edite os JSON manualmente. O script usa apenas Python 3 e SQLite; os metadados do dicionário e da referência acompanham `tools/`. Os CSVs e o SQLite de preparação não acompanham esta versão estática, para evitar duplicar os dados já contidos em `dados/`. Eles permanecem disponíveis no pacote de exportação anterior.

O filtro “Últimos 12 meses” acompanha a data atual de Belo Horizonte. Sua contagem pode mudar diariamente mesmo sem haver atualização da base. Como os dados terminam em setembro de 2026, ele não deve ser confundido com os últimos 12 meses disponíveis no arquivo.

## Estrutura e limites

- `index.html`: entrada do site.
- `assets/`: interface, motor das consultas e Web Worker.
- `vendor/`: bibliotecas locais do mapa e suas licenças.
- `dados/manifest.json`: catálogo e integridade dos dados.
- `dados/vendas-AAAA-*.json`: 19 arquivos de transações, um por ano de 2008 a 2026.
- `dados/resumos-AAAA-*.json`: 19 arquivos anuais com os resumos pré-calculados por ano, mês e dia.
- `dados/resumo-todos-*.json`: um resumo do histórico completo.

A pasta `dados/` contém **40 arquivos no total**, incluindo `manifest.json`. Os detalhes mensais e diários ficam dentro dos arquivos anuais, sem centenas de arquivos separados. Os nomes incluem um identificador de conteúdo para renovar o cache quando a base mudar.
- `tools/`: gerador dos dados e servidor opcional de teste.
- `tests/`: testes do motor, integridade dos arquivos e paridade com o SQLite de origem.

Cada arquivo de dados tem menos de 11 MB e o site descompactado tem aproximadamente 200 MB, abaixo do limite de 1 GB publicado para sites GitHub Pages. Envie os arquivos sem Git LFS. A consulta de todo o histórico ou a exportação de um CSV muito grande pode levar mais tempo, pois os dados detalhados são carregados conforme necessário. O progresso é exibido e a exportação pode ser cancelada.

Para rodar os testes, opcionalmente instale Node.js 20 ou mais recente e execute `npm test`. O Node não é necessário para publicar nem para acessar o site.

## Fontes e documentação

- Dados oficiais: https://ckan.pbh.gov.br/dataset/itbi-relatorios
- Referência geográfica: `tools/referencia-geografica.json`.
- Criar um site Pages: https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site
- Configurar a publicação: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
- Limites do Pages: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
- Política dos mapas OpenStreetMap: https://operations.osmfoundation.org/policies/tiles/

A publicação desta cópia no GitHub não altera nem desativa o site anterior.
