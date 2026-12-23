---
name: salvar-no-marketplace
description: Use quando o usuário pedir para salvar, guardar, publicar ou atualizar uma skill ou um agente no marketplace dele (eder-plugins), por exemplo "salva isso no marketplace" ou "guarda essa skill no meu GitHub".
---

# Salvar no marketplace

Guarda uma skill ou um agente no repositório `eder-plugins`. **O repositório é público:** tudo o que for enviado fica visível para qualquer pessoa e pode ser copiado, mesmo se apagado depois.

## 1. Achar o que salvar

Skill: a pasta inteira com o `SKILL.md` e seus arquivos auxiliares. Agente: um arquivo `.md`. Procure no projeto atual (`.claude/skills`, `.claude/agents`), em `~/.claude` e nesta conversa. Se só existir na conversa, escreva o arquivo. Se houver mais de um candidato, pergunte qual.

## 2. Achar o repositório

Use um clone de trabalho cujo `git remote -v` aponte para `eder-plugins`. Se não souber onde está, pergunte ao usuário ou ofereça clonar; o endereço aparece em `~/.claude/plugins/known_marketplaces.json`. Nunca edite `~/.claude/plugins/`: é uma cópia gerenciada pelo Claude Code, que sobrescreve mudanças.

Rode `git status` e `git pull --ff-only`. Se houver mudanças que não são suas, mostre-as e pergunte antes de continuar.

## 3. Escolher o plugin

Leia `.claude-plugin/marketplace.json`. Coloque o item no plugin do mesmo tema; crie um novo só se nenhum servir. Diga qual escolheu e por quê.

- Skill: `plugins/<plugin>/skills/<nome>/SKILL.md`
- Agente: `plugins/<plugin>/agents/<nome>.md`

Nomes em minúsculas com hífens. O cabeçalho precisa de `name` e `description`, e a `description` diz quando usar. Se o item já existir, mostre as diferenças antes de substituir.

Plugin novo também precisa de:

- `plugins/<plugin>/.claude-plugin/plugin.json` com `name`, `description` e `author`
- uma entrada em `marketplace.json` com `name`, `source` (`./plugins/<plugin>`) e `description`
- uma linha na tabela do `README.md`

Não use `version` em nenhum dos dois arquivos: sem ela, cada commit já vale como atualização.

## 4. Conferir

1. Leia todos os arquivos novos ou alterados. Procure nomes de pessoas, clientes ou projetos, dados não publicados, caminhos locais, endereços internos e credenciais. Generalize ou remova o que for só do projeto de origem.
2. Se o material veio de outra pessoa, confira a licença e avise o usuário.
3. Rode `python3 scripts/check.py` e, se o comando `claude` existir, `claude plugin validate .`. Corrija o que falhar. O script só acha padrões conhecidos e não substitui a leitura.

## 5. Publicar

Mostre ao usuário os arquivos, um resumo da mudança e qualquer ponto sensível. **Só faça commit e push depois de um "sim" nesta conversa.** Adicione os arquivos pelo nome, sem `git add -A`.

Antes do commit, confira `git config user.email`: ele fica público. Prefira o endereço `users.noreply.github.com` do usuário.

Se o push falhar por falta de login, não peça senha nem token no chat: oriente o usuário a fazer o login no próprio terminal.

No fim, passe o link do commit e lembre que os plugins instalados só mudam depois de atualizar o marketplace.
