import random, time, sys
from algo import solver2, cleanGridScreen

# DICT = open("../src/Classes/dictMots.txt").read().split("\n")
# TIRAGE_COMPLET = hand = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)

DICT = "BANANE;NUIT;POULAIN;SOLUTION;NUL;NAISSANCE;BONJOUR".split(";")
TIRAGE_COMPLET = list("POBONJOURAULNAISSANCEATISOLUTIONNULE")

def secsToTime(t: float):
    ti = int(t)
    return f"{ti}s -> {ti//60}:{ti%60}"

def displayOutput(grid: list[list[str]]):
    output = ""
    for row in grid:
        output += " ".join(row) + "\n"
    print(output)

length = len(TIRAGE_COMPLET)#int(sys.argv[1])
reps = int(sys.argv[2])
solved = 0
allTimes = []

for i in range(reps):
    letters = random.sample(TIRAGE_COMPLET, length)
    random.shuffle(DICT)
    start = time.time()
    res = solver2(DICT, letters)
    end = time.time()
    exTime = end - start
    print(round(((i+1)/reps)*100, 2))
    #print(round(exTime), f"{int(exTime)//60}:{int(exTime)%60}")

    if res:
        solved += 1
        allTimes.append(exTime)
        displayOutput(res)
        #print(cleanGridScreen(res))

print("="*15 + "\n")
print(f"{solved}/{reps} pulls with solutions for {length} letters")
if allTimes:
    print("Average Success Time: " + secsToTime(sum(allTimes)/len(allTimes)))
