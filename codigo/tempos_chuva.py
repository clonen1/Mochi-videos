"""Tempos partilhados entre o vídeo e a música de 'Chuva' (96 s). Todos os valores em segundos absolutos."""
TOTAL = 96.0

# blocos
T = dict(lista=0.0, planta=10.0, gota=18.0, caixa=29.0, novelo=40.0, conta=51.0, sono=65.0, manha=75.0, cartao=90.5)

# 1. lista
L_IN = 2.2          # Mochi chega ao sítio
L_OPEN = 3.0        # a lista desenrola-se
L_ROWS = [3.9, 4.8, 5.7, 7.1]
L_CLOSE = 9.2
# 2. planta
P_HEAR = 13.6       # miau e a folha arrebita
# 3. gota
G_START = 19.4
G_JUMPS = [21.0, 22.9]
G_BONK = 24.8
G_MARK = 27.0
# 4. caixa
B_IN = 31.4         # salto para a caixa
B_SQUEEZE = 32.4
B_BURST = 36.0
B_MARK = 37.9
# 5. novelo
Y_TOSS = [42.2, 43.3, 44.4]    # toques de cabeça
Y_WRAP = 45.3
Y_MARK = 48.4
# 6. conta
LAMP_ON = 53.4
TH = [55.8, 58.0, 60.2]        # gota, caixa, novelo
TH_END = 62.4
LEAF_PAT = 62.6
# 7. sono
S_FIGHT = [66.0, 67.9]         # abana a cabeça e acorda de repente
S_SLEEP = 69.6
S_MARK = 70.9
S_BLANKET = 71.4
MOON = (71.8, 73.4)
# 8. manhã
M_WAKE = 77.6
M_LEAF = 79.2
M_FLOWER = 80.4
M_SEE = 80.0
M_LIST = 83.0
M_STRIKE = 83.9
M_WRITE = 84.6
M_TICK = 85.7
M_MSG = 87.0

MEOWS = [P_HEAR, 29.6, 52.6, 81.2, 92.4]
