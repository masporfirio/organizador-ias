# Organizador IAs

[English](README.md) · **Português (Brasil)** · [Deutsch](README.de.md)

[![Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE) [![macOS checks](https://github.com/masporfirio/organizador-ias/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/masporfirio/organizador-ias/actions/workflows/ci.yml) [![CodeQL](https://github.com/masporfirio/organizador-ias/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/masporfirio/organizador-ias/actions/workflows/codeql.yml)

A skill serve para **qualquer tipo de IA, seja uma, duas ou mais**. Organize arquivos de assistentes de conversa, modelos locais, agentes de programação ou geradores de mídia. Você pode usar só as regras, executar o auditor de leitura ou compilar o aplicativo opcional para macOS.

**Primeira visita?** [Baixe o projeto](#5-download-pelo-github) e [execute os testes de exemplo](#11-auditoria-e-interpretação-dos-resultados). Para experimentar, você não precisa do Codex, de arquivos pessoais ou de um serviço em segundo plano.

[Configurar o aplicativo macOS](#aplicativo-opcional-para-macos) · [Instalar só a skill](#6-instalação-no-codex) · [Segurança](SECURITY.md) · [Histórico de alterações](CHANGELOG.md)

**Sumário**

1. [Objetivo](#1-objetivo)
2. [Funcionalidades](#2-funcionalidades)
3. [Ferramentas compatíveis](#3-ferramentas-compatíveis)
4. [Requisitos](#4-requisitos)
5. [Download pelo GitHub](#5-download-pelo-github)
6. [Instalação no Codex](#6-instalação-no-codex)
7. [Criação da estrutura de pastas](#7-criação-da-estrutura-de-pastas)
8. [Configuração das suas IAs](#8-configuração-das-suas-ias)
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
| [SKILL.md](SKILL.md) · [agents](agents/openai.yaml) | Orienta o Codex e oferece um pedido de exemplo. |
| [auditar.py](scripts/auditar.py) | Lê as pastas e compara entradas selecionadas com o índice e o estado salvo. |
| [Testes](tests/test_auditoria.py) | Simulam estruturas válidas e falhas em pastas temporárias. |
| [Aplicativo macOS](app/) | Copia arquivos elegíveis, mantém o índice, recupera cópias ausentes e preserva versões diferentes. [Instalação](#aplicativo-opcional-para-macos) |


## 3. Ferramentas compatíveis

Use a skill nativa no Codex. Em qualquer outra IA, cole as regras do capítulo 8 como instruções ou prompt. O suporte nativo a skills depende do cliente. O aplicativo trabalha com nomes de arquivos e dispensa conta de IA e API. As seis ferramentas abaixo são exemplos padrão. Você pode escolher apenas uma ou usar seus próprios nomes.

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

### Aplicativo opcional para macOS

#### Imagem de disco para macOS 13 ou superior · Apple Silicon e Intel

**Somente em rascunho.** O Gatekeeper rejeitou esta beta com assinatura local. O download público aguarda assinatura Developer ID e notarização pela Apple. Mantenha as proteções do macOS ativas. Consulte a disponibilidade em [GitHub Releases](https://github.com/masporfirio/organizador-ias/releases).

Para uma **instalação nova** com uma versão verificada, o DMG já inclui o Python. Você não precisa compilar, instalar o Python ou ter uma conta do Codex.

A prévia local da beta 2 usa um idioma compatível do macOS e lembra a escolha feita no menu de idiomas. O inglês é o padrão caso nenhum idioma seja compatível. **Arquivos organizados** conta os arquivos visíveis diretamente nas pastas `Recebidos` das IAs configuradas, incluindo versões salvas. Pastas e atalhos ficam de fora. **Última execução** mostra apenas as mudanças daquela rodada. Ao executar novamente, o total pode continuar igual com zero novas cópias.

1. Baixe o `.dmg` universal e o arquivo `.sha256` da mesma versão. No Terminal, entre na pasta de download e execute `shasum -a 256 -c Organizador-IAs-1.1.0-beta.2-universal.dmg.sha256`. Continue somente se aparecer `OK`.
2. Abra a imagem, arraste **Organizador IAs** para **Aplicativos**, ejete o disco e abra a cópia instalada. Se já existir um aplicativo ou perfil, pare e preserve a instalação. Cancele qualquer pedido de substituição.
3. Digite o nome de uma, duas ou mais IAs, separando os nomes por vírgula, como `LocalAI, ChatGPT`. Marque a opção adicional apenas se quiser atalhos para projetos e skills e cópias elegíveis do Codex e Claude. **Configurar** cria o perfil e as pastas da sua conta.
4. Revise Downloads e clique em **Executar agora**. Conceda apenas o acesso pretendido. Confira o último resultado e `~/Documents/IAs`. Com LocalAI ativo, teste um arquivo `LocalAI-Chat-Sample.md` em Downloads. Espere 60 segundos e execute novamente. Confira a cópia em `LocalAI/Chats/Recebidos` e o original em Downloads.
5. Depois de um resultado `OK`, **Ativar agendamento** ativa a execução no login e a cada cinco minutos. **Desativar agendamento** desativa o agendamento. **Concluir** fecha a janela. Desative o agendamento antes de remover o aplicativo. Preserve o perfil e os arquivos originais.

#### Alternativa para desenvolvedores · compilar o código-fonte

Os passos a seguir se aplicam apenas à versão compilada pelo Terminal, que funciona em segundo plano sem janela. Use uma conta comum e uma instalação nova. Veja como gerar o DMG em [packaging](packaging/).

**1. Confira os requisitos.** No Terminal, na raiz do repositório, confira o Swift e o `/usr/bin/python3` versão 3.9 ou posterior das ferramentas de linha de comando da Apple. Se faltarem, use `xcode-select --install` e repita as verificações. A suíte completa compila um aplicativo temporário e simula o agendamento com dados fictícios.

```sh
xcrun --find swiftc
/usr/bin/python3 --version
/usr/bin/python3 -IB -m unittest discover -s tests
```

**2. Escolha um único comando.** O instalador cria as pastas selecionadas, `Compartilhados` e um perfil local. A sincronização fica desligada. Para apenas compilar, use `/usr/bin/python3 -IB app/manage.py build`. Isso gera `build/Organizador IAs.app` sem criar um perfil.

| Seleção | Terminal |
|---|---|
| Uma IA personalizada | `/usr/bin/python3 -IB app/manage.py install --tools LocalAI` |
| Duas IAs | `/usr/bin/python3 -IB app/manage.py install --tools ChatGPT LocalAI` |
| Três ou mais | `/usr/bin/python3 -IB app/manage.py install --tools LocalAI Studio-Art Codex` |
| Seis padrões | `/usr/bin/python3 -IB app/manage.py install` |

Escolha nomes distintos de 1 a 48 letras ASCII ou dígitos, com hífens simples opcionais entre grupos. Evite `Arquivo`, `Compartilhados`, `IAs`, `Recebidos`, categorias, extensões e variantes dos nomes padrão. Para nomes com espaços use um apelido curto. Em ferramentas personalizadas o download precisa começar pelo nome e hífen, como `LocalAI-Chat-DNS.md`. Arquivos com dois nomes reconhecidos são ignorados. As seis ferramentas padrão também aceitam convenções antigas.

**Privacidade.** Por padrão, o aplicativo consulta o primeiro nível de Downloads e a estrutura local selecionada. Acrescente `--native` na instalação somente se quiser atalhos para projetos e skills conhecidos, incluindo `.agents/skills` compartilhado, e cópias elegíveis de saídas do Codex e pastas temporárias do Claude quando ativos. Revise as origens antes. Os filtros não detectam todo conteúdo privado. Índices locais podem revelar nomes e caminhos. Mantenha-os fora de repositórios públicos.

**3. Execute uma vez.** Confira primeiro os downloads existentes. Ao abrir, o aplicativo pode copiar arquivos elegíveis, criar atalhos se ativados e atualizar o índice. Ele encerra sem abrir janela. Autorize apenas as pastas desejadas. Confira o estado ao terminar e execute o auditor.

```sh
open -W "$HOME/Applications/Organizador IAs.app"
cat "$HOME/Library/Application Support/OrganizadorIAs/estado-app.txt"
python3 -IB scripts/auditar.py --verificar-atalhos --verificar-copias
```

`OK` indica ciclo concluído. Para `Partial` confira `ultima-execucao.json`. Para `Failed` examine `ultimo-erro-app.txt` e verifique acessos, perfil e índice. Confira a data antes de confiar em um relatório antigo. Para testar, salve um texto fictício com o prefixo ativado em Downloads, espere pelo menos 60 segundos e execute novamente. Para um exemplo `-Chat-`, verifique o original e a cópia em `<Tool>/Chats/Recebidos/`.

**4. Agendamento opcional.** Após um teste manual bem-sucedido, `/usr/bin/python3 -IB app/manage.py enable` registra um LaunchAgent por usuário para iniciar no login e a cada cinco minutos. Confira com `launchctl print "gui/$(id -u)/local.organizador-ias"`. Antes de desinstalar, desative o agendamento desta instalação com `/usr/bin/python3 -IB app/manage.py disable`. O uso manual dispensa o agente.

| Dentro de cada ferramenta | Finalidade | Exemplo |
|---|---|---|
| `Projetos/` | Trabalho contínuo | `Projetos/Rede-Lab/` |
| `Trabalhos/` | Entregas avulsas | `Trabalhos/Guia-DNS.pdf` |
| `Chats/` | Resumos curtos | `Chats/Chat-DNS-2026-01-15.md` |
| `Skills/` | Skills próprias ou atalhos | `Skills/revisao/` |

**Estrutura manual.** Pule este bloco se usar o instalador acima. No Finder, crie somente as ferramentas escolhidas e quatro categorias por ferramenta. Para uma estrutura nova, também pode ajustar a linha `for tool in` e executar o bloco inteiro. Ele para se `IAs` existir.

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

Espere quatro categorias por IA e uma pasta `Compartilhados`. Uma IA gera 4 categorias, duas geram 8 e seis geram 24. Apenas o aplicativo gera índice e estado.

## 8. Configuração das suas IAs

1. Escolha sua IA. A tabela traz seis exemplos. Nas demais, use o campo de instruções ou um prompt na conversa. Guarde uma cópia privada das regras atuais antes de editar.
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

**Downloads.** Use no nome real do arquivo uma única ferramenta e uma categoria. Preserve as palavras-chave em português mesmo em arquivos em outros idiomas. Com o aplicativo opcional, espere as cópias abaixo. Sem ele, organize manualmente após verificar versões existentes.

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

O auditor lê `tools.json` na pasta de suporte do aplicativo. Sem perfil assume os seis padrões. Para uma estrutura personalizada use `python3 -IB scripts/auditar.py --tools LocalAI Studio-Art`. Um subconjunto pode divergir do índice completo. Com seis IAs, preservamos `pastas_de_24` por compatibilidade.

**Exemplo parcial com seis ferramentas sem o aplicativo**

```json
{
  "pastas_encontradas": 24,
  "pastas_esperadas": 24,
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
| `pastas_encontradas` / `pastas_esperadas` / `compartilhados` | Quantidades acessíveis e esperadas de categorias e disponibilidade da pasta compartilhada. |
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

3. **Com o aplicativo opcional**, mantenha o original elegível no primeiro nível de Downloads. A configuração de referência aguarda pelo menos 60 segundos após a modificação e roda a cada cinco minutos com a sessão ativa. Confira após o próximo ciclo elegível. Conteúdo diferente pode gerar sufixos com 12 ou 24 caracteres do hash e depois um número como `-2`.
4. **Sem o aplicativo**, copie pelo Finder uma origem verificada para um nome livre na categoria desejada. Cancele qualquer substituição. Reabra a cópia e compare os hashes. O auditor não restaura arquivos nem registra cópias manuais. Nunca edite o índice ou o estado para ocultar um aviso.

## 13. Segurança e privacidade

Os testes automáticos usam dados temporários. [Verifique a origem do código](SECURITY.md#verify-the-source) ou [relate uma vulnerabilidade em particular](https://github.com/masporfirio/organizador-ias/security/advisories/new). A imagem de teste é descartada. O DMG continua em rascunho.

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

Retire apenas a pasta `organizador-ias` instalada manualmente do diretório de skills. Reinicie o Codex e confira a lista. Remova apenas as regras que adicionou no capítulo 8. Preserve `~/Documents/IAs`, os projetos originais e as demais skills. O aplicativo opcional mantém seu próprio agendamento.

**Aplicativo.** Se o agendamento estiver ativo, desative-o primeiro. Faça backup de `~/Library/Application Support/OrganizadorIAs`, `~/Documents/IAs` e do aplicativo. Para atualizar esta versão pública, compile em uma cópia nova do repositório, guarde o pacote antigo fora de Aplicativos e copie o novo para `~/Applications/Organizador IAs.app`. Execute uma vez e confira antes de reagendar. Para desinstalar, retire o aplicativo público de Aplicativos. Preserve os dados e projetos originais. Remover a skill por si só não interrompe o aplicativo.

## 16. Autoria, licença e contribuições

Copyright 2026 [Marcelo Porfirio](https://github.com/masporfirio) · [Repositório original](https://github.com/masporfirio/organizador-ias)

Desenvolvido com auxílio de ferramentas de IA. O projeto é independente e não tem vínculo oficial com os fornecedores mencionados. As marcas pertencem aos respectivos titulares.

A [licença Apache 2.0](LICENSE) permite usar e modificar o aplicativo, a skill, o auditor, os testes e a documentação, inclusive para fins comerciais. Ao redistribuir, inclua a licença, preserve os créditos aplicáveis do [NOTICE](NOTICE) e identifique com destaque os arquivos modificados. Consulte as condições completas na [seção 4](https://www.apache.org/licenses/LICENSE-2.0).

[Abra uma issue](https://github.com/masporfirio/organizador-ias/issues) com dados fictícios, passos para reproduzir e resultado esperado. No pull request, descreva a alteração, adicione testes para novos comportamentos e execute a suíte. Mantenha os três manuais sincronizados.
