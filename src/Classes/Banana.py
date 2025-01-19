import random
from abc import ABC
from Classes.Joueur import *
from Classes.Jeux import *

class Banana(JeuLettre, ABC):
    

    def __init__(self, nomDuJeu: str, tailleTirage: int, joueursMax: int = 8, langue: str = "FR", demo = False):
        super().__init__(nomDuJeu, joueursMax, langue)
        self._regime = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)
        random.shuffle(self._regime)
        self._tailleTirage = tailleTirage
        self._demo = demo
    
    def distribuerLettres(self):
        """Distribute a chaque joueur le nombre de lettres dans _tailleTirage"""
        if self._demo == True :
            for joueur in self.getJoueurs():
                for lettre in "BONJOURRULE" :
                    joueur.ajouteEnMain(lettre)
        else:
            for joueur in self.getJoueurs():
                self.piocherLettres(joueur.getSocketId(), self._tailleTirage)
    
    def getRegime(self) -> list[str]:
        """Renvoi le regime courant"""
        return self._regime.copy()
    
    def ajouteAuRegime(self, lettre: str):
        """Ajoute un lettre donnee au debut du regime (pour garder un peut de hasard)"""
        self._regime.insert(0, lettre)
    
    def enleveDeRegime(self, lettre: str) -> str:
        """
        Enleve un lettre donee du regime

        @param (str) lettre: la lettre a enlever du regime

        @returns (str) la lettre qui a ete enleve si il est present, sinon un string vide ""
        """
        throwAway = ""
        i = 0
        while not lettre and i < len(self._regime):
            if self._regime[i] == lettre:
                throwAway = self._regime.pop(i)
            i += 1
        
        return throwAway
    
    def getTailleTirage(self) -> int:
        """Renvoi la taille de tirage du jeu"""
        return self._tailleTirage
        
    def popRegime(self) -> str:
        """Juste pop le dernier element du regime"""
        #! this function exists beacause of how piocherLettres is implemented with the socketID. 
        #! Maybe we can implement it differently at one point??
        return self._regime.pop()

    def piocherLettres(self, socketId: str, nbLettres: int = 1) -> list[str]:
        """
        Pioche un nombre donnees de lettres, puis renvoi une liste des lettres
        et les mets aussi dans la main du joueur speicife

        @param (str) socketId: le socketId au quel on donnera les lettres pioche
        @param (str) nbLettres: le nombre des lettres a piocher (default = 1)

        @returns (list[str]) une liste des lettres que nous avons pioche
        """
        lettresPiochees = []
        joueur = self.getJoueurFromSockID(socketId)
        for i in range(nbLettres):
            # pioche un lettre au hasard (regime est shuffle, donc chaque pioche est un lettre aleatoir)
            lettre = self._regime.pop()
            lettresPiochees.append(lettre)
            joueur.ajouteEnMain(lettre)
        return lettresPiochees
    