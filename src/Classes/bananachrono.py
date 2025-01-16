import random
from Classes.Joueur import *
from Classes.Jeux import *
from Classes.Banana import *

class BananaChrono(Banana):

    def __init__(self, tailleTirage: int, joueursMax: int = 8, tempsLimite: int = 30):
        super().__init__("BananaChrono", tailleTirage, joueursMax)
        self._tempsLimite = tempsLimite
    
    def getTempsLimite(self) -> int:
        """Renvoi le temps limtie en seconds de la partie de jeu"""
        return self._tempsLimite

    # redefines Banana::distribuerLettres
    def distribuerLettres(self) -> list[str]:
        """
        Distribue les memes lettres aux mains de tout
        les joueurs + renvoi la liste resultant
        """

        lettres = []
        for _ in range(self.getTailleTirage()):
            lettres.append(self.popRegime())
        
        for joueur in self.getJoueurs():
            joueur.setMain(lettres.copy())
        
        return lettres
