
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

def motMax(wordList: set[str] = None, lettresPermis: list[str] = None) -> tuple[str,int]:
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

    motValMax = ("", 0)
    # for each word in our word list
    for word in wordList:
        # calculate the frequencies of all the letters of the word
        wordFreqs = toFreq(word)
        # Verifie que wordFreqs est "sous ensemble" de baseFreqs
        if freqSousFreq(wordFreqs,baseFreqs):
            if len(word) > motValMax[1]: # if the current word is longer
                motValMax = (word, len(word))
    
    return motValMax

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
            grid[r+offset][c] = char
            placedPos.append((r+offset, c))
        else: # places the string horizontally right
            grid[r][c+offset] = char
            placedPos.append((r,c+offset))
    
    return placedPos



def solver(words: list[str], letters: str) -> list[list[str]]:
    lettersLst = list(letters)
    # double the length of the letters we were given +1 just to be safe
    grid = [["."]*len(letters)*2+1 for _ in range(len(letters)*2+1)]
    toVisit = []


if __name__ == "__main__":

    wordlist = set(("ANYTHING", "ANYWHERE", "ALL", "AT", "ONCE", "ANY", "ANYHOW"))
    print(motMax(wordlist, list("ANYATATHING"))) 
    testingList = [["."]*8 for _ in range(8)]
    placeWordOnGrid(testingList, "whatup", (1,4), True)
    placeWordOnGrid(testingList, "shaggy", (3, 2))
    
    for line in testingList:
        print(line)
