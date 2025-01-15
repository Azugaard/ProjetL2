import random, os
from Classes.joueur import *
from Classes.jeux import *
from Classes.banana import *

class BananaCafe(Banana):

    def __init__(self, tailleTirage, joueursMax: int = 8):
        super().__init__("BananaCafe", joueursMax, calculTailleTirage(joueursMax))

    def calculTailleTirage(self, nbJoueurs: int) -> int:
        if 4 >= nbJoueurs >= 2: return 21
        elif 6 >= nbJoueurs >= 5: return 15
        elif 8 >= nbJoueurs >= 7: return 11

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