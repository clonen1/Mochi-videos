"""Tempos partilhados entre o vídeo e a música de 'O Mochi muda de casa' (99 s). Sem síntese aqui."""
TOTAL = 99.0
T = dict(chegada=0.0, caixas=13.0, sol=31.0, robo=42.0, site=56.0, manta=68.0, link=89.0, fim=92.0)

# chegada (lt = t)
A_OPEN = 2.2          # a portinha abre
A_OUT = 3.2           # o Mochi salta cá para fora
A_ECHO = 8.3          # miado com eco
A_IDEA = 11.0
# caixas (lt)
B_JUMP1 = 2.0
B_BURST = 6.3
B_BIG = 9.0           # entra a caixa grande
B_JUMP2 = 11.0
B_TIP = 14.4
B_ROLL = 15.0
# sol (lt)
S_FIND = 1.2
S_LIE = 2.8
S_MOVE = 4.6
S_WALL = 7.4
S_GONE = 9.0
# robô (lt)
R_SHAKE = 0.8
R_POP = 3.6
R_JUMP = 4.7
R_BUMP1 = 6.8
R_BUMP2 = 8.2
R_FALL = 9.2
R_RIDE = 9.8
R_OFF = 12.6
# site (lt)
P_SCR = (1.8, 9.4)
P_CLICK = 1.9         # em u (desde o início do ecrã)
P_NAME = 2.5
P_FOOD = 3.3
P_PLAY = 4.2
P_SLEEP = 5.0
P_MAKE = 6.2
P_DONE = 6.6
# manta (lt)
M_ROBOT = 3.2
M_BUMP = 5.8
M_LAND = 6.5
M_LIGHTS = (6.7, 8.9)
M_WALK = 8.6
M_SNIFF = 9.8
M_MEM = 11.2
M_DRAG = 13.4
M_KNEAD = 15.4
M_LIE = 17.4
M_HOME = 18.2

MEOWS = [4.4, T["chegada"] + A_ECHO, T["caixas"] + B_BURST + 1.4, T["caixas"] + B_ROLL + 1.6, T["sol"] + S_GONE + 0.4,
         T["robo"] + R_JUMP, T["manta"] + M_WALK - 0.3, 95.2]
