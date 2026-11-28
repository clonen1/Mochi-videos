# Mochi: plano, contexto e regras

Ficheiro de referência para qualquer sessão (ou tarefa agendada) que trabalhe no canal. Lê isto primeiro.
Última atualização: 28/11/2026.

## 1. Direção atual (desde 27/11/2026)
- O Mochi JÁ NÃO É PARA VAQUINHA. Nada de vaquinha, gofund.me, Japão, viagem ou país nenhum em vídeos, cartões, descrições ou comentários.
- Objetivo: CRESCER o canal e fazer conteúdo de QUALIDADE, inovando em cenários, histórias e mensagens.
- O nome do canal e do Instagram ainda é "Mochi rumo ao Japão" (só o dono o pode mudar). Não o usar em textos novos.
- Quem chega vê Shorts no feed e não conhece o canal (mais de 97% das visualizações vêm de não seguidores, 17 subscritores, conversão abaixo de 0,2%). Cada Short tem de funcionar sozinho e dar motivo para seguir.

## 2. Contas e ferramentas
- Instagram: mochi.rumoaojapao. YouTube: canal UCIur1kjVAsUG5MHhzvPccAA.
- Metricool: blogId 7252301, fuso Europe/Lisbon.
- Repositório: clonen1/Mochi-videos (código em `codigo/`, vídeos em `videos/`, música em `musica/`, imagens em `imagens/`).
- Tarefa agendada semanal: "Mochi: produzir e agendar a semana" (trig_01XRoUjWBawGGUgdsT1msQci), sábado 10:23 Europe/Lisbon. Tarefa diária de verificação: trig_01XULtJsg5YNqnBKwuANdgat (11:07).
- Ligações disponíveis nas tarefas: Docs, Metricool, Claude_Code_Remote, vidIQ, Drive. Plugins não.

## 3. Agenda semanal (fixa, nunca pode ficar por agendar)
- 3 Shorts: segunda, quarta e sexta às 19:01 (Instagram REEL + YouTube short, no mesmo post).
- 2 vídeos longos: quarta e sábado às 19:00 (só YouTube).
- Na quarta saem o longo às 19:00 e o Short às 19:01.
- Se após 4 ou 5 longos não tiverem desempenho, considerar 1 longo por semana.

## 4. Direção criativa
- Elenco e mundo: personagens que voltam (pombo rival, aspirador-robô, planta que "ouve" o Mochi). Registo em `codigo/elenco.md`.
- Cenários: um cenário e uma luz diferentes em cada vídeo, sem repetir o fundo dos últimos 6 vídeos.
- Histórias: Short = mini-história de 10 s com reviravolta que convida a rever (loop). Longo = arco (início, problema, virada, final), não só 3 tentativas iguais.
- Mensagens: cerca de 1 em cada 3 vídeos tem uma pequena verdade partilhável que nasce do que o Mochi faz ("descansar também conta"). Cartões curtos, sem moralismo.
- Tom: Shorts com humor; longos mais calmos e acolhedores.
- Chamada para seguir: sticker "Segue o Mochi" nos últimos 2 s dos Shorts novos; cartão final "Segue o Mochi" nos longos. Sem links nos vídeos.
- Nunca "Dia X" nem séries em diário que precisem de contexto.

## 5. Regras de desempenho dos Shorts
1. Humor universal que qualquer pessoa perceba sozinha.
2. Gancho nos primeiros 2 s: primeiro quadro já com reação ou movimento do Mochi e cartão de texto legível (sem fade-in lento).
3. Título do YouTube curto, centrado na reação engraçada, termina em "#shorts", sem preços.
4. Loop limpo.

