class Banana(Jeu, ABC):
    REGIME = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)

    def __init__(self, joueursMax: int = 8):
        super().__init__("BANANA", joueursMax)
        self._tentativesJoueurs = {}
        self._tirage=

    def pioche()-> list[carte]:
        

    def motEstValide(self, mot: str) -> bool:
        return (mot in Jeu.dictionnaire)

    def plateauEstValide(self, grid: list[str]) -> bool:
        out=""
        for elem in grid:
            if not(elem.motEstValide()):
                return False
            out+=elem
        tri=''.join(sorted(out))
        if tri==
        return 

    def distribuerLettres(self):
        #verif le nb de joueurs et puis apres distribue a chaque joueur son nb de lettres
        if len(joueurs)>=2 and len(joueurs)<=4:
            for elem in joueurs:
                for i in range(21):
                    lettre=random.choice(REGIME)
                    elem.main.append(m)
        elif len(joueurs)>=5 and len(joueurs)<=6:
            for elem in joueurs:
                for i in range(15):
                    lettre=random.choice(REGIME)
                    elem.main.append(m)
        elif len(joueurs)>=7 and len(joueurs)<=8:
            for elem in joueurs:
                for i in range(11):
                    lettre=random.choice(REGIME)
                    elem.main.append(m)

    def recupLettres(self, idJoueur: int) -> list[str]:








    # #     class Jeu(ABC):
    # # dictionnaire = set(open(os.path.join(os.path.dirname(__file__), "dictMots.txt"), "r").read().split("\n"))
    # # motLenMax = len(max(dictionnaire, key=lambda w: len(w))) #? I never use this?????
    
    # # def __init__(self, nomDuJeu: str, joueursMax: int = 1):
    # #     self._nomDuJeu = nomDuJeu # "MPL" | "OptiMot"
    # #     self._joueursMax = joueursMax
    # #     self._jeuEnCours = False
    # #     self._joueurs = []

    # class PlusLongMot(Jeu):
    # ALPHABET = list("JKQWXY" + "BCFGHPVZ"*2 + "DM"*3 + "L"*5 + "NORSTU"*6 + "I"*8 + "A"*9 + "E"*15)
    # POINTS_LETTRES = toFreq(ALPHABET) # associe une frequence a chaque lettre

    # def __init__(self, joueursMax: int = 2, lettresMax: int = 10, scrabble: bool = False):
    #     super().__init__("MPL", joueursMax)
    #     self._tentativesJoueurs = {} # {pseudo: {"mot": str, "pts": int}
    #     self._lettres = ""
    #     self._typesLettres = [] # liste des types de lettres a que les joueurs vont choisir (consonnes et voyelles)
    #     self._numLettresMax = lettresMax
    #     # self.modeScrabble = scrabble #! is public