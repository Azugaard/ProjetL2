import sys, random
def toFreq(strList: list[str]) -> dict[str, int]:
    """
    Construit un dictionnaire de frequences correspondant a chaque element
    qui est present dans strList

    @param (list[str]) strList: list (ou autre type iterable) contennant
                                des strings (avec repetitions possibles)
    @returns (dict[str,int]) pour chaque cle, sa valeur est combien de fois elle apparais dans strList

    Exemple:
    >>> toFreq("hellothere")
    {'h':2, 'e':3, 'l':2, 'o':1, 't':1, 'r':1}
    """
    frequencies = {}
    for s in strList:
        if s not in frequencies:
            frequencies[s] = 0
        frequencies[s] += 1
    return frequencies

def freqSousFreq(freq1: dict[str, int], freq2: dict[str, int]) -> bool:
    """
    Verifie que tout les lettres de freq1 apparaissent max le meme
    nombre de fois dans freq2 et minimum 1 fois (on peut pas avoir 
    un lettre qui est dans freq1 et pas freq2)

    @param (dict[str,int]) freq1, freq2: dictionnaire representant la frequence
                                         de chaque caractere dans un liste
    @returns (bool) True si pour tout caractere c de freq1, c dans freq2 et freq1[c] <= freq2[c]. 
                    Sinon False
    """
    
    # pour tout caractere c de freq 1, verifie qu'il est present dans freq 2
    # et que sa frequence dans freq1 ne depase pas celle de freq2
    return all([c in freq2 and freq1[c] <= freq2[c] for c in freq1])

def motMax(wordlist: set[str] = None, lettresPermis: list[str] = None, includesChar: str = "", minLen: int = 0) -> tuple[str,int]:
    """
    Dans un liste de mots, trouve le mot qui a la plus grande
    valeur ET qui est construit avec max les memes occurrences
    de lettres qui sont present dans la liste donnee `lettres`

    @param (set[str]) wordlist: l'ensemble de mots parmis lequels on va chercher le maximum
                                Par default c'est notre dictionnaire Jeu.dictionnaire
    @param (list[str]) lettresPermis: de characteres contenant
                                        les occurences de lettres dont chaque mot dans wordlist
                                        n'a pas le droit de depasser
    @returns (tuple[str,int]) le mot dans wordlist qui a la plus grand valeur, et son valeur
    """
    # Les lettres default sont les lettres de tirage de la classe
    lettres = lettresPermis
    baseFreqs = toFreq(lettres)

    motValMax = ("", minLen)
    # for each word in our word list
    for word in wordlist:
        # calculate the frequencies of all the letters of the word
        wordFreqs = toFreq(word)
        # Verifie que wordFreqs est "sous ensemble" de baseFreqs
        if freqSousFreq(wordFreqs,baseFreqs):
            # print(word, len(word) > motValMax[1] >= minLen, includesChar in word)
            if len(word) > motValMax[1] >= minLen and includesChar in word: # if the current word is longer
                motValMax = (word, len(word))
    
    return motValMax

def addCol(grid: list[list[str]], left=False):
    
    for row in grid:
        if left:
            row.insert(0, (".", ""))
        else:
            row.append((".", ""))

def addRow(grid: list[list[str]], top=False):
    nCols = len(grid[0])
    if top:
        grid.insert(0, [(".", "")]*nCols)
    else:
        grid.append([(".", "")]*nCols)


def calcGridPos(string: str, pos: tuple[int, int], vertical: bool = False) -> list[tuple[int,int,str,str]]:
    """
    Calculates the position of letters to place on the grid, vertically or horizontally, starting from the starting position
    
    @param (str) string: the string that we would like to place on the grid
    @param (tuple[int,int]) pos: the starting position of the string placement (the first character of the string will be placed here)
    @param (bool) vertical: wether or not we place the word vertically or horizontally on the grid (default = False)

    @return (list[tuple[int,int, str,str]]) a list of all the positions that characters were placed on in the grid
    """
    r, c = pos
    toPlace = []

    # places the letters of a string on each position of the grid
    for offset,char in enumerate(string):
        if vertical: # places the string vertically down
            toPlace.append((r+offset, c, char, 'v'))
        else: # places the string horizontally right
            toPlace.append((r,c+offset, char, 'h'))
    
    return toPlace