## 6. Visual e áudio
- Mochi em estilo "B" (`codigo/mochi_kit2.py`): contorno castanho #8A4A1E, gradientes, cabeça redonda levemente achatada, nariz em triângulo arredondado, um só bigode, dedos nas duas patas, cauda fina com listras e ponta creme, sem mochila. Usar sempre `mochi(...)` de `mochi_kit.py`. Não mudar o desenho sem o dono pedir.
- Encode: `-vf MOCHI_VF` (vinheta leve + grão), definido em `mochi_kit.py`.
- Formatos: Shorts 1080x1920, 30 fps, 10 s. Longos 1920x1080, 24 fps, 60 a 110 s.
- Música: instrumentos reais (`mochi_real.py`, `mochi_audio.py`), lenta, suave, com graves, nada de som arcade ou eletrónico. Loudness alvo de -16 a -18 LUFS.
- Sem voz de IA por agora. Humor visual, sem diálogo.
- Limites do cairosvg: sem blur nem feTurbulence; sombras suaves com elipses empilhadas de baixa opacidade.
- Os longos saltam frames já existentes: apagar `frames_<nome>` antes de voltar a renderizar.
- Pipeline: Python + cairosvg + ffmpeg. Render `python3 video_X.py` (Shorts) ou `python3 video_X.py render` (longos); previews com `python3 video_X.py <segundos>`.

## 7. Publicação (Metricool)
- Media: URL raw do GitHub com o hash do commit (nunca "main"); confirmar HTTP 200 com curl.
- Short: providers instagram + youtube; instagramData {"type":"REEL","autoPublish":true,"showReelOnFeed":true}; youtubeData type "short", categoria PETS_ANIMALS, madeForKids false; legenda com 4 hashtags; sem comentário fixado; sem links, preços ou cidades.
- Longo: só youtube, type "video", categoria FILM_ANIMATION; texto com uma frase + hashtags; primeiro comentário com uma pergunta ("Qual foi a tua parte favorita? Conta ao Mochi").
- updateScheduledPost: precisa de id e uuid e de toda a info reenviada; o id muda a cada update, o uuid mantém-se.
- O comentário fixado no YouTube não se consegue fixar pela API.

## 8. Regras do canal
- Nunca revelar nome, idade, nacionalidade ou cidade do dono. Sem preços nem nomes de cidades nos vídeos.
- Só promover coisas que existam. Sem link do Terrabloco.
- Respostas a comentários na voz do Mochi: simples, característica e personalizada.
- Português de Portugal. Nunca travessões.

## 9. Divulgação discreta do PetPapers
- Site grátis de ferramentas para donos de animais: https://petpapers.blocostudio-dev.workers.dev/pt/ (cartazes de animal perdido, fichas de cuidados, cartões de identificação; grátis, sem conta, 6 idiomas).
- O Mochi nunca revela que é do mesmo criador ("o Mochi encontrou um site").
- Cerca de 1 em cada 4 ou 5 vídeos. Shorts: só "link na bio". Longos: cartão extra "Link na descrição" e linha na descrição.
- Já feitos: Short "cartaz" (16/11), longo "O Mochi desapareceu" (18/11). Próxima menção só daqui a 4 ou 5 vídeos.

## 10. Estado (28/11/2026)
Agendado na Metricool (horas de Lisboa):
- sáb 28/11 19:00: longo "jardineiro".
- seg 30/11 19:01: Short "aspirador".
- qua 02/12 19:00: longo "chuva". 19:01: Short "pombo".
- sex 04/12 19:01: Short "neve".
- sáb 05/12 19:00: longo "mudança de casa" (com menção ao PetPapers).

Falta: a semana de 07/12 a 13/12 (a criar no sábado 05/12). Próxima menção ao PetPapers só daqui a 4 ou 5 vídeos depois de "mudança" (não antes da semana de 14/12, ou no fim da de 07/12).
Cenários usados (não repetir nos próximos 6 vídeos): jardim, lavandaria, sótão com chuva, telhado ao pôr do sol, porta com neve, casa em mudanças.
Notas de 28/11: vidIQ sem créditos. Não foi possível abrir o site do PetPapers para confirmar os campos da ficha de cuidados mostrados no vídeo "mudança" (ilustrativos). Nos longos, limitar o débito (ver video_chuva.py) para ficar abaixo dos 100 MB do GitHub. Sticker dos Shorts: `codigo/mochi_segue.py`.

## 11. Por fazer
- Dono: mudar o nome do canal e do Instagram quando quiser.
- Opcional: ligar vídeos relacionados nos Shorts (manual no YouTube Studio), upload no Bilibili com `mochi_trabalhos_zh.mp4`.
