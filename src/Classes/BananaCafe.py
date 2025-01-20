import random
from Classes.Joueur import *
from Classes.Jeux import *
from Classes.Banana import *

class BananaCafe(Banana):

    def __init__(self, joueursMax: int = 8, langue: str = "FR" , demo = False):
        super().__init__("BananaCafe", BananaCafe.calculeTailleTirage(joueursMax), joueursMax, langue, demo)

    @staticmethod
    def calculeTailleTirage(nbJoueurs: int) -> int:
        """
        La taille de tirage dans BananCafe est derivee du nombre de joueurs en jeu.
        Voila comment c'est calcule:
        - 2 <= nbJoueurs <= 4 -> 21
        - 5 <= nbJoueurs <= 6 -> 15
        - 7 <= nbJoueurs <= 8 -> 11

        @param (int) nbJoueurs: le nombre de joueurs max qui seront dans le jeu

        @returns (int) la taille de tirage resultant
        """
        if 4 >= nbJoueurs >= 2: return 21
        elif 6 >= nbJoueurs >= 5: return 15
        elif 8 >= nbJoueurs >= 7: return 11
        elif nbJoueurs == 1: return 3

    def jeterLettre(self, socketId : str, aJeter: str)-> list[str]:
        """
        Jete un lettre de la main du joueur, puis en pioche 3 de plus

        @param (str) socketId: le socketId du joueur qui jete un lettre
        @param aJeter: le lettre a jeter

        @returns (list[str]) une liste des nouvelles lettres piochee is aJeter est dans
                             la main du joueur donnee. Sinon un liste vide.
        """
        nouvellesLettresPioche = []
        res = self.getJoueurFromSockID(socketId).enleveDeMain(aJeter) 
        joueur = self.getJoueurFromSockID(socketId)
        joueur.trieMain()
        if res is not None:
            self.ajouteAuRegime(res)
            nouvellesLettresPioche = self.piocherLettres(socketId, 3)
        
        return nouvellesLettresPioche
