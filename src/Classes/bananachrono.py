import random, os
from Classes.joueur import *
from Classes.jeux import *
from Classes.banana import *

class BananaChrono(Banana):

    def __init__(self, tailleTirage: int, joueursMax: int = 8):
        super().__init__("BananaChrono", tailleTirage, joueursMax)

    def setLettresJoueursChrono(self, nbTuiles: int):
        for i in range(tailleTirage):
            lettre=random.choice(self._regime)
            self._regime.remove(lettre)
            for elem in self.getJoueurs():
                elem.ajouteEnMain(lettre)
