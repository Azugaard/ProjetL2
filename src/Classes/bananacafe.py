import random, os
from Classes.joueur import *
from Classes.jeux import *
from Classes.banana import *

class BananaCafe(Banana):

    def __init__(self, tailleTirage, joueursMax: int = 8):
        super().__init__("BANANACafe", joueursMax, calculTailleTirage(joueursMax))

    def calculTailleTirage(self, nbJoueurs: int) -> int:
        if nbJoueurs>=2 and nbJoueurs<=4:
            return 21
        elif nbJoueurs>=5 and nbJoueurs<=6:
            return 15
        elif nbJoueurs>=7 and nbJoueurs<=8:
            return 11

    def setLettresJoueursCafe(self):
        joueurs=self.getJoueurs()
        if len(joueurs)>=2 and len(joueurs)<=4:
            for i in range(21):
                for elem in joueurs:
                    lettre=random.choice(self._regime)
                    self._regime.remove(lettre)
                    elem.ajouteEnMain(lettre)
                    
        elif len(joueurs)>=5 and len(joueurs)<=6:
            for i in range(15):
                for elem in joueurs:
                    lettre=random.choice(self._regime)
                    self._regime.remove(lettre)
                    elem.ajouteEnMain(lettre)
        elif len(joueurs)>=7 and len(joueurs)<=8:
            for i in range(11):
                for elem in joueurs:
                    lettre=random.choice(self._regime)
                    self._regime.remove(lettre)
                    elem.ajouteEnMain(lettre)

    def piocheCafe(self, socketId : str, tuileAEchanger: str)-> list[any]:
        main=self.getJoueurFromSockID(socketId).getMain()
        main.pop(tuileAEchanger)
        nvlettre=""
        for i in range(3):
            nvlettre=random.choice(self.REGIME)
            main.append(nvlettre)
            self._regime.remove(nvlettre)
        return main