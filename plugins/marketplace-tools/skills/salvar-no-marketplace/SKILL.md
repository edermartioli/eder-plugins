---
name: salvar-no-marketplace
description: Use quando o usuário pedir para salvar, guardar, publicar ou atualizar uma skill ou um agente no marketplace dele no GitHub (eder-plugins), por exemplo "salva essa skill no marketplace" ou "guarda esse agente no meu GitHub".
---

# Salvar no marketplace

Guarda uma skill ou um agente em https://github.com/edermartioli/eder-plugins.

**O repositório é público.** O que for enviado pode ser lido e copiado por qualquer pessoa, mesmo se apagado depois. Por isso, nada é publicado sem o usuário ver o conteúdo e aprovar.

## 1. Achar o que salvar

- **Skill:** a pasta inteira, com o `SKILL.md` e os arquivos auxiliares.
- **Agente:** um arquivo `.md`.

Procure nesta conversa, no projeto atual (`.claude/skills`, `.claude/agents`) e em `~/.claude`. Se só existir na conversa, escreva o arquivo. Se houver mais de um candidato, pergunte qual.

## 2. Preparar o repositório

Use um clone que já exista na pasta de trabalho ou clone de novo:

```bash
git clone https://github.com/edermartioli/eder-plugins.git
```

Num clone existente, rode `git status` e `git pull --ff-only`. Se houver mudanças que não são suas, mostre-as e pergunte antes de continuar.

Nunca edite `~/.claude/plugins/` nem as pastas internas do app: são cópias gerenciadas, e as mudanças se perdem.

## 3. Escolher o lugar

Leia `.claude-plugin/marketplace.json`. Se já houver uma skill ou um agente com a mesma função, atualize o que existe em vez de criar outro parecido. Se não houver, use o plugin do mesmo tema e só crie um novo se nenhum servir. Diga o que escolheu e por quê.

- Skill: `plugins/<plugin>/skills/<nome>/SKILL.md`
- Agente: `plugins/<plugin>/agents/<nome>.md`

Use nomes em minúsculas com hífens. O cabeçalho precisa de `name` e `description`, e a `description` diz quando usar.

Um plugin novo também precisa de:

- `plugins/<plugin>/.claude-plugin/plugin.json` com `name`, `description`, `author` e `license`
- uma entrada em `marketplace.json` com `name`, `source` (`./plugins/<plugin>`) e `description`
- uma linha na tabela do `README.md`

Não use `version` em nenhum desses arquivos: sem ela, cada commit já vale como atualização.

## 4. Conferir

1. Leia todos os arquivos novos ou alterados. Procure nomes de pessoas, instituições ou projetos, dados não publicados, caminhos locais, endereços internos e credenciais. Generalize ou remova o que só vale para o projeto de origem.
2. Se o material veio de outra pessoa, confira a licença e avise o usuário.
3. Rode `python3 scripts/check.py` e, se o comando `claude` existir, `claude plugin validate .`. O aviso de que falta `version` é esperado; corrija o resto. O script só acha padrões conhecidos e não substitui a leitura.

## 5. Apresentar e esperar o "sim"

Mostre ao usuário:

- o texto completo de cada arquivo novo, ou as diferenças de cada arquivo alterado
- onde ele vai ficar
- qualquer ponto sensível ou dúvida

Pergunte se pode publicar e pare. Só continue com um "sim" dado nesta conversa, depois de ele ver a versão final. Se o conteúdo mudar, mostre de novo.

## 6. Publicar

1. Confira `git config user.email`, porque ele fica público no commit. Use o endereço `users.noreply.github.com` do usuário, que aparece em `git log`.
2. Adicione os arquivos pelo nome, sem `git add -A`, e faça commit e push na `main`.
3. Se faltar login, peça ao usuário para rodar `gh auth login` no próprio terminal. Nunca peça senha, token ou código no chat.
4. Confirme com `git status -sb` que tudo foi enviado e passe o link do commit.

## 7. Dizer como ativar

- **claude.ai e app desktop:** em claude.ai/customize/plugins, a mudança chega com **Check for updates** ou sozinha, se **Sync automatically** estiver ligado. Um plugin novo aparece em "From your marketplaces" e o usuário precisa adicioná-lo. Claude não consegue clicar nessas páginas.
- **Claude Code no terminal:** `claude plugin marketplace update eder-plugins`. Um plugin novo precisa também de `claude plugin install <plugin>@eder-plugins`.

A mudança vale em conversas novas. Se a skill também existir avulsa na conta, sugira remover a cópia antiga, mas só depois de confirmar que a nova está ativa.
