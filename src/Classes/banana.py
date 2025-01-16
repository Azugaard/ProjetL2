import random
from abc import ABC
from Classes.Joueur import *
from Classes.Jeux import *

class Banana(JeuLettre, ABC):
    

    def __init__(self, nomDuJeu: str, tailleTirage: int, joueursMax: int = 8):
        super().__init__(nomDuJeu, joueursMax)
        self._regime = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)
        random.shuffle(self._regime)
        self._tailleTirage = tailleTirage
    
    def addRegime(self, lettre: str):
        """Ajoute un lettre donnee au regime"""
        self._regime.append(lettre)
        
    def getRegime(self):
        """Renvoi le regime courant"""
        return self._regime.copy()
    
    def getTailleTirage(self) -> int:
        """Renvoi la taille de tirage du jeu"""
        return self._tailleTirage
        
    def resetRegime(self):
        """Reset le regime a son etat initial avec les bonnes frequences de chaque lettre"""
        self._regime = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)
        random.shuffle(self._regime)
    
        
    def piocherLettres(self, socketId: str, nbTuiles: int = 1) -> list[str]:
        """
        Pioche un nombre donnees de tuiles de lettres, puis renvoi une liste des lettres
        et les mets aussi dans la main du joueur speicife

        @param (str) socketId: le socketId au quel on donnera les lettres pioche
        @param (str) nbTuiles: le nombre des lettres a piocher (default = 1)

        @returns (list[str]) une liste des lettres que nous avons pioche
        """
        lettresPiochees = []
        joueur = self.getJoueurFromSockID(socketId)
        for i in range(nbTuiles):
            # pioche un tuile au hasard (regime est shuffle, donc chaque pioche est un lettre aleatoir)
            lettre = self._regime.pop()
            lettresPiochees.append(lettre)
            joueur.ajouteEnMain(lettre)
        return lettresPiochees
    