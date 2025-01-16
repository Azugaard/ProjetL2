import random
from Classes.Joueur import *
from Classes.Jeux import *
from Classes.Banana import *

class BananaChrono(Banana):

    def __init__(self, tailleTirage: int, joueursMax: int = 8, tempsLimite: int = 30):
        super().__init__("BananaChrono", tailleTirage, joueursMax)
        self._tempsLimite = 30
    

    def setLettresJoueursChrono(self, nbTuiles: int):
        for i in range(tailleTirage):
            lettre=random.choice(self._regime)
            self._regime.remove(lettre)
            for elem in self.getJoueurs():
                elem.ajouteEnMain(lettre)
    
    def getTempsLimite(self) -> int:
        """Renvoi le temps limtie en seconds de la partie de jeu"""
        return self._tempsLimite
