import random, time, sys
from algo import bananaSolver, cleanGridScreen, toFreq, freqSousFreq

DICT = open("../src/Classes/dictMotsFR.txt").read().split("\n")
TIRAGE_COMPLET = hand = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)

# DICT = "BANANE;NUIT;POULAIN;SOLUTION;NUL;NAISSANCE;BONJOUR".split(";")
# TIRAGE_COMPLET = list("POBONJOURAULNAISSANCEATISOLUTIONNULE")

def secsToTime(t: float):
    ti = int(t)
    return f"{t}s -> {ti//60}:{ti%60}"

def displayOutput(grid: list[list[str]]):
    output = ""
    for row in grid:
        output += " ".join(row) + "\n"
    print(output)

def ffl(words, letters):
    lf = toFreq(letters)
    return [word for word in words if freqSousFreq(toFreq(word), lf)]

# for i in range(reps):
#     letters = random.sample(TIRAGE_COMPLET, length)
#     start = time.time()
#     res = bananaSolver(DICT, letters)
#     end = time.time()
#     exTime = end - start
#     print(round(((i+1)/reps)*100, 2))

#     if res:
#         solved += 1
#         allTimes.append(exTime)
#         displayOutput(res)
#         #print(cleanGridScreen(res))

def timedAlgo(wordlist: set[str], letters: list[str]):
    start = time.time()
    res = bananaSolver(wordlist, letters)
    end = time.time()
    return (end-start, res)


results = []
REPS = 16
HAND = 26
letters = random.sample(TIRAGE_COMPLET, HAND)
for i in range(REPS):
    random.shuffle(DICT)
    res = timedAlgo(DICT, letters)
    print(f"{i+1}/{REPS}")
    print(f"time: {round(res[0], 2)}")
    if res[1]: displayOutput(res[1])
    results.append(res)



print("="*15 + "\n")
avg = 0
nSolved = 0
for time,grid in results:
    if grid:
        nSolved += 1
        avg += time

print(f"{nSolved}/{REPS} pulls with solutions for {len(letters)} letters")
print("Average Success Time: " + secsToTime(round(avg/nSolved, 2)))
