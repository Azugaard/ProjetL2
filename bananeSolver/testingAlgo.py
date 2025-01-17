import random, time
from algo import solver2, cleanGridScreen

DICT = set(open("../src/Classes/dictMots.txt").read().split("\n"))
TIRAGE_COMPLET = hand = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)

length = 50
reps = 3
solved = 0
for _ in range(reps):
    letters = random.sample(TIRAGE_COMPLET, length)
    start = time.time()
    res = solver2(DICT, letters)
    end = time.time()
    exTime = end - start
    print(round(exTime), f"{int(exTime)//60}:{int(exTime)%60}")

    if res:
        solved += 1
        print(cleanGridScreen(res))

print(f"{solved}/{reps} pulls with solutions")