import random, os
from abc import ABC
# from ClasseJoueur import *
# from ClassesCartes import *
from Classes.joueur import *
from Classes.cartes import *
from Classes.jeux import *

class Banana(Jeu, ABC):
    REGIME = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)

    def __init__(self, joueursMax: int = 8):
        super().__init__("BANANA", joueursMax)

    # def piocheCafe(self, socketId : str, tuileAEchanger: str)-> list[any]:
    #     à mettre dans la classe bananecafe
    #     main=self.getJoueurFromSockID(socketId).getMain()
    #     main.pop(tuileAEchanger)
    #     nvlettre=""
    #     for i in range(3):
    #         nvlettre=random.choice(self.REGIME)
    #         main.append(nvlettre)
    #         self.REGIME.remove(nvlettre)
    #     return main

    # def piocheSolitaire(self, socketid : str)
    #     à mettre dans la classe banane solitaire direcetement
    #     nvmain=self.getJoueurFromSockID(socketId).getMain()
    #     s=random.choice(self.REGIME)
    #     nvmain.append(s)
    #     self.REGIME.remove(s)
    #     return nvmain

    def resetRegime(self):
           self._REGIME = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)
    
    def motEstValide(self, mot: str) -> bool:
        return (mot in Jeu.dictionnaire)

    def plateauEstValide(self, grid: list[str], socketId: str) -> bool:
        out=""
        for elem in grid:
            if not(elem.motEstValide()):
                return False
            out+=elem
        if sorted(out)!=sorted(self.getJoueurFromSockId(socketId).getMain()):
            return False
        return True 

    def distribuerLettres(self):
        #verif le nb de joueurs et puis apres distribue a chaque joueur son nb de lettres
        if len(self.getJoueurs())>=2 and len(self.getJoueurs())<=4:
            for i in range(21):
                for elem in self.getJoueurs():
                    lettre=random.choice(self.REGIME)
                    self.REGIME.remove(lettre)
                    elem.getMain().append(lettre)
                    
        elif len(self.getJoueurs())>=5 and len(self.getJoueurs())<=6:
            for i in range(15):
                for elem in self.getJoueurs():
                    lettre=random.choice(self.REGIME)
                    self.REGIME.remove(lettre)
                    elem.getMain().append(lettre)
        elif len(self.getJoueurs())>=7 and len(self.getJoueurs())<=8:
            for i in range(11):
                for elem in self.getJoueurs():
                    lettre=random.choice(self.REGIME)
                    self.REGIME.remove(lettre)
                    elem.getMain().append(lettre)

    def getLettresJoueurs(self, socketId : any) -> list[str]:
        if socketId!=None:
            return self.getJoueurFromSockId(socketId).getMain()
        else :
            list=[]
            for elem in self.getJoueurs():
                list.append(elem.getMain())
            return list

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
    #     # self.modeScrabble = scrabble #! is public.choice(self.REGIME))