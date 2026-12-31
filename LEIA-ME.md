# Painel do Sober e Mocktail

**Este projeto foi feito 100% no vibecode.**

Abra **Painel do Sober e Mocktail** pelo menu de aplicativos ou execute `painel-sober`. As abas mostram os clientes disponíveis no Flatpak. Cada um tem seu próprio perfil. O painel lembra a última aba usada.

## Esticar a imagem

1. Feche o jogo e escolha a aba **Sober** ou **Mocktail**.
2. Ative **Gamescope**. Para começar, escolha **800 × 600** ou **1152 × 864** no jogo, a saída **Auto**, **Tela cheia** e **Esticar**.
3. Clique em **Testar tela**. A foto tem um círculo à esquerda e marcas nos quatro cantos. Em uma tela 16:9, o círculo de uma imagem 4:3 deve ficar oval, com os quatro cantos visíveis. Clique ou pressione Esc para sair. O teste fecha sozinho depois de 12 segundos.
4. Clique em **Iniciar Sober** ou **Iniciar Mocktail**. Para aplicar novos ajustes durante uma sessão, feche o jogo e abra de novo pelo painel.

| Escala | Resultado |
| --- | --- |
| Esticar | Preenche toda a saída e altera as proporções, sem cortar a imagem. |
| Manter proporção | Mostra a cena inteira com barras quando necessário. |
| Cortar | Preserva a proporção e corta o excesso das bordas. |

Na prévia, segure o botão esquerdo sobre a foto para vê-la inteira, sem a escala do jogo. Solte para voltar à simulação. O painel usa uma cópia local chamada `previa.jpg`.

Para perceber a diferença, escolha resoluções com proporções diferentes. Em 1600 × 900, uma imagem de 1152 × 864 fica 33% mais larga em relação à altura. A imagem é escalada pelo Gamescope. Elementos e barras desenhados pelo próprio jogo fazem parte da imagem.

## Tela e FPS

- **Frequência** define os Hz da tela virtual. A opção automática acompanha o monitor. O desempenho real também depende do hardware e do jogo.
- O filtro **Linear** suaviza a imagem. **Vizinho mais próximo** preserva contornos de pixels. O painel também oferece FSR, NIS e, nas versões compatíveis do Gamescope, Pixel e SGSR. Em **Opções → Tela e FPS**, ajuste a nitidez de FSR, NIS e SGSR de 0 (máxima) a 20 (mínima). O teste usa o filtro real.
- O **Limite de FPS no jogo** vale com o Gamescope ligado. Use 0 para deixar o jogo controlar o limite. O Gamescope usa divisores inteiros em telas com frequência fixa. Por exemplo, a 75 Hz, pedir 60 FPS pode resultar em 75 FPS. O Mocktail também recebe o limite solicitado diretamente. O campo **FPS em segundo plano** vale quando outra janela está em foco.
- **MangoHud** mostra as estatísticas do jogo pelo `mangoapp`. A opção fica disponível quando o programa e a integração com o Gamescope estão instalados.
- **Redefinir tela** restaura a imagem e os controles da aba atual, preservando a instalação e as escolhas de GameMode.

## Mouse e teclado

O Gamescope usa uma sessão privada de XWayland. Com **Usar o teclado da área de trabalho**, o painel copia o mapa de teclas e os acentos para essa sessão se houver `xkbcomp` e um display X11 local. As permissões de exibição do Flatpak se aplicam só a essa execução.

A sensibilidade de 100% mantém a velocidade original. O controle de cursor define o tempo de inatividade antes de ocultá-lo. **Capturar teclado** envia os atalhos para o Gamescope. Use **Super + G** para alternar a captura do teclado.

Se a câmera travar ao segurar o botão direito ou usar Shift Lock, abra **Opções → Mouse e teclado** e ative **Forçar captura do mouse**. Feche o jogo e inicie de novo pelo painel. Novos perfis do Mocktail já vêm com essa opção ligada. Se o ponteiro ficar preso até no menu, desative a opção e reinicie o jogo.

## GameMode

- **Sober** usa a preferência nativa `enable_gamemode`, compartilhada com o atalho original e com as duas instalações. Feche o Sober antes de alterá-la. O painel valida o arquivo e salva uma cópia antes de alterar o valor.
- **Mocktail** segue a configuração original até você mudar a caixa GameMode. Para voltar ao comportamento original, marque **Opções → GameMode → Seguir a configuração do Mocktail**. O painel passa os ajustes na inicialização e mantém o `config.yaml` intacto.
- **Aplicar também ao Gamescope** executa o compositor com `gamemoderun` quando GameMode e Gamescope estiverem ativos. Desmarque para deixar o cliente cuidar do GameMode sozinho.
- **Testar GameMode** inicia um processo por dois segundos e consulta o serviço pelo D-Bus para verificar o registro.
- **Ajustes gerais** permite selecionar o perfil de CPU disponível, a prioridade de disco e o bloqueio do descanso da tela. Esses ajustes valem para **todos os jogos que usam o GameMode nesta conta Linux**. Feche os jogos antes de clicar em **Aplicar a todos os jogos**. A opção **Herdar do sistema** remove a escolha pessoal daquele campo.

## Arquivos e solução de problemas

**Comando** mostra a linha de execução e o último registro da aba. Se o cliente não abrir, tente o filtro Linear ou desligue o Gamescope para testar a inicialização normal. Os registros podem conter informações pessoais. Revise antes de compartilhá-los.

| Local padrão | Conteúdo |
| --- | --- |
| `~/.config/painel-sober/` | `painel.json` do Sober, `mocktail.json` e a última aba em `ultimo-cliente` |
| `~/.local/state/painel-sober/` | Registros `ultima-execucao.log` e `mocktail.log`, cópias `config-sober.anterior.json` e `gamemode.ini.anterior` quando há um arquivo anterior |
| `~/.config/gamemode.ini` | Preferências gerais do GameMode, gravadas apenas após confirmação |

Os caminhos seguem as variáveis XDG quando definidas. Para instalar ou atualizar, extraia o pacote e rode `bash instalar.sh` sem sudo. Você também pode testar com `python3 painel.py`.

Para remover só o painel, apague a pasta `~/.local/share/painel-sober`, o link `~/.local/bin/painel-sober`, o atalho `~/.local/share/applications/local.sober.Painel.desktop` e o ícone `~/.local/share/icons/hicolor/scalable/apps/local.sober.Painel.svg`. Isso preserva os dois aplicativos e suas preferências.

## Licença

Você pode usar, modificar e distribuir o código do painel conforme a [licença MIT](LICENSE), inclusive para fins comerciais. Mantenha o aviso de direitos autorais e a licença nas cópias ou partes substanciais que distribuir. A foto de prévia e suas reproduções nas capturas de tela ficam fora dessa licença.
