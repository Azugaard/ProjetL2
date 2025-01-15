import random, os
from Classes.joueur import *
from Classes.jeux import *
from Classes.banana import *

class BananaSolitaire(Banana):

    def __init__(self, tailleTirage, joueursMax: int = 1):
        super().__init__("BananaSolitaire", joueursMax, tailleTirage)

    def setLettresJoueursSolitaire(self, tailleTirage: int=21):
        for i in range(tailleTirage):
            lettre=random.choice(self._regime)
            self._regime.remove(lettre)
            self.getJoueurN(0).ajouteEnMain(lettre)
    
    def piocheSolitaire(self):
        nvmain=self.getJoueurN(0).getMain()
        s=random.choice(self._regime)
        nvmain.append(s)
        self._regime.remove(s)
        return nvmain