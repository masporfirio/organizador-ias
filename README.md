# Organizador IAs

[![Licença Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

Skill independente para organizar trabalhos de seis assistentes de IA no macOS. O [guia da skill](SKILL.md) explica onde guardar projetos, entregas, resumos e skills, como nomear downloads e como evitar versões paralelas.

## Uso no Codex

Crie uma pasta nova chamada `organizador-ias` em `~/.codex/skills/` ou na pasta de skills da sua instalação. Copie para ela `SKILL.md`, `agents/`, `scripts/`, `LICENSE` e `NOTICE`. Se já existir uma instalação, compare as versões antes de substituí-la. Em uma nova sessão, experimente o pedido abaixo.

> Use $organizador-ias para conferir minhas pastas e o índice sem alterar arquivos. Indique o que foi verificado e o que ficou pendente.

## Auditoria local

Na raiz do repositório, com Python 3.9 ou posterior, execute o comando abaixo. Não há dependências externas.

```sh
python3 -IB scripts/auditar.py
```

O script lê a estrutura de `~/Documents/IAs`, o guia, o índice e os registros em `~/Library/Application Support/OrganizadorIAs`. O aplicativo que produz esses registros e copia downloads é separado e não está incluído. Sem ele, o guia continua útil e o auditor sinaliza a falta de evidências.

| Opção | Leitura adicional |
|---|---|
| `--verificar-atalhos` | Metadados dos destinos na pasta pessoal, sem percorrer seu conteúdo |
| `--verificar-copias` | Conteúdo dos arquivos regulares em `Recebidos` para comparar SHA-256 e inode com o estado registrado |
| `--home DIRETORIO` | Usa a pasta pessoal indicada como base, inclusive em testes |

O relatório JSON mostra contagens, horário e avisos. Um valor nulo indica uma verificação omitida ou indisponível. O código de saída é 0 quando os controles executados passam e 1 quando há avisos. O script não move conversas, não corrige arquivos e não envia dados pela rede.

## Testes

Execute `python3 -IB tests/test_auditoria.py` para testar em uma árvore temporária com dados fictícios. Os testes cobrem cópias ausentes ou alteradas, atalhos, proteção de diretórios, consistência do índice e leitura do último ciclo.

## Contribuições

Para relatar um problema, [abra uma issue](https://github.com/masporfirio/organizador-ias/issues) com os passos para reproduzi-lo e o resultado esperado. Use dados fictícios e remova caminhos pessoais, credenciais e registros privados.

Para propor melhorias, envie um pull request com uma breve descrição da mudança. Se alterar o auditor, inclua um teste para o comportamento novo e execute a suíte de testes antes do envio.

## Autoria e licença

Projeto original de [Marcelo Porfirio](https://github.com/masporfirio), desenvolvido com auxílio de ferramentas de inteligência artificial. O [repositório original](https://github.com/masporfirio/organizador-ias) mantém o histórico do trabalho.

Copyright 2026 Marcelo Porfirio. A skill, o auditor, os testes e a documentação são distribuídos sob a [licença Apache 2.0](LICENSE), que permite uso pessoal e comercial, modificação e redistribuição.

Ao redistribuir a skill, inclua a licença e preserve os avisos de atribuição aplicáveis do [NOTICE](NOTICE). Se distribuir arquivos modificados, indique as alterações de forma destacada nesses arquivos. Consulte a seção 4 da licença para conhecer as condições completas.

Este projeto é independente e não tem vínculo oficial com os fornecedores das ferramentas mencionadas. As marcas pertencem aos respectivos titulares.
