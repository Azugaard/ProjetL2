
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

def motMax(wordList: set[str] = None, lettresPermis: list[str] = None, includesChar: str = "", minLen: int = 0) -> tuple[str,int]:
    """
    Dans un liste de mots, trouve le mot qui a la plus grande
    valeur ET qui est construit avec max les memes occurrences
    de lettres qui sont present dans la liste donnee `lettres`

    @param (set[str]) wordList: l'ensemble de mots parmis lequels on va chercher le maximum
                                Par default c'est notre dictionnaire Jeu.dictionnaire
    @param (list[str]) lettresPermis: de characteres contenant
                                        les occurences de lettres dont chaque mot dans wordList
                                        n'a pas le droit de depasser
    @returns (tuple[str,int]) le mot dans wordList qui a la plus grand valeur, et son valeur
    """
    # Les lettres default sont les lettres de tirage de la classe
    lettres = lettresPermis
    baseFreqs = toFreq(lettres)

    motValMax = ("", minLen)
    # for each word in our word list
    for word in wordList:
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
            grid.insert(0, (".", ""))
        else:
            grid.append((".", ""))

def addRow(grid: list[list[str]], top=False):
    nCols = len(grid[0])
    if top:
        grid.insert(0, [(".", "")]*nCols)
    else:
        grid.append([(".", "")*nCols])


def placeWordOnGrid(grid: list[list[str]], string: str, pos: tuple[int, int], vertical: bool = False) -> list[tuple[int,int]]:
    """
    Places a string on a grid character by character, vertically or horizontally, starting from the starting position
    
    @param (list[list[str]]) grid: 2D grid of characters, where we will place the characters from our string
    @param (str) string: the string that we would like to place on the grid
    @param (tuple[int,int]) pos: the starting position of the string placement (the first character of the string will be placed here)
    @param (bool) vertical: wether or not we place the word vertically or horizontally on the grid (default = False)

    @return (list[tuple[int,int]])  a list of all the positions that characters were placed on in the grid
    """
    r, c = pos
    placedPos = []

    # places the letters of a string on each position of the grid
    for offset,char in enumerate(string):
        if vertical: # places the string vertically down
            grid[r+offset][c] = (char, 'v')
            placedPos.append((r+offset, c))
        else: # places the string horizontally right
            grid[r][c+offset] = (char, 'h')
            placedPos.append((r,c+offset))
    
    return placedPos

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
    toVisit = [] # File contenant les lettres que nous devons traiter
    visited = set() # Ensemble de tout les positions que nous avons rencontree (maybe useless)
    # "cas de base" de l'algorithme
    mmax = motMax(words, lettersLst)[0]
    toVisit += placeWordOnGrid(grid, mmax, (gridR//2, (gridC - len(mmax))//2))
    for lett in mmax:
        lettersLst.remove(lett)


    # tant qu'on n'a pas traverse tout les lettres a traiter et tant que notre main n'est pas vide
    while toVisit and lettersLst:

        r,c = toVisit.pop()
        char, direction = grid[r][c] # recuper le lettre et la direction du mot d'ou il viens
        # calcule le mot maximal a placer ici, qui contient obligatoirement `char`
        mmax = motMax(words, lettersLst+[char], includesChar=char, minLen=2)[0]
        print(lettersLst, char, mmax)
        if mmax: # si on peut placer un mot qui intersect cette lettre
            print(toVisit)
            print(mmax)
            offset = mmax.index(char) # pour trouver le decalade ou placer le mot
            rr, cc = (r,c+offset) if direction == 'v' else (r-offset, c)
            # si la direction du lettre est horizontal, on place le mot vertical, resp. pour lettre vertical
            results = placeWordOnGrid(grid, mmax, (rr, cc), direction == 'h')

            for pos in results: # met a jour la file
                toVisit.insert(0, pos)
            
            for lett in mmax: # enleve les lettres qu'on vien de traiter de ce que nous devons encore traiter
                lettersLst.remove(lett)

            toVisit.insert(0, (r,c))

            print(cleanGridScreen(grid))
            



    return grid


if __name__ == "__main__":

    wordlist = set(("ANYTHING", "ANYWHERE", "ALL", "AT", "ONCE", "ANYHOW", "TOMBRAIDER", "BORTHEMELEW"))
    print(motMax(wordlist, list("ANYATATHING"))) 
    testingList = [["."]*8 for _ in range(8)]
    placeWordOnGrid(testingList, "whatup", (1,4), True)
    placeWordOnGrid(testingList, "shaggy", (3, 2))
    
    for line in testingList:
        print(line)
    
    print(cleanGridScreen(solver( wordlist, "ANYATATHINTOMBANYHOWBORTHEMELEWRAIDERGANY")))
