"""Tempos partilhados entre o vídeo e a música de 'O Mochi tenta ser jardineiro' (90 s). Sem síntese aqui."""
TOTAL = 90.0
T = dict(casa=0, e1=8.0, e2=29.0, e3=50.0, fim=71.0, cartao=83.0)

C_IDEA = 3.0
# 1. semente (t = T["e1"] + ...)
P_PLANT = 3.6
P_COVER = 4.9
P_DIG1 = 7.6
P_DIG2 = 10.6
P_SPROUT = 12.6
P_PULL = 14.2
P_POP = 15.6
P_STAMP = 18.8
# 2. mangueira
W_ON = 3.8
W_SHOCK = 8.4
W_WILD = 9.8
W_HIT = 11.0
W_OFF = 15.2
W_STAMP = 19.0
# 3. cenoura
C_PULL = 3.2
C_POP = 7.4
C_WORM = 9.0
C_FLEE = 9.8
C_BIRD = 11.6
C_TAKE = 13.4
C_STAMP = 19.0
# final
F_IN = 2.4
F_SLEEP = 3.4
F_SPROUT = 5.0
F_WAKE = 8.0
F_HIGH = 10.0
F_CARD_AT = 12.0    # = cartao - fim

MEOWS = [5.5, 24.0, 40.4, 59.4, 79.4, 85.5]
STAMPS = [T["e1"] + P_STAMP, T["e2"] + W_STAMP, T["e3"] + C_STAMP]
