# eder-plugins

Skills e agentes que criei para o Claude, organizados em plugins por tema.

| Plugin | O que faz |
|---|---|
| `python-science-framework` | Cria a base de um pacote Python científico: API, ferramentas de linha de comando, testes, documentação e notebooks. |
| `marketplace-tools` | Salva neste marketplace as skills e agentes criados em projetos e chats. |

## Instalar

**claude.ai e app desktop:** em [claude.ai/customize/plugins](https://claude.ai/customize/plugins), escolha **Add > Add marketplace**, informe `edermartioli/eder-plugins` e ative os plugins que quiser. Use **Check for updates** para buscar novidades ou ligue **Sync automatically**.

**Claude Code no terminal:**

```bash
claude plugin marketplace add edermartioli/eder-plugins
claude plugin install python-science-framework@eder-plugins
claude plugin install marketplace-tools@eder-plugins
```

Para atualizar: `claude plugin marketplace update eder-plugins`.

## Adicionar uma skill ou um agente

Com `marketplace-tools` instalado, peça ao Claude: "salva essa skill no marketplace". À mão:

1. Coloque a skill em `plugins/<plugin>/skills/<nome>/SKILL.md` ou o agente em `plugins/<plugin>/agents/<nome>.md`.
2. Se o plugin for novo, crie `plugins/<plugin>/.claude-plugin/plugin.json` e inclua-o em `.claude-plugin/marketplace.json`.
3. Rode `python3 scripts/check.py`, que confere a estrutura e procura dados sensíveis.
4. Faça commit e push.

## Licença

[MIT](LICENSE)
