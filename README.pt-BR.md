# Organizador IAs

[English](README.md) · **Português (Brasil)** · [Deutsch](README.de.md)

[![Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

Uma skill do Codex e um auditor em Python para organizar arquivos de seis assistentes de IA no macOS. Localize um projeto existente, escolha onde salvar uma entrega ou confira a estrutura em `~/Documents/IAs` sem alterar os arquivos.

**Primeira visita?** [Baixe o projeto](#5-download-pelo-github) e [execute os testes de exemplo](#11-auditoria-e-interpretação-dos-resultados). Para experimentar, você não precisa do Codex, de arquivos pessoais ou de um serviço em segundo plano.

**Sumário**

1. [Objetivo](#1-objetivo)
2. [Funcionalidades](#2-funcionalidades)
3. [Ferramentas compatíveis](#3-ferramentas-compatíveis)
4. [Requisitos](#4-requisitos)
5. [Download pelo GitHub](#5-download-pelo-github)
6. [Instalação no Codex](#6-instalação-no-codex)
7. [Criação da estrutura de pastas](#7-criação-da-estrutura-de-pastas)
8. [Configuração das seis ferramentas](#8-configuração-das-seis-ferramentas)
9. [Exemplos do dia a dia](#9-exemplos-do-dia-a-dia)
10. [Prompts prontos para copiar](#10-prompts-prontos-para-copiar)
11. [Auditoria e interpretação dos resultados](#11-auditoria-e-interpretação-dos-resultados)
12. [Recuperação de cópias e conflitos de versões](#12-recuperação-de-cópias-e-conflitos-de-versões)
13. [Segurança e privacidade](#13-segurança-e-privacidade)
14. [Solução de problemas](#14-solução-de-problemas)
15. [Atualização e desinstalação](#15-atualização-e-desinstalação)
16. [Autoria, licença e contribuições](#16-autoria-licença-e-contribuições)

## 1. Objetivo

Imagine um curso de redes com um repositório, um PDF e notas de uma conversa. Mantenha uma única pasta de trabalho para o repositório. Guarde o PDF e as notas onde possa encontrá-los. Quando outra IA participar, indique o mesmo projeto.

## 2. Funcionalidades

| Componente | Função |
|---|---|
| [SKILL.md](SKILL.md) · [agents](agents/openai.yaml) | Orienta o Codex e oferece um pedido de exemplo. As instruções originais estão em português. |
| [auditar.py](scripts/auditar.py) | Lê as pastas e compara entradas selecionadas com o índice e o estado salvo. |
| [Testes](tests/test_auditoria.py) | Simulam estruturas válidas e falhas em pastas temporárias. |

> **Aplicativo local separado.** O aplicativo que monitora Downloads, cria o índice e recupera cópias **não está incluído**. O repositório não instala serviços em segundo plano. A skill e os testes funcionam de forma independente. A auditoria completa exige registros de uma instalação compatível.

## 3. Ferramentas compatíveis

Neste fluxo, o Codex carrega o pacote. As outras cinco ferramentas podem seguir os mesmos padrões por meio de instruções ou prompts. Em qualquer idioma, mantenha os nomes exatos das pastas.

```text
~/Documents/IAs/
├── Antigravity/
├── ChatGPT/
├── Claude/
├── Claude-Code/
├── Codex/
├── Gemini/
└── Compartilhados/
```

`Claude` e `Claude-Code` têm pastas distintas. `Compartilhados` reúne trabalhos de várias ferramentas no Mac. O nome da pasta não concede permissões nem publica arquivos.

## 4. Requisitos

- **macOS** · Finder para a instalação manual e Terminal com zsh para os comandos abaixo. `~` representa sua pasta pessoal.
- **Codex** · Necessário apenas para chamar a skill. Você pode ler o guia e executar o auditor sem uma sessão do Codex.
- **Python 3.9 ou posterior** · Necessário para auditorias e testes. Basta a biblioteca padrão. Confira a versão no Terminal. Se faltar, instale o [Python para macOS](https://www.python.org/downloads/macos/) e reabra o Terminal.

```sh
python3 --version
```

## 5. Download pelo GitHub

1. Abra o [repositório original](https://github.com/masporfirio/organizador-ias) e selecione a branch `main`.
2. Selecione **Code → Download ZIP** e clique duas vezes no arquivo compactado no Finder. Veja o [guia do GitHub](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives).
3. Abra o Terminal, digite `cd` seguido de um espaço, arraste a pasta descompactada para o Terminal e pressione Return. Faça a conferência abaixo. Guarde essa pasta para testes e atualizações.

```sh
ls SKILL.md agents/openai.yaml scripts/auditar.py tests/test_auditoria.py LICENSE NOTICE
```

**Alternativa com Git.** Se tiver Git, execute uma vez na pasta onde deseja colocar o repositório. Os próximos comandos partem da raiz do repositório baixado.

```sh
git clone https://github.com/masporfirio/organizador-ias.git &&
cd organizador-ias
```

## 6. Instalação no Codex

Escolha **um** método. Para uma [skill pessoal do Codex](https://developers.openai.com/codex/skills/) nova, use `~/.agents/skills/organizador-ias/`. Se o Codex já reconhece uma cópia em `~/.codex/skills/` ou em outro local, mantenha essa instalação e consulte as [atualizações](#15-atualização-e-desinstalação).

### Finder

1. Pressione **⌘⇧G**, digite `~` e confirme. Use **⌘⇧.** para mostrar pastas ocultas. Abra ou crie `.agents` e, dentro dela, `skills`. Se o Finder recusar o ponto inicial, use o Terminal abaixo.
2. Crie `organizador-ias` dentro de `skills`. Copie `SKILL.md`, `agents/`, `scripts/`, `LICENSE` e `NOTICE` para ela com **⌘C** e **⌘V**. Cancele se o Finder oferecer substituição.

### Terminal

Execute o bloco inteiro na raiz do repositório. O último `mkdir` exige um destino novo. Pare se ocorrer algum erro.

```sh
dest="$HOME/.agents/skills/organizador-ias"
ls SKILL.md agents/openai.yaml scripts/auditar.py LICENSE NOTICE &&
mkdir -p "$HOME/.agents/skills" &&
mkdir "$dest" &&
cp -R SKILL.md agents scripts LICENSE NOTICE "$dest/" &&
cmp SKILL.md "$dest/SKILL.md" &&
cmp scripts/auditar.py "$dest/scripts/auditar.py" &&
echo OK
```

**Confira a instalação.** Abra uma nova sessão do Codex, digite `$organizador-ias` e experimente o primeiro pedido do [capítulo 10](#10-prompts-prontos-para-copiar). Se não aparecer, reinicie o Codex e verifique se `SKILL.md` está diretamente em `organizador-ias`.

## 7. Criação da estrutura de pastas

Primeiro confira `~/Documents/IAs` no Finder com **⌘⇧G**. Se já houver projetos ou links simbólicos, confira os destinos antes de criar algo. Reutilize os trabalhos existentes. Nunca siga atalhos para `IAs/Arquivo`.

| Dentro de cada ferramenta | Finalidade | Exemplo |
|---|---|---|
| `Projetos/` | Trabalho contínuo | `Projetos/Rede-Lab/` |
| `Trabalhos/` | Entregas avulsas | `Trabalhos/Guia-DNS.pdf` |
| `Chats/` | Resumos curtos | `Chats/Chat-DNS-2026-01-15.md` |
| `Skills/` | Skills próprias ou atalhos | `Skills/revisao/` |

No Finder, crie as pastas do [capítulo 3](#3-ferramentas-compatíveis) em `Documents/IAs` e as quatro categorias acima em cada ferramenta. Como alternativa, **somente para uma estrutura nova**, execute este bloco. Ele para se `IAs` já existir.

```sh
(
  set -e
  umask 077
  root="$HOME/Documents/IAs"
  mkdir "$root"
  mkdir "$root/Compartilhados"
  for tool in Antigravity ChatGPT Claude Claude-Code Codex Gemini
  do
    mkdir "$root/$tool"
    for category in Projetos Trabalhos Chats Skills
    do
      mkdir "$root/$tool/$category"
    done
  done
  echo OK
)
```

O resultado são 24 pastas de categorias e `Compartilhados`. O bloco cria apenas diretórios. Deixe a geração do índice e do estado para o aplicativo separado.

## 8. Configuração das seis ferramentas

1. Escolha uma ferramenta na tabela. Guarde uma cópia privada das instruções atuais antes de editar.
2. Troque `<TOOL>` nos dois locais pelo nome exato da pasta. Acrescente o texto às instruções existentes e salve. Se a opção não estiver disponível, cole o texto na conversa atual.

```text
Use ~/Documents/IAs/<TOOL>/ para novos trabalhos locais autorizados.
Reutilize projetos existentes. Escolha Projetos, Trabalhos, Chats ou Skills.
Para novo projeto com várias IAs, prefira ~/Documents/IAs/Compartilhados/.
Em downloads, comece o nome real do arquivo com <TOOL>- e a categoria.
Preserve originais. Não acesse IAs/Arquivo. Só confirme gravações verificadas.
```

| Pasta e guia oficial | Onde aplicar a regra |
|---|---|
| [ChatGPT](https://help.openai.com/en/articles/8096356-chatgpt-custom-instructions) | Configurações → Personalização → Instruções personalizadas → ChatGPT. Ative se solicitado. |
| [Codex](https://developers.openai.com/codex/skills/) | Instale uma vez pelo capítulo 6 e chame `$organizador-ias`. A skill já contém as regras de destino. |
| [Gemini](https://support.google.com/gemini/answer/16598625?hl=en&co=GENIE.Platform%3DDesktop) | Configurações → Inteligência pessoal → Instruções para o Gemini → Adicionar. |
| [Antigravity](https://antigravity.google/docs/rules/) | Para regras globais, acrescente ao `~/.gemini/GEMINI.md`. Confira se outras ferramentas usam o arquivo. |
| [Claude](https://support.claude.com/en/articles/10185728-use-claude-s-personalization-features) | Configurações → Seu Claude → Instruções. Em versões anteriores, procure Conta. |
| [Claude-Code](https://code.claude.com/docs/en/memory) | Acrescente ao arquivo pessoal `~/.claude/CLAUDE.md` ou ao equivalente em `CLAUDE_CONFIG_DIR`. |

**Confira em uma nova conversa.** Pergunte onde salvar um guia avulso de DNS sem criar nada. No Claude Code, espere `Claude-Code/Trabalhos/`. As instruções por si só não concedem acesso ao Mac. Os menus podem variar conforme conta e versão.

## 9. Exemplos do dia a dia

**Trabalho local.** Um laboratório compartilhado novo fica em `Compartilhados/Rede-Lab/`. Se já existir um repositório em outro local, preserve o caminho. Com permissão de escrita, salve um guia avulso diretamente em `Codex/Trabalhos/Guia-DNS.md` e reabra o arquivo para conferir.

**Downloads.** Use no nome real do arquivo uma única ferramenta e uma categoria. Preserve as palavras-chave em português mesmo em arquivos em outros idiomas. Com o aplicativo separado, espere as cópias abaixo. Sem ele, organize manualmente após verificar versões existentes.

| Download | Destino em `~/Documents/IAs/` |
|---|---|
| `ChatGPT-Projeto-Rede.zip` | `ChatGPT/Projetos/Recebidos/` |
| `Codex-Trabalho-DNS.pdf` | `Codex/Trabalhos/Recebidos/` |
| `Gemini-Chat-DNS-2026-01-15.md` | `Gemini/Chats/Recebidos/` |
| `Claude-Code-Skill-Revisao.zip` | `Claude-Code/Skills/Recebidos/` |

## 10. Prompts prontos para copiar

**Conferir as regras**

```text
Use $organizador-ias. Sem consultar meus arquivos pessoais nem fazer alterações, indique o caminho local e o nome para download de um guia avulso de DNS do Codex.
```

**Planejar um projeto compartilhado**

```text
Use $organizador-ias. Procure Rede-Lab apenas nas pastas de projetos autorizadas. Se houver várias correspondências, mostre os caminhos. Sugira um local para duas IAs. Não grave nada.
```

**Auditar registros existentes**

```text
Use $organizador-ias para conferir pastas, índice e último ciclo em modo de leitura. Separe avisos de verificações omitidas. Não sincronize, não repare nem altere permissões.
```

## 11. Auditoria e interpretação dos resultados

### Testes com dados fictícios

Na pasta do repositório, execute os oito testes. Eles criam e removem cenários temporários, incluindo atalhos quebrados e cópias ausentes. Espere `Ran 8 tests` e `OK`. Esse resultado vale apenas para os cenários testados.

```sh
python3 -IB tests/test_auditoria.py
```

### Auditoria local

Para a verificação básica execute o primeiro bloco e observe o código de saída. Use o segundo apenas com autorização para ler metadados dos destinos dos atalhos e o conteúdo dos arquivos regulares em `Recebidos`.

```sh
python3 -IB scripts/auditar.py
echo $?
```

```sh
python3 -IB scripts/auditar.py --verificar-atalhos --verificar-copias
```

`--home` recebe uma pasta pessoal autorizada que contém `Documents` e `Library`. Evite indicar a própria pasta `IAs`. O auditor procura `00-Guia.txt` e `01-Indice.txt` em `~/Documents/IAs/` e também `estado.json` e `ultima-execucao.json` em `~/Library/Application Support/OrganizadorIAs/`.

**Exemplo parcial para uma estrutura nova sem o aplicativo**

```json
{
  "pastas_de_24": 24,
  "compartilhados": true,
  "destinos_confirmados": null,
  "hashes_confirmados": null,
  "avisos": {
    "guia_indice_ou_estado_nao_verificavel": 1,
    "ultimo_ciclo_nao_verificavel": 1
  }
}
```

| JSON | Interpretação |
|---|---|
| `pastas_de_24` / `compartilhados` | Quantidade de categorias acessíveis e disponibilidade da pasta compartilhada. |
| `registros` / `ultimo_ciclo_local` | Entradas selecionadas no disco e horário da última execução registrada. |
| `atalhos` / `destinos_confirmados` | Atalhos encontrados e destinos confirmados com `--verificar-atalhos`. |
| `arquivos_recebidos` / `hashes_confirmados` | Arquivos encontrados e correspondências por inode e SHA-256 com o estado salvo usando `--verificar-copias`. |

`null` indica verificação omitida ou indisponível. Saída `0` indica controles executados sem avisos. Saída `1` com JSON indica avisos ou verificações incompletas. No exemplo, as pastas existem e faltam os registros do aplicativo. Mesmo com `avisos` vazio, a integridade de cada projeto ou backup continua fora do escopo.

## 12. Recuperação de cópias e conflitos de versões

1. **Preserve as versões.** Localize a origem e o destino, incluindo nomes com sufixos. Faça uma cópia privada antes de reparar. Se o original desapareceu, procure um backup verificado.
2. **Compare o conteúdo.** Substitua os dois caminhos de exemplo pelos arquivos reais. A primeira coluna mostra o SHA-256. Compare o valor inteiro, pois o nome e o sufixo curto não comprovam a igualdade.

```sh
shasum -a 256 "$HOME/Downloads/Codex-Trabalho-DNS.pdf" "$HOME/Documents/IAs/Codex/Trabalhos/Recebidos/Codex-Trabalho-DNS.pdf"
```

3. **Com o aplicativo separado**, mantenha o original elegível no primeiro nível de Downloads. A configuração de referência aguarda pelo menos 60 segundos após a modificação e roda a cada cinco minutos com a sessão ativa. Confira após o próximo ciclo elegível. Conteúdo diferente pode gerar sufixos com 12 ou 24 caracteres do hash e depois um número como `-2`.
4. **Sem o aplicativo**, copie pelo Finder uma origem verificada para um nome livre na categoria desejada. Cancele qualquer substituição. Reabra a cópia e compare os hashes. O auditor não restaura arquivos nem registra cópias manuais. Nunca edite o índice ou o estado para ocultar um aviso.

## 13. Segurança e privacidade

- O auditor Python trabalha localmente e não faz requisições de rede. Confira o acesso do assistente antes de compartilhar resultados em uma conversa. Oculte caminhos pessoais e nunca publique credenciais, registros privados ou históricos de conversas.
- Conceda somente o acesso necessário à verificação. Evite privilégios de administrador. Um link simbólico aponta para o original. Mantenha um backup independente e teste a restauração antes de reorganizar arquivos.
- Revise instruções e scripts antes de ativá-los. A organização local não movimenta conversas entre projetos online.

## 14. Solução de problemas

| Sintoma | Como verificar |
|---|---|
| `File exists` | Pare. Confira o destino existente e siga o capítulo 15. |
| `can't open file` | Volte à pasta descompactada e repita o `ls` do capítulo 5. |
| `pastas_ausentes_ou_inacessiveis` | Confira grafia, acesso e pasta pessoal. Categorias redirecionadas podem ser recusadas. |
| `atalhos_sem_destino` / `atalhos_nao_verificaveis` | Confira se existe o original. Destinos fora da pasta pessoal ou atrás de outros links podem ser recusados. |
| `indice_diverge_do_disco` / `indice_diverge_do_estado` | Aguarde um ciclo completo do aplicativo e compare o inventário antes de reparar. |
| `hashes_ausentes_ou_divergentes` / `arquivos_sem_correspondencia` | Siga o capítulo 12. Um novo inode após restauração pode gerar aviso mesmo com bytes idênticos. |
| `rever_horario_do_ciclo_ou_repouso` | Verifique relógio e repouso. O ciclo tem mais de 15 minutos ou está adiantado mais de um minuto. |
| `conflitos_pendentes` / `downloads_sem_acesso` | Confira permissões e gravações em andamento. Preserve as versões e repita a auditoria após o próximo ciclo. |

## 15. Atualização e desinstalação

**Atualizar**

1. Baixe uma cópia nova em outra pasta. Revise as [alterações](https://github.com/masporfirio/organizador-ias/commits/main/) e execute nessa pasta os testes do capítulo 11.
2. Localize a instalação ativa. Se for um atalho ou instalação gerenciada, use o instalador original ou a pasta de origem. Nos demais casos, faça backup de toda a skill fora das pastas de descoberta. Verifique a cópia e revise edições locais.
3. Na instalação manual, mova a skill antiga para um local privado fora dos caminhos de descoberta. Repita o capítulo 6 no mesmo destino. Se o caminho diferir do exemplo, use o Finder. Teste em uma nova sessão. Para reverter, separe a nova cópia e devolva a pasta anterior ao local original.

**Desinstalar**

Retire apenas a pasta `organizador-ias` instalada manualmente do diretório de skills. Reinicie o Codex e confira a lista. Remova apenas as regras que adicionou no capítulo 8. Preserve `~/Documents/IAs`, os projetos originais e as demais skills. O aplicativo separado mantém seu próprio agendamento.

## 16. Autoria, licença e contribuições

Copyright 2026 [Marcelo Porfirio](https://github.com/masporfirio) · [Repositório original](https://github.com/masporfirio/organizador-ias)

Desenvolvido com auxílio de ferramentas de IA. O projeto é independente e não tem vínculo oficial com os fornecedores mencionados. As marcas pertencem aos respectivos titulares.

A [licença Apache 2.0](LICENSE) permite usar e modificar a skill, o auditor, os testes e a documentação, inclusive para fins comerciais. Ao redistribuir, inclua a licença, preserve os créditos aplicáveis do [NOTICE](NOTICE) e identifique com destaque os arquivos modificados. Consulte as condições completas na [seção 4](https://www.apache.org/licenses/LICENSE-2.0).

[Abra uma issue](https://github.com/masporfirio/organizador-ias/issues) com dados fictícios, passos para reproduzir e resultado esperado. No pull request, descreva a alteração, adicione testes para novos comportamentos e execute a suíte. Mantenha os três manuais sincronizados.
