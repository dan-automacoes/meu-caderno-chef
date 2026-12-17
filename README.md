# Meu Caderno Chef

**Seu caderno de receitas, integrado ao Home Assistant.**

O Meu Caderno Chef é um complemento (*add-on*) para Home Assistant que reúne suas receitas em uma interface própria, acessível pela barra lateral da sua instalação. As receitas e as imagens enviadas ficam armazenadas no servidor do Home Assistant, em vez de dependerem apenas dos dados locais do navegador.

> **Versão:** 2.7.1  
> **Idioma da interface:** Português  
> **Plataforma:** Home Assistant OS / Supervisor (repositório de add-ons)

## O que o complemento oferece

- **Cadastro e organização de receitas:** mantenha suas receitas em um único lugar, com informações como ingredientes e modo de preparo.
- **Armazenamento centralizado:** os dados das receitas são gravados em um banco SQLite no armazenamento persistente do add-on.
- **Fotos das receitas:** imagens enviadas são armazenadas no servidor; imagens informadas por URL continuam vinculadas ao endereço externo.
- **Modo Cozinha:** apresenta a receita durante o preparo, com opção de manter a tela ativa e cronômetros associados a etapas que mencionam tempo.
- **Leitura em voz alta:** no Modo Cozinha, permite ouvir ingredientes e etapas usando os recursos de voz do próprio dispositivo.
- **Auxílio por IA:** pode preencher uma receita a partir de um texto colado, utilizando a API da Groq.
- **Exportação e importação:** permite exportar e importar receitas, incluindo as imagens enviadas.
- **Backups automáticos:** o servidor cria cópias periódicas e mantém até 14 backups automáticos, além de permitir gerar e restaurar cópias pela interface.

Os recursos disponíveis podem variar conforme a versão instalada. Consulte as notas da versão para alterações e correções.

## Requisitos

- Home Assistant OS ou outra instalação com Supervisor e suporte a add-ons.
- Arquitetura compatível com a imagem do complemento: `amd64`, `aarch64`, `armv7`, `armhf` ou `i386`.
- Conexão com o Home Assistant para salvar e sincronizar os dados com o servidor.
- Chave de API da Groq somente se desejar utilizar o preenchimento de receitas com IA.

## Instalação pelo repositório do GitHub

1. No Home Assistant, abra **Configurações → Complementos → Loja de complementos**.
2. Abra o menu de três pontos e selecione **Repositórios**.
3. Adicione a URL deste repositório GitHub.
4. Atualize a loja, localize **Meu Caderno Chef** e abra a página do complemento.
5. Selecione **Instalar**.
6. Após a instalação, inicie o complemento e habilite **Mostrar na barra lateral**.
7. Abra **Caderno Chef** pela barra lateral.


### Estrutura esperada do repositório

```text
meu-caderno-chef/
├── README.md
├── repository.yaml
└── meu_caderno_chef_addon/
    ├── config.yaml
    ├── Dockerfile
    ├── server.py
    ├── index.html
    ├── jspdf.umd.min.js
    ├── icon.png
    └── logo.png
```

## Configuração da inteligência artificial (Groq)

A integração com IA é opcional.

1. Crie ou obtenha uma chave de API na plataforma da Groq.
2. No Home Assistant, abra **Configurações → Complementos → Meu Caderno Chef → Configuração**.
3. Informe a chave no campo `groq_api_key` e salve.
4. Reinicie o complemento, se solicitado.

Quando a chave é configurada nas opções do add-on, ela fica disponível para os dispositivos que acessam a aplicação. Se a opção do add-on ficar vazia, a aplicação permite configurar a chave no próprio dispositivo, conforme a interface.

**Segurança:** não publique sua chave em arquivos do repositório, capturas de tela, exemplos ou chamados de suporte. Trate-a como uma senha.

## Dados, persistência e backups

O complemento utiliza o diretório persistente `/data`:

| Conteúdo | Localização |
|---|---|
| Banco de dados das receitas | `/data/chef.db` |
| Imagens enviadas | `/data/uploads/` |
| Backups | `/data/backups/` |

