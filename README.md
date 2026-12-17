# Meu Caderno Chef — Home Assistant Add-on

Versão 2.7.1 com API local, SQLite e armazenamento persistente de imagens.

## O que é salvo no servidor
- Receitas, ingredientes, etapas, categorias contidas nas receitas e favoritos: banco SQLite em `/data/chef.db`.
- Fotos enviadas como arquivo: `/data/uploads/`.
- Fotos em URL externa continuam apontando para a URL original.

O Home Assistant mapeia o diretório `/data` do add-on para armazenamento persistente. Os dados sobrevivem a reinicializações e atualizações normais do add-on.

## Instalação local
1. Copie a pasta `meu_caderno_chef_addon` para a pasta `/addons/` do Home Assistant (por exemplo, via Samba ou File editor).
2. Em **Configurações → Complementos → Loja de complementos**, atualize a página/loja para descobrir os complementos locais.
3. Abra **Meu Caderno Chef**, instale e inicie.
4. Ative **Mostrar na barra lateral**.

## Backup
Use 📤 para exportar (inclui as fotos enviadas) e 📥 para importar. A importação só acrescenta o que falta.

## Importante
- Após atualizar, feche e abra o app em todos os aparelhos.
- Salvar exige conexão com o Home Assistant; se falhar, o app avisa.
- Não exponha a porta do add-on à internet.

## Como atualizar
1. Substitua os arquivos da pasta `meu_caderno_chef_addon` em `/addons/`.
2. Em **Configurações → Complementos → Loja de complementos**, toque em ⋮ → **Verificar atualizações**.
3. Abra o Meu Caderno Chef e toque em **Atualizar**. A "Versão atual" da tela deve passar a ser a nova.
4. Confira a versão no rodapé do app (ex.: v2.7.1).

## Recursos
- **Backups automáticos:** uma cópia por dia (últimos 14), com fotos, em `/data/backups`. Veja, baixe ou restaure em 🔥.
- **Modo Cozinha:** tela sempre ligada e botões de cronômetro nos passos que citam tempo.
- **Preencher com IA:** cole o texto de uma receita em "Nova Receita" e confira antes de salvar (usa a chave Groq).
- **Leitura em voz alta:** botão 🔊 Ler no Modo Cozinha (ingredientes e passos), com pausar, anterior, próximo, repetir e velocidade. Usa a voz do próprio aparelho.

## Chave do Groq
Você pode informá-la em **Configurações do add-on → Configuração → groq_api_key**. Ela vale para todos os aparelhos, e o campo no app fica bloqueado. Se deixar vazia, cada aparelho usa a chave digitada no 🔥.
