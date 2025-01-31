import random, time
from bananaSolver import bananaSolver, toFreq, freqSousFreq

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

def validGrid(wordlist, grid:list[list[str]]) -> bool:
    vertical = ""
    horizontal = ""

    # on out les lignes
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            horizontal += grid[r][c]
        horizontal += "." # pour le cas ou une ligne termine par un lettre, puis le prochain commence par un lettre
    
    # on concaten tout les colonnes
    for c in range(len(grid[0])):
        for r in range(len(grid)):
            vertical += grid[r][c]
        vertical += "." 
    
    # tout les mots valides de notre grille ont forcement au moins 2 chracacteres
    words = [word for word in (vertical+horizontal).split(".") if len(word) > 1]

    # verifie que tout ces mots sont dans notre dictionnaire
    return all(word in wordlist for word in words)

def timedAlgo(wordlist: set[str], letters: list[str]):
    start = time.time()
    res = bananaSolver(wordlist, letters)
    end = time.time()
    return (end-start, res)


results = []
REPS = 4
HAND = 32
letters = random.sample(TIRAGE_COMPLET, HAND)
for i in range(REPS):
    random.shuffle(DICT)
    print(" ".join(letters))
    res = timedAlgo(DICT, letters)
    print(f"{i+1}/{REPS}")
    print(f"time: {round(res[0], 2)}")

    if res[1]: 
        displayOutput(res[1])
        print("Is Valid:", validGrid(DICT, res[1]))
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
