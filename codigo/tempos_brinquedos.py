"""Tempos partilhados entre o vídeo e a música de 'Brinquedos' (94 s). Segundos absolutos."""
TOTAL = 94.0

# blocos
T = dict(fecho=0.0, brilho=11.0, olhos=23.0, urso=35.0, lugar=46.5, laco=57.5, armario=68.0, juntos=77.0, manha=84.0, cartao=89.6)

# 1. a loja fecha
LUZ_OFF = 2.8
WAKE = 4.6
OUT = 6.6            # salta do cesto
# 2. deslumbrado
LAMPS = [11.6, 12.5, 13.4]
TRAIN = 14.0
BOUNCE = [18.2, 19.4, 20.6]
# 3. os olhos
EYES = 23.8
SEE = 26.0
CHARGE = 28.4
HIDE = 30.2
BACK = 32.0          # o aspirador volta para o armário
# 4. o ursinho
SEE_BEAR = 36.2
SIGH = 42.6
# 5. o lugar vazio
JUMP_IN = 48.4
FALL = 53.2
# 6. o laço
VOLTA = 58.4         # o aspirador sai devagar
LACO = 61.6
RIDE = 64.8          # salta para cima
GO = 66.0
# 7. debaixo do armário
FOUND = 70.4
SUCK = (71.8, 74.0)
SNEEZE = 74.5
HAPPY = 75.6
# 8. juntos
ARRIVE = 79.0
PLACE = (79.2, 80.4)
HUG = 81.0
# 9. manhã
SLEEP = 84.4
BELL = 87.4
ROLL = 87.9

MEOWS = [5.6, 16.8, SEE + 0.4, 44.2, HUG + 1.2, 92.0]
