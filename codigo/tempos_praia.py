"""Tempos partilhados entre o vídeo e a música de 'Praia' (92 s). Todos os valores em segundos absolutos."""
TOTAL = 92.0

# blocos
T = dict(chegada=0.0, castelo=10.0, vento=23.0, mar=35.0, pombo=47.0, nada=57.0, juntos=65.5, sol=76.0, cartao=86.0)

# 1. chegada
A_IN = 4.2                     # Mochi pára
A_DREAM = (6.0, 9.7)           # balão com o castelo perfeito
# 2. castelo
C_PATS = [10.9, 11.5, 12.1]    # palmadas na base
C_BUCKET = [13.6, 15.7, 17.8]  # balde virado: torre esquerda, direita, meio
C_FLAG = 20.2                  # bandeira espetada
# 3. vento
V_GUST = [24.2, 27.4]
V_SHIELD = 26.0
V_FACE = 28.3                  # areia na cara
V_FIX = [31.0, 31.9, 32.8]
# 4. mar
S_SEE = 37.3
S_HIT = 40.0                   # a onda chega ao castelo
S_BACK = 42.4
# 5. pombo
P_LAND = 48.8
P_GRAB = 50.8
P_FLY = 52.3
# 6. nada
N_SIT = 58.0
N_BACK = 60.3                  # o pombo volta
N_GIVE = 63.2                  # pousa a bandeira junto dele
# 7. juntos
J_PATS = [66.8, 67.7, 69.6, 70.5]
J_SHELL = 68.6
J_FLAG = 72.4
J_DONE = 73.4
# 8. pôr do sol
E_SIT = 76.8
E_WAVE = (79.0, 81.6)          # a onda aproxima-se e pára antes
E_MSG = 81.2

MEOWS = [4.7, C_FLAG + 0.9, S_SEE + 0.2, 55.0, J_DONE + 0.5, 88.0]
COOS = [P_LAND + 0.7, P_FLY - 0.4, N_GIVE + 0.6, J_SHELL - 0.3, 84.3]
