# Handrail

Skills para as mudanças de engenharia em que o erro custa caro ou não tem volta: mudança de schema com o sistema no ar,
entrada de dependências, releases e rollouts, comando de incidentes, revisão de risco no design e a evidência que prova
que o trabalho está pronto.

Versão em inglês: [README.md](README.md).

O Handrail 2.0.0 substitui o pacote `engineering-playbook` 1.0.0, que tinha 40 skills. A maioria delas cobria o ciclo
comum de desenvolvimento (planejar, revisar, worktrees, agentes em paralelo), que os agentes de código já fazem
nativamente. A 2.0.0 fica com seis skills densas para os momentos em que um erro chega aos usuários, aos dados ou à
cadeia de dependências. O [CHANGELOG.md](CHANGELOG.md) mostra para onde foi cada skill antiga.

## Instalação

```
/plugin install handrail --marketplace marcanacleto/engineering-playbook
```

Em versões do Claude Code anteriores à 2.1.275, use dois passos:

```
/plugin marketplace add marcanacleto/engineering-playbook
/plugin install handrail@handrail
```

O plugin fica em [`plugins/handrail/`](plugins/handrail/); o [README](plugins/handrail/README.md) dele lista as seis
skills com exemplos.

## Regras de projeto

- Só Markdown: sem scripts, hooks, servidores MCP, chamadas de rede ou telemetria.
- Cada `SKILL.md` fica abaixo de 150 linhas. Fatos datados ficam em `references/`, com data de verificação, fontes
  primárias e uma seção "Not verified".
- O agente pede autorização antes de escrever ou consultar produção, de usar credenciais e de qualquer operação
  destrutiva.
- Recursos nativos do agente são sugeridos ao usuário, nunca reimplementados.

## Repositório

| Caminho | Conteúdo |
|---|---|
| `plugins/handrail/` | o plugin (manifesto, ícone, skills, README, licenças, notice) |
| `.claude-plugin/marketplace.json` | marketplace de um plugin só |
| `tests/` | testes de estrutura e de política, rodados no CI |
| `PRIVACY.md`, `SECURITY.md`, `CHANGELOG.md` | política de privacidade, canal de vulnerabilidades, notas de versão |

## Contribuindo

Rode `python -m unittest discover -s tests -v` antes de abrir um PR. Uma skill nova precisa cobrir uma mudança em que
errar custa caro, não pode repetir um recurso nativo do agente e não pode usar o nome de outro plugin listado.

## Licença e créditos

MIT, veja `LICENSE`. As versões anteriores foram derivadas em parte do obra/superpowers e do addyosmani/agent-skills
(ambos MIT); veja [`plugins/handrail/NOTICE.md`](plugins/handrail/NOTICE.md).
