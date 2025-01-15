import random, os
from Classes.joueur import *
from Classes.jeux import *
from Classes.banana import *

class BananaSolitaire(Banana):

    def __init__(self, tailleTirage, joueursMax: int = 8):
        super().__init__("BANANAChrono", joueursMax, tailleTirage)

    def setLettresJoueursChrono(self, nbTuiles: int):
        for i in range(nbTuiles):
            for elem in self.getJoueurs():
                lettre=random.choice(self.REGIME)
                self._regime.remove(lettre)
                elem.ajouteEnMain(lettre)