def placeWordFromPos(grid, allowedLetters, posList) -> bool:
    """
    Places characters on the grid in the positions returned by calcGridPos 
    """
    usableOnBoard = []
    lettersInWord = []

    for r,c,char,d in posList:
        # if char in allowedLetters or char == gird[r][c]:
        if char not in allowedLetters and grid[r][c][0] == '.':
            return False
        else:
            if grid[r][c][0] != '.':
                usableOnBoard.append(grid[r][c][0])
            grid[r][c] = (char,d)
            lettersInWord.append(char)
            # return True

    return freqSousFreq(toFreq(lettersInWord), toFreq(allowedLetters + usableOnBoard))

def adjacentValid(wordlist: set[str], grid, pos, char, vertical: bool = False) -> bool:
    """
    Verify that the concatination of the letter `pos` with the letters adjacent/around it, also forms a valid word 

    Idea:
    - We make a string of all letters before the position
    - We make a string of all the characters after the position
    - We then make sure if the concatination of all this is a valid word

    @param (set[str]) wordlist: the set of valid words
    @param grid: letters that are currently placed on the grid
    @param (tuple[int,int]) pos: position of letter to place
    @param (str) char: the character we want to place here
    @param vertical: if we are looking on the vertical axis or not
    
    @returns (bool) if it forms a valid word or not
    """


    side1 = char
    side2 = ""

    r, c = pos
    if vertical:
        tempr = r
        r -= 1 # car on met char au pos r
        while (r >= 0 and grid[r][c][0] != "."):
            side1 = grid[r][c][0] + side1
            r -= 1
        r = tempr + 1
        while (len(grid) > r and grid[r][c][0] != "."):
            side2 = side2 + grid[r][c][0]
            r += 1
    else:
        tempc = c
        c -= 1 # car on met char au pos c
        while (c >= 0 and grid[r][c][0] != "."):
            side1 = grid[r][c][0] + side1
            c -= 1
        c = tempc + 1
        while (c < len(grid[0]) and grid[r][c][0] != "."):
            side2 = side2 + grid[r][c][0]
            c += 1
    # print(f"joined word: '{side1+side2}'")
    # print(wordlist)
    return (side1+side2) in wordlist

def allAdjacentValid(wordlist: set[str], grid, gridSize, posList) -> bool:
    """posList is the list of the same form as the one returned by calcGridPos"""
    gridR, gridC = gridSize
    allValid = True
    for r,c,char,d in posList:

        hasAdjHorizontal = gridR > r >= 0 and ((gridC >= c > 0 and grid[r][c-1][0] != '.') or (gridC-1 > c >= 0 and grid[r][c+1][0] != '.'))
        
        hasAdjVertical = gridC > c >= 0 and ((gridR >= r > 0 and grid[r-1][c][0] != '.') or (gridR-1 > r >= 0 and grid[r+1][c][0] != '.'))
        
        # we have to do both if present no matter what. Just incase the algo tries to place something at the end of another word (concatinate two words)
        if hasAdjHorizontal:# and d == 'v':
            # print("hasHorizontal", c, [char for _,_,char,_ in grid[r]])
            allValid = allValid and adjacentValid(wordlist, grid, (r,c), char, vertical=False)

        if hasAdjVertical:# and d == 'h':
            # print("hasVertical", r, [line[c] for line in grid])
            allValid = allValid and adjacentValid(wordlist, grid, (r,c), char, vertical=True)

    return allValid

def intersectValid(grid, positions) -> bool:
    """
    Given the letter grid and a list of positions where we want to place letters, check if all intersections with other words are valid
    ex: here we place the word NONE among the existing words JUST, UNION and THORN

        J U S T
          N   H
          I   O
          O   R
          N O N E
    
    @param (list[list[tuple[char,char]]]) grid: the grid containing our characters
    @param (list[tulpe[int,int,char,char]]) positions: list of position tuples of form (row, column, character, direction ['v', 'c'])

    @returns (bool) wether the words can intersect and still be valid

    Premis:
    For each position in `positions`, if there is a letter on one of those positions then make sure it is the same letter

    """

    for r,c,char,_ in positions:
        gridChar = grid[r][c][0]
        if gridChar != '.' and gridChar != char:
            return False

    return True

