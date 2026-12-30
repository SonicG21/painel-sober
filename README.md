# Painel do Sober

**Este projeto foi feito 100% no vibecode.**

Um painel para jogar Roblox pelo Sober no Linux com a tela esticada. Escolha a resolução do jogo, veja o resultado na prévia e teste a escala no Gamescope antes de abrir o Sober. Também dá para configurar o GameMode.

![Painel do Sober com resolução de 1080 × 1080 esticada para 1600 × 900](docs/painel.png)

## Instalação

Você precisa do Sober instalado pelo Flatpak (`org.vinegarhq.Sober`), do Gamescope e de Python 3 com GTK 4, PyGObject e Pycairo. Para ativar o GameMode, instale também o pacote `gamemode`. O painel usa `xkbcomp` para levar o layout do teclado para o jogo.

No CachyOS ou Arch Linux, você pode instalar as dependências do painel com o comando abaixo.

```bash
sudo pacman -S --needed python python-gobject python-cairo gtk4 flatpak gamescope gamemode xorg-xkbcomp
```

[Baixe o ZIP](https://github.com/SonicG21/painel-sober/archive/refs/heads/main.zip), extraia e rode `bash instalar.sh` dentro da pasta. Se preferir usar Git, execute os comandos abaixo.

```bash
git clone https://github.com/SonicG21/painel-sober.git
cd painel-sober
bash instalar.sh
```

O instalador cria um atalho no menu de aplicativos do seu usuário. Rode o instalador sem `sudo`. Para experimentar sem instalar, execute `python3 painel.py`.

## Como esticar a tela

1. Feche o Sober e abra **Painel do Sober**.
2. Ative **Gamescope**. Em uma tela 16:9, experimente **1152 × 864** para jogar em 4:3 ou escolha **Personalizada…** e digite **1080 × 1080** para jogar em 1:1.
3. Em **Saída**, deixe **Auto**. Em **Exibição**, escolha **Tela cheia** e marque **Esticar**.
4. Clique em **Testar tela**. Pressione **Esc** para voltar ou aguarde 12 segundos.
5. Clique em **Iniciar Sober**.

Segure o botão esquerdo do mouse sobre a prévia para comparar com a foto original. Se a imagem estiver larga demais, experimente **Manter proporção** ou **Cortar**.

A escala vale para as sessões abertas pelo painel. A opção **GameMode** também altera a preferência do próprio Sober. O painel salva uma cópia da configuração anterior antes de fazer essa mudança.

[Guia de opções, arquivos e desinstalação](LEIA-ME.md)

## Licença

O código do Painel do Sober está disponível sob a [licença MIT](LICENSE). Você pode usar, modificar e distribuir o código, inclusive em projetos comerciais, sem pedir autorização. Ao distribuir cópias ou partes substanciais do código, mantenha o aviso de direitos autorais e o texto da licença.

A licença do código não abrange a foto `previa.jpg` nem suas reproduções nas capturas de tela. Os componentes externos mantêm suas próprias licenças.
