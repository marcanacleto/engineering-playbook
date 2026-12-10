# Handrail: instruções de mantenedor

Versão em inglês: [CLAUDE.md](CLAUDE.md). Os dois arquivos mudam juntos; o Claude Code carrega o inglês.

O Handrail é um plugin público de skills, com licença MIT. Até a 1.0.0 se chamava `engineering-playbook` e tinha 40
skills. É empacotado como marketplace de um plugin só, para o diretório de plugins da Anthropic. A raiz do repositório é
o marketplace e o plugin fica em `plugins/handrail/`. Tudo aqui é público: nunca escreva caminhos privados, e-mails,
credenciais ou dados da empresa (`tests/test_plugin_structure.py` procura os padrões mais comuns).

## Escopo

Seis skills para mudanças de engenharia em que o erro custa caro ou não tem volta: `schema-change-safety`,
`dependency-intake`, `release-and-rollout`, `incident-command`, `change-risk-review` e `evidence-for-done`. O pacote não
ensina o ciclo geral de desenvolvimento (planejar, revisar, simplificar, worktrees, agentes em paralelo), porque o Claude
Code já faz isso nativamente e o diretório já lista pacotes para isso. Uma skill nova só entra se passar pelo mesmo
critério: erro caro, nada nativo que cubra e nenhum plugin listado que já faça o mesmo. A auditoria de 2026-12-09 que
definiu esse escopo está em `reference/audit/`, ignorada pelo git e só local.

## Estrutura

```
.claude-plugin/marketplace.json        marketplace; source "./plugins/handrail"
plugins/handrail/                      O PLUGIN: a única pasta que o diretório revisa
  .claude-plugin/plugin.json, icon.png manifesto e ícone (o ícone fica fixo depois do primeiro envio)
  README.md, LICENSE*, NOTICE.md       README da listagem, licenças e crédito aos projetos de origem
  skills/<nome>/SKILL.md               uma pasta por skill
  skills/<nome>/references/*.md        fatos datados e com fonte, um nível só
tests/                                 testes de estrutura (CI)
README.md, README.pt-BR.md             documentação do projeto, EN e PT-BR
PRIVACY.md, SECURITY.md, CHANGELOG.md  política, canal de vulnerabilidade, notas de versão
```

## Regras fixas

1. **Sem atribuição ao Claude ou à Anthropic** em commits, PRs, tags, releases ou arquivos publicados. Antes de qualquer
   push, conferir `git log --format=%B origin/main..HEAD`.
2. **Sem push nem merge na `main` sem aprovação explícita do mantenedor.** Trabalhar em branch.
3. **A pasta do plugin só tem `.md`, `.json`, `.png` e `LICENSE*`.** Nada de scripts, hooks, servidores MCP, linhas
   `#!`, arquivos chamados `CLAUDE.md` ou `AGENTS.md`, nem texto mandando instalar código (`git clone`, `curl`,
   `pip install`, `npx`...). A única linha de instalação permitida é `/plugin install`.
4. **As skills seguem a política do diretório.**
   - Frontmatter só com `name`, `description`, `license` e `metadata`.
   - Descrição com no máximo 400 caracteres e uma cláusula "Not for".
   - `SKILL.md` com no máximo 150 linhas.
   - Nenhum gatilho coercivo ou que dispare em qualquer tarefa, e nenhuma skill exigindo outra como obrigatória.
   - O agente nunca mexe sozinho em settings, CLAUDE.md, memória ou hooks.
   - Escrita em produção, consulta em produção e credenciais sempre dependem da aprovação do usuário.
   - Nenhum texto oculto e nada que sugira endosso da Anthropic.
5. **Nenhum nome que colida** com comandos nativos ou com plugins que já estão no diretório (a lista proibida está nos
   testes). Recursos nativos só aparecem numa linha datada, "If your agent is Claude Code: ...", como sugestão ao
   usuário.
6. **As descrições batem com o comportamento.** README, manifestos e keywords só prometem o que as skills fazem.

## Versões e releases

- A versão fica em `plugins/handrail/.claude-plugin/plugin.json`, na entrada do marketplace e no `metadata.version` de
  cada `SKILL.md`; um teste garante que as três batem. Qualquer mudança em `plugins/handrail/` pede novo número de versão
  e uma entrada no `CHANGELOG.md`.
- 2.0.0 (2026-12-10, branch `release/2.0.0`): reescrita de 40 para 6 skills e troca do nome para Handrail. Ainda não foi
  enviada ao diretório; o nome do plugin não muda mais depois do primeiro release.
- Avisar a Anthropic de mudanças materiais depois da listagem (política 3H do diretório).

## Antes de cada commit

```
python -m unittest discover -s tests -v
claude plugin validate plugins/handrail --strict
```

## Regras de conteúdo

- Cada `references/*.md` tem:
  - `Last verified: AAAA-MM-DD`;
  - URLs de fonte primária;
  - uma seção "Not verified";
  - um link no `SKILL.md` da própria skill, com uma linha "read when".
- Os fatos conferidos em 2026-12-10 devem ser revisados até 2027-03-10, começando pelas linhas de recurso nativo e pelos
  itens "Not verified".
- Texto em inglês e agnóstico de agente. Reescrever sempre, nunca colar texto dos projetos de origem. O `NOTICE.md` tem
  que dizer com precisão o que vem do obra/superpowers e do addyosmani/agent-skills.
- Nenhuma afirmação de qualidade ou benchmark antes de rodar evals; até lá, escrever "not measured".
- Documentação em inglês e em português muda junto: `README.md` / `README.pt-BR.md` e `CLAUDE.md` / `CLAUDE.pt-BR.md`.
