# Painel do Sober

**Este projeto foi feito 100% no vibecode.**

Abra **Painel do Sober** pelo menu de aplicativos ou execute `painel-sober`. Os ajustes de tela valem quando o jogo é iniciado pelo painel. O atalho original do Sober continua disponível.

## Esticar a imagem

1. Feche o Sober se ele já estiver aberto.
2. Deixe **Gamescope** ligado. Selecione **1152 × 864** ou **1024 × 768** no jogo, a saída **Auto**, **Tela cheia** e **Esticar**.
3. Clique em **Testar tela**. A foto tem um círculo à esquerda e marcas nos quatro cantos. Se a tela for 16:9, o círculo de uma imagem 4:3 ficará oval, com os quatro cantos visíveis. Clique ou pressione Esc para sair. O teste fecha sozinho depois de 12 segundos.
4. Clique em **Iniciar Sober**. Para experimentar outros ajustes, feche o Sober e inicie novamente pelo painel.

| Escala | Resultado |
| --- | --- |
| Esticar | Preenche toda a saída e altera as proporções, sem cortar a imagem. |
| Manter proporção | Mostra a cena inteira com barras quando necessário. |
| Cortar | Preserva a proporção e corta o excesso das bordas. |

Na prévia, segure o botão esquerdo sobre a foto para vê-la inteira, sem a escala do jogo. Solte para voltar à simulação. O painel usa uma cópia local chamada `previa.jpg`.

Para perceber a diferença, escolha resoluções com proporções diferentes. Em 1600 × 900, uma imagem de 1152 × 864 fica 33% mais larga em relação à altura. A imagem é escalada pelo Gamescope. Elementos e barras desenhados pelo próprio jogo fazem parte da imagem.

## Outras opções

- **Frequência** define a frequência da tela virtual. A opção **Automática** segue o monitor. O desempenho real também depende do jogo e do hardware.
- **GameMode** altera a preferência nativa do Sober para as duas instalações e, quando o Gamescope está ligado, também controla o uso de `gamemoderun` no compositor. Para mudar o GameMode, feche o Sober. O painel valida o JSON e faz uma cópia da versão anterior antes de trocar o valor de `enable_gamemode`. Esse ajuste vale também para os outros atalhos do Sober.
- Em **Opções**, escolha o Flatpak do usuário ou do sistema, o limite em segundo plano, o modo de captura do mouse ou a cópia do teclado da área de trabalho. **Redefinir tela** restaura o perfil de imagem e preserva a instalação escolhida e o GameMode.
- **Comando** mostra a linha de execução e dá acesso ao último registro local. Se o Sober falhar, experimente o filtro linear ou desative o Gamescope para testar a abertura normal.
- Quando o Gamescope está ligado, o Sober usa o XWayland da sessão de jogo. O painel copia o layout de teclado da área de trabalho ao iniciar se o XWayland e o `xkbcomp` estiverem disponíveis. As permissões de exibição usadas pelo Flatpak valem somente para essa execução.

## Arquivos e instalação

O painel guarda as opções em `~/.config/painel-sober/painel.json`. O registro e a cópia anterior da configuração nativa ficam em `~/.local/state/painel-sober/`. Os caminhos seguem as variáveis XDG se estiverem definidas.

Para reinstalar, extraia o pacote e execute `bash instalar.sh` dentro da pasta. Não é preciso usar sudo. Em CachyOS, o painel usa Python 3, python-gobject, python-cairo, gtk4, flatpak, gamescope, gamemode e xorg-xkbcomp. O Sober deve estar instalado pelo Flatpak como `org.vinegarhq.Sober`. Também é possível executar `python3 painel.py` diretamente da pasta extraída.

Para remover só o painel, apague a pasta `~/.local/share/painel-sober`, o link `~/.local/bin/painel-sober`, o atalho `~/.local/share/applications/local.sober.Painel.desktop` e o ícone `~/.local/share/icons/hicolor/scalable/apps/local.sober.Painel.svg`. Isso preserva o Sober e suas preferências.

## Licença

Você pode usar, modificar e distribuir o código do painel conforme a [licença MIT](LICENSE), inclusive para fins comerciais. Mantenha o aviso de direitos autorais e a licença nas cópias ou partes substanciais que distribuir. A foto de prévia e suas reproduções nas capturas de tela ficam fora dessa licença.
