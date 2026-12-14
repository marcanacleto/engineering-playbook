# Handrail: instruções de mantenedor

Versão em inglês: [CLAUDE.md](CLAUDE.md). Os dois arquivos mudam juntos; o Claude Code carrega o inglês.

O Handrail é um plugin público de skills, com licença MIT. Até a 1.0.0 se chamava `engineering-playbook` e tinha 40
skills. É empacotado como marketplace de um plugin só, para o diretório de plugins da Anthropic. A raiz do repositório é
o marketplace e o plugin fica em `plugins/handrail/`. Tudo aqui é público: nunca escreva caminhos privados, e-mails,
credenciais ou dados da empresa (`tests/test_plugin_structure.py` procura os padrões mais comuns).

## Escopo

Seis skills para os erros de segurança e de dados que agentes de código cometem enquanto escrevem código:
`access-control-design`, `llm-feature-security`, `change-risk-review`, `dependency-intake`, `schema-change-safety` e
`evidence-for-done`. Elas agem na hora do desenho e da escrita. O pacote não faz varredura de código pronto (isso é do
`/security-review`, do claude-security e do security-guidance) nem ensina o ciclo geral de desenvolvimento (planejar,
revisar, simplificar, worktrees, agentes em paralelo), que o Claude Code já faz nativamente. Uma skill nova só entra se
passar pelo mesmo critério: erro de segurança ou de dados que custa caro, nada nativo que cubra e nenhum plugin listado
que já faça o mesmo. As skills de release e de incidentes ficaram guardadas na branch local `parked/ops-skills`. A auditoria de 2026-12-09 e a
pesquisa de segurança de 2026-12-14 que definiram esse escopo estão em `reference/audit/`, ignorada pelo git e só local.

## Estrutura

```
.claude-plugin/marketplace.json        marketplace; source "./plugins/handrail"
plugins/handrail/                      O PLUGIN: a única pasta que o diretório revisa
  .claude-plugin/plugin.json           manifesto (campos da listagem, "icon": "./.claude-plugin/icon.png")
  .claude-plugin/icon.png              ícone, onde o diretório procura (fica fixo depois do primeiro envio)
  README.md, LICENSE, NOTICE.md        README da listagem, licença, créditos e licenças dos projetos de origem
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
3. **A pasta do plugin só tem `.md`, `.json`, `.png` e um `LICENSE`.** O diretório recusa extensões
   desconhecidas como `LICENSE.upstream`; as licenças dos projetos de origem ficam no `NOTICE.md`. Nada de scripts, hooks, servidores MCP, linhas
   `#!`, arquivos chamados `CLAUDE.md` ou `AGENTS.md`, nem texto mandando instalar código. A verificação automática do
   diretório procura palavras em toda a pasta do plugin, inclusive no README e no `plugin.json`: passos de instalação,
   comandos de download e de shell, nomes de gerenciadores de pacotes, `$VARIAVEIS` e nomes de arquivos de
   configuração ou de segredos são recusados mesmo quando inofensivos (recusa de um plugin irmão em 2026-12). Cite o
   ecossistema, não a ferramenta. A recusa da 2.0.4 acrescentou nomes de hooks, nomes de arquivos de instrução de
   agente e caminhos de configuração, opções de linha de comando e comandos com barra, endereços IP, códigos de
   caractere, nomes com cara de código, chaves de configuração de gerenciadores, nomes de cabeçalho e de função em
   trechos de código e links fora do formato `[texto](destino)`. Descreva controles em palavras; SQL em trecho de
   código pode. A linha `/plugin install` fica só no README da raiz. `test_no_terms_the_directory_check_flags`
   garante isso.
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
- 2.0.0 (2026-12-10, branch `release/2.0.0`): reescrita de 40 para 6 skills, troca do nome para Handrail e
  foco em segurança desde 2026-12-14. Ainda não foi
  enviada ao diretório; o nome do plugin não muda mais depois do primeiro release.
- 2.0.1 (2026-12-14): repositório renomeado para `marcanacleto/handrail` e manifesto antigo da 1.0.0 removido da raiz.
- 2.0.2 (2026-12-14): correções para o envio (ícone declarado, texto de privacidade, `evidence-for-done` mais
  restrita).
- 2.0.3 (2026-12-14): texto do plugin sem as palavras que a verificação do diretório barra.
- 2.0.4 (2026-12-14): correções da validação do portal (licenças no NOTICE, ícone em `.claude-plugin/`, descrições
  entre aspas).
- 2.0.5 (2026-12-14): segunda passada para a verificação do diretório (identificadores, arquivos de agente,
  hooks, opções).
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
