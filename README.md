# Painel do Sober e Mocktail

**Este projeto foi feito 100% no vibecode.**

Escolha o Sober ou o Mocktail para jogar Roblox no Linux. O painel usa o Gamescope para esticar a tela, mudar a resolução e controlar o FPS. Você pode conferir a escala antes de abrir o jogo e testar o GameMode em dois segundos.

![Aba do Mocktail com o jogo em 800 × 600 e a saída em 1600 × 900](docs/painel.png)

Cada aba salva seu próprio perfil. Na primeira vez que você escolhe o Mocktail, o painel aproveita os ajustes de tela do Sober. Depois você pode mudar um sem afetar o outro.

## Instalação

Instale pelo Flatpak pelo menos um dos dois aplicativos, [Sober](https://vinegarhq.org/Sober/) (`org.vinegarhq.Sober`) ou [Mocktail](https://github.com/komaruworld/mocktail) (`space.bigrat.mocktail`). O painel detecta as instalações do usuário e do sistema.

Você precisa do Python 3 com GTK 4, PyGObject e Pycairo. Para esticar a tela, instale o Gamescope. O GameMode, o MangoHud com `mangoapp` e o `xkbcomp` habilitam os respectivos ajustes de desempenho, estatísticas e teclado.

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

Para atualizar uma cópia clonada, rode `git pull --ff-only` e `bash instalar.sh` na pasta do projeto. O instalador mantém os perfis salvos.

## Como esticar a tela

1. Feche o jogo, abra **Painel do Sober e Mocktail** e escolha a aba do aplicativo.
2. Ative **Gamescope**. Experimente **800 × 600** para jogar em 4:3 ou **1080 × 1080** para jogar em 1:1.
3. Escolha **Auto** em **Saída**, **Tela cheia** em **Exibição** e marque **Esticar**.
4. Clique em **Testar tela**. Pressione **Esc** para voltar ou aguarde 12 segundos.
5. Clique em **Iniciar Sober** ou **Iniciar Mocktail**.

Segure o botão esquerdo na foto para comparar com a original. Se a imagem ficar larga demais, experimente **Manter proporção** ou **Cortar**.

## O que dá para configurar

| Onde | Controles |
| --- | --- |
| Tela principal | Resoluções, escala, janela, frequência, filtro, GameMode e MangoHud |
| Opções → Tela e FPS | Limites de FPS no jogo e em segundo plano, nitidez e instalação Flatpak |
| Opções → Mouse e teclado | Sensibilidade, tempo para ocultar o cursor, captura de mouse e teclado e mapa de teclas |
| Opções → GameMode | Uso com Gamescope, teste do serviço e ajustes gerais de CPU, disco e descanso da tela |

O botão **GameMode** altera a preferência nativa do Sober. No Mocktail, a mudança só vale ao iniciar pelo painel. **Ajustes gerais** afeta todos os jogos da sua conta que usam o GameMode e exige confirmação.

[Guia de opções, arquivos e desinstalação](LEIA-ME.md)

## Desenvolvimento

Rode `python3 -m unittest -v test_painel` para verificar os perfis e a montagem dos comandos em uma configuração temporária. Os testes não abrem o Roblox.

## Licença

O código do painel está disponível sob a [licença MIT](LICENSE). Você pode usar, modificar e distribuir o código, inclusive em projetos comerciais, sem pedir autorização. Ao distribuir cópias ou partes substanciais do código, mantenha o aviso de direitos autorais e o texto da licença.

A licença do código não abrange a foto `previa.jpg` nem suas reproduções nas capturas de tela. Os componentes externos mantêm suas próprias licenças.
