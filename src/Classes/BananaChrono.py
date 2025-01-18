import random
from Classes.Joueur import *
from Classes.Jeux import *
from Classes.Banana import *

class BananaChrono(Banana):

    def __init__(self, tailleTirage: int, joueursMax: int = 8, tempsLimite: int = 30, langue: str = "FR", test = False):
        super().__init__("BananaChrono", tailleTirage, joueursMax, langue, test)
        self._tempsLimite = tempsLimite
        self._test = test
    
    def getTempsLimite(self) -> int:
        """Renvoi le temps limtie en seconds de la partie de jeu"""
        return self._tempsLimite

    # redefines Banana::distribuerLettres
    def distribuerLettres(self) -> list[str]:
        """
        Distribue les memes lettres aux mains de tout
        les joueurs + renvoi la liste resultant
        """
        if self._test == True :
            for joueur in self.getJoueurs():
                for lettre in "BONJOURRULE" :
                    joueur.ajouteEnMain(lettre)
            return list("BONJOURRULE")
        else:
            lettres = []
            for _ in range(self.getTailleTirage()):
                lettres.append(self.popRegime())
            
            for joueur in self.getJoueurs():
                joueur.setMain(lettres.copy())
            
            return lettres