O armazenamento em `/data` é gerenciado pelo Supervisor e foi escolhido para preservar os dados durante reinicializações e atualizações normais do complemento. Ainda assim, mantenha cópias de segurança independentes: desinstalações, falhas de armazenamento ou problemas na instalação do Home Assistant podem exigir a restauração de um backup.

O sistema gera backups automáticos periódicos quando há receitas cadastradas e mantém até 14 arquivos automáticos. Também há opções de exportação/importação na aplicação e gerenciamento de backups pela interface.

**Recomendação:** antes de atualizar o add-on ou migrar o Home Assistant, gere um backup e guarde uma cópia fora do dispositivo.

## Atualização

1. Faça um backup das receitas.
2. Atualize o repositório na Loja de complementos.
3. Instale a atualização disponível do Meu Caderno Chef.
4. Reabra a aplicação nos dispositivos que a utilizam para carregar a versão atualizada.
5. Confira o número da versão exibido na aplicação.

Não apague manualmente o diretório `/data` durante uma atualização.

## Privacidade e exposição na rede

As receitas e imagens enviadas são armazenadas no próprio ambiente do Home Assistant. O recurso de IA envia o texto utilizado para preenchimento à API da Groq quando acionado. Imagens cadastradas por URL externa continuam dependendo do serviço que hospeda essas imagens.

O complemento foi configurado para uso integrado ao Home Assistant por meio do **Ingress**. Não exponha diretamente a porta interna `8099` à internet nem crie encaminhamento de porta no roteador. Para acesso remoto, utilize um método seguro de acesso ao Home Assistant.

## Solução de problemas

- **O complemento não aparece na loja:** confira se a URL adicionada é a do repositório correto, se existe um `repository.yaml` válido na raiz e se ele aponta para a pasta do add-on. Atualize a loja.
- **A aplicação não abre:** confirme se o complemento está iniciado e consulte o log em sua página no Home Assistant.
- **Não consigo salvar receitas:** verifique a conexão com o Home Assistant e se o complemento está em execução.
- **A IA não preenche a receita:** confira a chave Groq, a configuração do add-on e a disponibilidade da API. A IA é opcional; o restante do caderno não depende dela.
- **Aparece uma versão antiga:** feche e reabra a aplicação ou atualize a página nos dispositivos utilizados.

## Desenvolvimento e contribuição

Sugestões, relatos de erros e melhorias são bem-vindos. Ao abrir uma issue, informe:

- versão do Meu Caderno Chef;
- versão do Home Assistant e do Supervisor;
- comportamento esperado e o que aconteceu;
- passos para reproduzir o problema;
- mensagens relevantes do log, removendo chaves, tokens e dados pessoais.

Não inclua no repositório bancos de dados reais, backups pessoais, fotos privadas, arquivos de configuração com credenciais ou chaves de API.

## Licença

© 2026 Daniel Silva Jr. Todos os direitos reservados.

O **Meu Caderno Chef** é um software de autoria própria, protegido por direitos autorais.

O código-fonte é disponibilizado exclusivamente para consulta e utilização pessoal, nos limites desta autorização.

**Não é permitido, sem autorização prévia e expressa do autor:**

- Redistribuir, compartilhar ou republicar o projeto, integralmente ou em partes.
- Publicar cópias ou versões modificadas em outros repositórios.
- Modificar e distribuir versões derivadas do projeto.
- Comercializar o software, seus componentes ou versões derivadas.
- Incorporar o código-fonte, integral ou parcialmente, em produtos ou serviços comerciais.

A identificação do autor e os créditos originais devem ser preservados em qualquer utilização autorizada.
O acesso público ao código-fonte pelo GitHub não representa concessão de licença para redistribuição, modificação ou exploração comercial.
Para solicitar autorização de modificação ou distribuição, entre em contato com o autor.
**Projeto:** Meu Caderno Chef  
**Direitos:** Todos os direitos reservados.