def inBounds(rowMax, colMax, positions):
    """Check if both ends of the new word are in bounds"""
    r1,c1,_,_ = positions[0]
    r2,c2,_,_ = positions[-1]

    startInBounds = rowMax > r1 >= 0 and colMax > c1 >= 0
    endInBounds = rowMax > r2 >= 0 and colMax > c2 >= 0

    return startInBounds and endInBounds


def cleanGridScreen(lst: list[list[str]]) -> str:
    out = ""
    for line in lst:
        out += " ".join(map(lambda x: x[0], line)) + "\n"
    
    return out


#TODO: add possibility to add a vertical word at the end of a horizontal word (and vise versa) ex:
#             m
# hell -> hello
#             r
#             e
#TODO: make sure that if a placed word is adjacent to some letters, that the word formed between the new word and those letters, is still valid. Ex:
#    tj -> not a valid word     |  hi -> valid word
#    ee -> ^                    | hint
#    ll -> ^
# hello
#TODO: a new word can intersect with two words. Check if this is valid by making sure the intersecting letter from the new and old word are identical
# hello | what must be verified with the word "love" that we placed on "hello": since "love" intersects with "live", 
#   o   | we must make sure the intersecting character (here 'v') is the same for both words. If we replaced "live" with "line", we would have 'v' != 'n'. And so we can't place "love" there.
# live
#   e
#! TODO: make sure that we are not left with a hand that has letters remaining, and nowhere to put them
def solver(words: set[str], letters: str) -> list[list[str]]:
    lettersLst = list(letters)
    # double the length of the letters we were given + 1 just to be safe (make more dynamic later on, so that we don't create useless columns and rows)
    gridR = gridC = max(map(len, words))*2 + 1
    grid = [[(".", "")]*gridC for _ in range(gridR)]
    toVisit = [] # list contenant les positions de lettres que nous devons traiter
    visited = set() # Ensemble de tout les positions que nous avons rencontree (maybe useless)

    #* "cas de base" de l'algorithme
    mmax = motMax(words, lettersLst)[0]
    toPlace = calcGridPos(mmax, (gridR//2, (gridC - len(mmax))//2))
    # print(mmax)
    # print(toPlace)
    for pos in toPlace: # pour chaque charactere a placer
        r, c, char, d = pos
        lettersLst.remove(char)
        grid[r][c] = (char, d) # place le charactere
        toVisit.append((r,c))
        visited.add((r,c))
    print(cleanGridScreen(grid))

    # tant qu'on n'a pas traverse tout les lettres a traiter et tant que notre main n'est pas vide
    while toVisit and lettersLst:

        r,c = toVisit.pop()
        char, direction = grid[r][c] # recuper le lettre et la direction du mot d'ou il viens
        # calcule le mot maximal a placer ici, qui contient obligatoirement `char`
        mmax = motMax(words, lettersLst+[char], includesChar=char, minLen=2)[0]

        if mmax: # si on peut placer un mot qui intersect cette lettre
            print("motmax:", mmax)
            posCharInWord = mmax.index(char) # pour trouver le decalade ou placer le mot
            rr, cc = (r,c-posCharInWord) if direction == 'v' else (r-posCharInWord, c)
            # si la direction du lettre est horizontal, on place le mot vertical, resp. pour lettre vertical
            newWordPositions = calcGridPos(mmax, (rr, cc), direction == 'h')
            
            conditionsPasse = inBounds(gridR, gridC, newWordPositions) and allAdjacentValid(words, grid, newWordPositions) and intersectValid(grid, newWordPositions)

            if conditionsPasse:
                placeWordFromPos(grid, newWordPositions)

                for nr,nc,posChar,_ in newWordPositions: # met a jour la liste
                    toVisit.append((nr,nc))
                    visited.add((nr,nc))
                    if (nr,nc) != (r,c):
                        lettersLst.remove(posChar)
                # print(lettersLst)
                print(cleanGridScreen(grid))
        

                
    print("Remaining Letters:", lettersLst)
    return grid

def rectifyBounds(grid, gridSize: tuple[int,int], gridOffsets: tuple[int,int], positions) -> tuple[tuple[int,int], tuple[int,int]]:
    """
    Modifies the size of the grid depending on the positions of letters we would like to place on it.

    @param grid: the grid of letters
    @param gridSize: the current size of the grid
    @param gridOffsets: the current offsets of the grid
    @param positions: the positions we will use to determin if we must rectify anything

    @returns (tuple, tuple) of new gridSize AND new gridOffsets
    """
    r1,c1,_,d = positions[0]
    r2,c2,_,_ = positions[-1]
    # rmin = min(r1,r2)
    # rmax = max(r1,r2)

    ro, co = gridOffsets
    nro, nco = 0, 0

    nGridR, nGridC = gridSize

    topRow = abs(r1+ro) if (r1+ro) < 0 else 0
    bottomRow = r2+ro - nGridR + 1 if r2+ro >= nGridR else 0

    leftCol = abs(c1+co) if (c1+co) < 0 else 0
    rightCol = c2+co + nGridC + 1 if c2+co >= nGridC else 0

    # print(gridSize)

    if d == 'v':
        # print("startRow", topRow)
        # print(r1, ro, nro)
        for _ in range(topRow):
            addRow(grid, top=True)
            nro += 1
            nGridR += 1
        # print(r1, ro, nro, (nGridR, nGridC))
        
        # print("endRow", bottomRow)
        # print(r2, ro, nro)
        for _ in range(bottomRow):
            addRow(grid)
            nGridR += 1
        # print(r2, ro, nro, (nGridR, nGridC))
    else:
        # print("startCol", leftCol)
        # print(c1,co,nco)
        for _ in range(leftCol):
            addCol(grid, left=True)
            nco += 1
            nGridC += 1
        # print(c1,co,nco, (nGridR, nGridC))
        
        # print("endCol", rightCol)
        # print(c2,co,nco)
        for _ in range(rightCol):
            addCol(grid)
            nGridC += 1
        # print(c2,co,nco, (nGridR, nGridC))

    return (nGridR, nGridC), (nro, nco)

def recgifyBounds2(grid, gridSize: tuple[int, int], gridOffsets: tuple[int, int], positions) -> tuple[tuple[int, int], tuple[int, int]]:
    r1, c1, _, _ = positions[0]
    r2, c2, _, _ = positions[1]
    ro, co = gridOffsets

    rMax, cMax = gridSize

    top = abs(r1+ro) if (r1+ro) < 0 else 0
    bottom = (r2+ro) - rMax + 1 if (r2+ro) >= rMax else 0

    left = abs(c1+co) if (c1+co) < 0 else 0 
    right = (c2+co) - cMax + 1 if (c2+co) >= cMax else 0

    rMax += top + bottom
    cMax += left + right

    for _ in range(top):
        addRow(grid, top=True)
    for _ in range(bottom):
        addRow(grid, top=False)
    
    for _ in range(left):
        addCol(grid, left=True)
    for _ in range(right):
        addCol(grid, left=False)
    
    return (rMax, cMax), (top, left)
    



def iCharInWord(word: str, char:str) -> list[int]:
    lst = []
    for i in range(len(word)):
        if word[i] == char:
            lst.append(i)
    return lst

def solver2Rec(
        wordlist: set[str],\
        offsets: tuple[int, int],\
        gridSize: tuple[int,int],\
        grid: list[list[tuple[str, str]]],\
        toTreat: list[tuple[int,int]],\
        letters: list[str],
        depth: int = 0
    ) -> list[list[tuple[str, str]]]:
    """
    Finds a table of Banana Split where all of our given letters are used up in the game

    # @param validWords: a list containing all valid words that we can use
    @param wordlist: a list containing all words we can do with our current letters
    @param offsets: the global offsets that we will apply to the coordinates in toTreat. 
                   This is done because we might need to increase the grid's size
    @param gridSize: contains the current number of rows and columns in the grid
    @param grid: the grid where we will place each letter of the game
    @param toTreat: a list of all positions we must go over
    @param letters: the list of letters that we must place on the grid

    @returns the first found result grid that uses up all letters. If not such grids are found, it returns an empty list []
    """
    # print(toTreat, letters)
    if not toTreat and letters:# or depth > 800:
        return []
    elif not letters:
        return grid
    else:
        result = []
        ro, co = offsets
        r, c = toTreat.pop()
        posChar, d = grid[r+ro][c+co]
        # all words that contain the character at (r,c)
        wordsAtPos = []
        for word in wordlist:
            # pour pouvoir avoir des intersections entre plusieurs mot, il faut les lettres possibles d'intersections
            templetters = letters.copy()
            if d == 'v': # si le mot d'origine est vertical, on regarde sur l'horizontal ou on va placer
                start = c+co - len(word)
                end = c+co + len(word) - 1
                if end >= gridSize[1]: end = gridSize[1]
                if start < 0: start = 0
                for i in range(start, end):
                    templetters.append(grid[r+ro][i][0])
            else:
                start = r+ro - len(word)
                end = r+co + len(word) - 1
                if end > gridSize[0]: end = gridSize[0]
                if start < 0: start = 0
                for i in range(start, end):
                    templetters.append(grid[i][c+co][0])
            
            if freqSousFreq(toFreq(word), toFreq(templetters)) and len(word) > 1 and posChar in word:
                wordsAtPos.append(word)

        # wordsAtPos = list(filter(lambda x: freqSousFreq(toFreq(x), toFreq(letters+[posChar])) and len(x) > 1 and posChar in x, wordlist))
        # wordsAtPos = [word for word in wordlist if posChar in word]

        i = 0
        while not result and i < len(wordsAtPos):
            word: str = wordsAtPos[i]
            posInWord = word.index(posChar)
            posesInWord = iCharInWord(word, posChar)
            j = 0
            # while not result and j < len(posesInWord):
            # posInWord = posesInWord[j]
            # the "offset" or "character alignment" between the gridword and this word
            diffPos = (r+ro, c+co-posInWord) if d == 'v' else (r+ro-posInWord, c+co)
            newPositions = calcGridPos(word, diffPos, d == 'h')
            # print(newPositions)

            # resize grid if needed
            copiedGrid = [line.copy() for line in grid]
            # print("\n\n")
            newGridSize, offsetDiffs = rectifyBounds2(copiedGrid, gridSize, offsets, newPositions)
            # setting the new offsets
            nro, nco = offsetDiffs
            # we only need to apply the nro and nco because the previous offsets have already been applied at creation of these positions
            newPositions = [(rr+nro, cc+nco, char, direction) for rr, cc, char, direction in newPositions]
            # print(cleanGridScreen(grid))
            alreadyOnGrid = []
            for nr,nc,gc,_ in newPositions:
                if copiedGrid[nr][nc][0] != '.':
                    alreadyOnGrid.append((nr,nc))

            # check if it's a valid word that can be placed at this position
            icond = intersectValid(copiedGrid, newPositions)
            posable = placeWordFromPos(copiedGrid, letters, newPositions)
            acond = allAdjacentValid(wordlist, copiedGrid, newGridSize, newPositions) 
            # if not (icond and acond): print("\033[35;5;196mVIBE CHECK FAILED!\033[0m")
            # if word == "NONE" and letters == ['O', 'E']:
            #     print(cleanGridScreen(copiedGrid))
            #     print(newPositions)
            #     print(letters)
            #     print("acond: ", acond)
            #     print("icond: ", icond)
                # input()
            if acond and icond and posable:
                # start making copies for the next recursive call.
                # we do this because the current versions will be used for the next iterations of the while loop
                copiedToTreat = toTreat.copy()
                copiedLetters = letters.copy()
                # print("Mot Place:", word)
                # print(cleanGridScreen(copiedGrid))

                # update the toTreat for the next iteration

                for nr, nc, nChar, _ in newPositions:
                    origPos = (nr-ro-nro, nc-co-nco) # remove the applied offsets from the positions, that way we can store the relative positions from offsets. Offsets are applied each call
                    if (nr,nc) not in alreadyOnGrid:
                        try:
                            copiedToTreat.append(origPos)
                            copiedLetters.remove(nChar)
                        except:
                            print("Letters:", copiedLetters)
                            print("Character a enlever:",nChar, (nr,nc))
                            print("Liste d'ou l'enlever:", newPositions)
                            sys.exit(1)

                            
                result = solver2Rec(wordlist, (ro+nro, co+nco), newGridSize, copiedGrid, copiedToTreat, copiedLetters, depth + 1)
                # print(result)
                # j += 1
            i += 1

        # if no words can be placed on the current position, try on the next position
        if not result and i == len(wordsAtPos):
            # toTreat.pop()

            result = solver2Rec(wordlist.copy(),
                             offsets,
                             gridSize,
                             [line.copy() for line in grid],
                             toTreat.copy(),
                             letters.copy(),
                             depth + 1)
        
        return result

def solver2(wordlist: set[str], letters: str):
    lettersList = list(letters)

    usableWords = set(filter(lambda x: freqSousFreq(toFreq(x), toFreq(lettersList)), wordlist))
    wordsToTreat = usableWords.copy()
    # random.shuffle(wordsToTreat)
    result = []
    while not result and wordsToTreat:
        word = wordsToTreat.pop()
        print(word)
        copiedLetters = lettersList.copy()
        for c in word: copiedLetters.remove(c)
        toTreat = [(0,i) for i in range(len(word))]
        grid = [[(char, 'h') for char in word]]

        # we have to refilter since we have removed some letters from copiedLetters
        # wordsFromLetters = set(filter(lambda x: freqSousFreq(toFreq(x), toFreq(copiedLetters)), wordlist))
        result = solver2Rec(usableWords.copy(), (0,0), (len(grid), len(grid[0])), grid, toTreat, copiedLetters)

    return result


if __name__ == "__main__":

    wordlist = set(("ANYTHING", "ANYWHERE", "ALL", "AT", "ONCE", "ANYHOW", "TOMBRAIDER", "BORTHEMELEW", "HINT", "IN", "HI"))
    # print(motMax(wordlist, list("ANYATATHING"))) 
    # testingList = [["."]*8 for _ in range(8)]
    # placeWordFromPos(testingList, calcGridPos(testingList, "whatup", (1,4), True))
    # placeWordFromPos(testingList, calcGridPos(testingList, "shaggy", (3, 2)))
    
    # for line in testingList:
    #     print(line)

    # print(cleanGridScreen(solver( wordlist, "ANYATATHINTOMBANYHOWBORTHEMELEWRAIDERGANY")))

    
    cond = 3
    if cond == 0:
        test = set(("AXIOME", "INCOME", "COURSE", "MOUNTAIN"))#, "NORSE"))
        print(cleanGridScreen(solver2(test, "AXIOMENOCOURSEONMTEAIN")))
    elif cond == 1:
        justunionDict = set("JUST;UNION;THORN;NONE".split(';'))
        letters = list("JUSTNHIOORNONE")
        print(cleanGridScreen(solver2(justunionDict, letters)))
    elif cond == 2:
        for _ in range(50):
            mots = set("BANANE;NUIT;POULAIN;SOLUTION;NUL;NAISSANCE;BONJOUR".split(";"))
            lettres = list("POBONJOURAULNAISSANCEATISOLUTIONNULE")
            print(cleanGridScreen(solver2(mots, lettres)))
    elif cond == 3:
        
        vraisDict = set(open("../src/Classes/dictMots.txt").read().split("\n"))
        hand = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)
        # hand = "BONJOURMONAMIVOUSETESICIANTICONSITUTIONNELEMENT"
        print(cleanGridScreen(solver2(vraisDict, hand)))

        # J U S T
        #   N   H
        #   I   O
        #   O   R
        #   N O N E
    
    interGrid = [
        [("J", 'h'), ("U", 'h'), ("S", 'h'), ("T", 'h')],
        [(".", ''),  ("N", 'v'), (".", ''),  ("H", 'v')],
        [(".", ''),  ("I", 'v'), (".", ''),  ("O", 'v')],
        [(".", ''),  ("O", 'v'), (".", ''),  ("R", 'v')],
        [(".", ''),  ("N", 'v'), (".", ''),  ("N", 'v')],
    ]
    gridSize = (len(interGrid), len(interGrid[0]))
    # print(cleanGridScreen(interGrid))
    none = [(4, 1, 'N', 'h'), (4, 2, 'O', 'h'), (4,3,'N','h'), (4,4,'E', 'H')]
    PASS = [(0, 2, 'S', 'v'), (-1, 2, 'S', 'v'), (-2, 2, 'A', 'v'), (-3, 2, 'P', 'v')][::-1]

    # rectifyBounds(interGrid, gridSize, (0,0), none)
    # print(cleanGridScreen(interGrid))
    # print(intersectValid(interGrid, none))
    # placeWordFromPos(interGrid, none)
    # print(cleanGridScreen(interGrid))
    # print(allAdjacentValid(justunionDict, interGrid, gridSize, none))