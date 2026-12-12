# Mochi: plano, contexto e regras

Ficheiro de referência para qualquer sessão (ou tarefa agendada) que trabalhe no canal. Lê isto primeiro.
Última atualização: 12/12/2026.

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

## 3. Agenda semanal (fixa desde 09/12, nunca pode ficar por agendar)
- 5 Shorts: segunda a sexta (Instagram + YouTube short, no mesmo post). Segunda, quarta e sexta às 21:01 (teste de horário: 18:01 no Brasil). Terça e quinta às 19:01.
- Terça e quinta: Instagram como Reel de teste (TRIAL_REEL), para chegar a quem não segue.
- 1 vídeo longo: sábado às 19:00 (só YouTube). Os longos quase não são vistos, por isso só 1 por semana.
- Cada Short leva firstCommentText com uma pergunta curta e um cartão ou momento que convide a comentar/partilhar.

## 4. Direção criativa
- Elenco e mundo: personagens que voltam (pombo rival, aspirador-robô, planta que "ouve" o Mochi). Registo em `codigo/elenco.md`.
- Cenários: um cenário e uma luz diferentes em cada vídeo, sem repetir o fundo dos últimos 6 vídeos.
- Histórias: Short = mini-história de 10 s com reviravolta que convida a rever (loop). Longo = arco (início, problema, virada, final), não só 3 tentativas iguais.
- Mensagens: cerca de 1 em cada 3 vídeos tem uma pequena verdade partilhável que nasce do que o Mochi faz ("descansar também conta"). Cartões curtos, sem moralismo.
- Tom: Shorts com humor; longos mais calmos e acolhedores.
- Chamada para seguir: sticker "Segue o Mochi" nos últimos 2 s dos Shorts novos; cartão final "Segue o Mochi" nos longos. Sem links nos vídeos.
- Nunca "Dia X" nem séries em diário que precisem de contexto.

## 4b. Lições dos dados (09/12/2026, 30 dias)
- 98% das views vêm de Shorts no feed; cada Short fica entre 1 000 e 1 900 views e não rompe. 35 subscritores, conversão cerca de 0,15%. Inscritos fazem só 1,8% das views.
- Público: mulheres 25 a 44 anos (cerca de 75%), 13 a 17 anos cerca de 18%, sobretudo Brasil (56% das views; Portugal 8%), 74% em telemóvel. Usar português neutro nos cartões e títulos.
- Melhor Short: aspirador (1,9 mil, retenção 120% no fim). Mais conversão em subscritores: situações "eu gato" (porta, caixa, finjo que não ouço). Piores: temas repetidos, promoção (cartaz), Japão/vaquinha, "Dia X".
- Longos: 248 views no mês, 0 subscritores. Quase sem comentários e partilhas nos Shorts.
- Instagram: 3 seguidores, alcance cerca de 120 por Reel; a retenção melhorou desde 30/11 (49% a 66% passam dos 3 s).
- Monetização longe (35 de 1 000 subscritores, 1,5 de 4 000 horas).
- Sem CTR nem "stayed to watch" por falta da extensão vidIQ ligada.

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
- Português neutro e simples (público sobretudo brasileiro), usar "você/seu". Nunca travessões.

## 9. Divulgação discreta do PetPapers
- Site grátis de ferramentas para donos de animais: https://petpapers.blocostudio-dev.workers.dev/pt/ (cartazes de animal perdido, fichas de cuidados, cartões de identificação; grátis, sem conta, 6 idiomas).
- O Mochi nunca revela que é do mesmo criador ("o Mochi encontrou um site").
- Cerca de 1 em cada 4 ou 5 vídeos. Shorts: só "link na bio". Longos: cartão extra "Link na descrição" e linha na descrição.
- Já feitos: Short "cartaz" (16/11), longo "O Mochi desapareceu" (18/11). Próxima menção só daqui a 4 ou 5 vídeos.

## 10. Estado (12/12/2026)
Agendado (hora de Lisboa):
- sáb 12/12 19:00 longo "praia".
- seg 14/12 21:01 Short "árvore" (REEL).
- ter 15/12 19:01 Short "portatil" (Reel de teste).
- qua 16/12 21:01 Short "roupa" (REEL).
- qui 17/12 19:01 Short "laser" (Reel de teste).
- sex 18/12 21:01 Short "espelho" (REEL).
- sáb 19/12 19:00 longo "estrela" (miniatura imagens/mini_estrela.jpg; linha do PetPapers na descrição).
- Sáb 19/12 10:23: a tarefa semanal cria a semana de 21/12. Próxima menção ao PetPapers só depois de mais 5 vídeos.
- Perfil e banner novos feitos (imagens/); falta o dono trocá-los no YouTube e no Instagram e atualizar a descrição do canal.
- Nota técnica: `scarf=False` em `mochi_longo.M` não tira o cachecol no desenho atual (video_estrela.py contorna sem editar o ficheiro partilhado).

## 11. Por fazer
- Dono: mudar o nome do canal e do Instagram quando quiser.
- Opcional: ligar vídeos relacionados nos Shorts (manual no YouTube Studio), upload no Bilibili com `mochi_trabalhos_zh.mp4`.
