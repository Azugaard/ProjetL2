import random, os
from abc import ABC
from Classes.joueur import *
from Classes.jeux import *

class Banana(JeuLettre, ABC):
    

    def __init__(self, nomDuJeu: str, tailleTirage: int, joueursMax: int = 8):
        super().__init__(nomDuJeu, joueursMax)
        self._regime = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)
        self._tailleTirage = tailleTirage
    
    def addRegime(self, lettre: str):
        self._regime.append(lettre)
        
    def getRegime(self):
        return self._regime
        
    def resetRegime(self):
        self._regime = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)
    
    def motEstValide(self, mot: str) -> bool:
        return (mot in JeuLettre.dictionnaire)

        
    def piocherLettres(self, socketId: str, nbTuiles: int=1):
        lettresPiochees = []
        joueur = self.getJoueurFromSockID(socketId)
        for i in range(nbTuiles):
            lettre = self._regime.pop(random.randrange(0,len(self._regime)))
            lettresPiochees.append(lettre)
            joueur.ajouteEnMain(lettre)
        return lettresPiochees
    
    def getLettresJoueur(self, socketId : any) -> list[str]:
        if socketId!=None:
            return self.getJoueurFromSockId(socketId).getMain()
        else :
            liste=[]
            for elem in self.getJoueurs():
                liste.append(elem.getMain())
            return liste
