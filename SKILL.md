---
name: organizador-ias
description: "Organizar ou auditar a árvore local ~/Documents/IAs no macOS, escolher o destino de entregas e conferir atalhos, índice, cópias ausentes e conflitos do Organizador IAs para seis assistentes. Use em pedidos sobre essa organização de arquivos, não para mover conversas internas dos aplicativos."
---

# Organizador IAs

Use a árvore local para localizar trabalhos existentes, planejar novas entregas e verificar o funcionamento do organizador. A skill inclui um auditor de leitura. O aplicativo que monitora Downloads é um componente separado e opcional.

## Antes de agir

1. Identifique a ferramenta de origem e o escopo do pedido. Respeite permissões, pastas de saída obrigatórias, confidencialidade e convenções do projeto.
2. Em diagnósticos, mantenha tudo em leitura. Não execute a sincronização para descobrir o que ela faria. Não acesse `IAs/Arquivo`, inclusive por atalhos.
3. Procure primeiro o projeto no índice e nas pastas autorizadas. Verifique o destino real de atalhos antes de usá-los. Editar o conteúdo de um atalho altera o original. Se houver projetos homônimos, diferencie os caminhos e confirme o destino quando houver dúvida.
4. Antes de uma reorganização com risco de perda, registre o inventário e verifique um backup privado fora da árvore alterada. Não exclua originais, substitua versões importantes ou mova históricos, configurações e instalações nativas para fins de organização.

## Destinos

A raiz padrão é `~/Documents/IAs`. Cada uma das pastas `ChatGPT`, `Codex`, `Gemini`, `Antigravity`, `Claude` e `Claude-Code` tem quatro categorias.

| Finalidade | Caminho relativo à raiz |
|---|---|
| Projeto novo de uma ferramenta | `<IA>/Projetos/<Nome>/` |
| Entrega avulsa | `<IA>/Trabalhos/<Assunto>/` |
| Resumo local de decisões e próximos passos | `<IA>/Chats/Chat-<Assunto>-AAAA-MM-DD.md` |
| Skill pessoal ou atalho para uma instalação nativa | `<IA>/Skills/<nome>/` |
| Projeto novo de várias ferramentas | `Compartilhados/<Nome>/` |

- Para uma estrutura nova, crie apenas os diretórios solicitados em um local autorizado, sem substituir itens. Compartilhados é uma pasta local e não concede acesso a outras pessoas.
- Mantenha uma única pasta de trabalho por projeto. Para um projeto externo, se necessário e permitido, use um atalho em vez de uma cópia paralela. Em documentação nova, separe `Fontes`, `Rascunhos` e `Entregas` quando útil. Em repositórios siga a estrutura existente.
- Salve diretamente quando houver escrita autorizada. Se criar subpastas estiver fora do pedido, use uma pasta existente adequada. Preserve nomes técnicos, inclusive `SKILL.md`. Não passe por Downloads só para acionar o organizador.
- Registre conversas úteis por síntese curta, incluindo decisões, verificações, pendências e próximo passo. Exclua segredos, dados sensíveis, transcrições completas e conteúdo privado de terceiros. Não gere resumos de conversas triviais.

## Downloads e versões

Quando o aplicativo local estiver instalado, use no nome real do download o padrão `<IA>-<Categoria>-<Assunto>[-AAAA-MM-DD].ext`. Mantenha o nome completo de uma única ferramenta e a categoria imediatamente depois. Use hífens e preserve a extensão. Evite referências a outras IAs no assunto.

| Exemplo fictício | Destino esperado abaixo da raiz |
|---|---|
| `ChatGPT-Projeto-Estudos.zip` | `ChatGPT/Projetos/Recebidos/` |
| `Codex-Trabalho-Roteamento.pdf` | `Codex/Trabalhos/Recebidos/` |
| `Claude-Code-Skill-Revisao.zip` | `Claude-Code/Skills/Recebidos/` |
| `Claude-Chat-Redes-2026-01-15.md` | `Claude/Chats/Recebidos/` |

O organizador local examina arquivos no primeiro nível de Downloads. Na configuração de referência, aguarda pelo menos 60 segundos de estabilidade e roda a cada cinco minutos com a sessão ativa. Arquivos vazios, executáveis, temporários, links, formatos incompatíveis, origens ambíguas e nomes com indícios de credenciais podem ser ignorados. O filtro não garante privacidade. Em saídas locais do Codex em `output` ou `outputs`, use `Chat-` e `Skill-` para resumos e pacotes. Mantenha skills instaladas no local nativo.

Se uma cópia faltar, confira a origem, elegibilidade, tempo, acesso e último ciclo. A recuperação depende da origem disponível. Procure versões com sufixos de 12 ou 24 caracteres do SHA-256 e números adicionais. Preserve conteúdos diferentes. Valide o hash completo e a independência da cópia antes de confirmar. Não use apenas a semelhança dos nomes. Não edite o índice ou o estado para forçar uma recuperação.

## Auditoria

Com autorização para ler a árvore e os registros do organizador, execute na pasta desta skill com Python 3.9 ou posterior.

```sh
python3 -IB scripts/auditar.py
```

O auditor confere as pastas, compara o inventário com o índice e verifica a última execução. Adicione `--verificar-atalhos` se puder consultar metadados dos destinos na pasta pessoal, e `--verificar-copias` se puder ler os arquivos de Recebidos para calcular os hashes. Use `--home` apenas para indicar outra pasta pessoal autorizada ou um cenário de teste. O resultado em JSON contém contagens e avisos. Código de saída 0 indica que os controles executados passaram e 1 indica pendências ou verificação incompleta.

Se necessário, confira o agendamento local com `launchctl print "gui/$(id -u)/local.organizador-ias"`. Um processo periódico pode estar ocioso entre ciclos. Compare o intervalo, o horário e a saída anterior. Se um ciclo estiver em curso, repita a leitura após a conclusão. Teste mudanças de regras com dados fictícios isolados do ambiente real.

Diferencie resultados confirmados, verificações omitidas e bloqueios. Um atalho válido não é backup. O índice cobre apenas entradas selecionadas. O teste de hashes compara cópias com o estado salvo e não garante que as origens ainda existam. A organização local não comprova a associação de conversas a projetos nos serviços online.
