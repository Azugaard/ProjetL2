import random, os
from abc import ABC
# from ClasseJoueur import *
# from ClassesCartes import *
from Classes.joueur import *
from Classes.cartes import *
from Classes.jeux import *

class Banana(Jeu, ABC):
    

    def __init__(self, tailleTirage, joueursMax: int = 8):
        super().__init__("BANANA", joueursMax)
        self._regime = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)
        self._tailleTirage = tailleTirage


    def resetRegime(self):
        self._REGIME = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)
    
    def motEstValide(self, mot: str) -> bool:
        return (mot in Jeu.dictionnaire)

    def plateauEstValide(self, grid: list[str], socketId: str) -> bool:
        out=""
        for elem in grid:
            if not(elem.motEstValide()):
                return False
            out+=elem
        if sorted(out)!=sorted(self.getJoueurFromSockId(socketId).getMain()):
            return False
        return True 

    def distribuerLettres(self):
            lettres = ""
            for i in range(self._tailleTirage):
                lettres += self._regime.pop(random.choice(len(self._regime)))
            for joueur in self.getJoueurs():
                joueur.setMain(lettres)
        #tout ca commmenter car devra etre une surcharge de la methode specifique a banana cafe
            """if len(self.getJoueurs())>=2 and len(self.getJoueurs())<=4:
                for elem in self.getJoueurs():
                    lettres=""
                    for i in range(21):
                        lettres+=random.choice(self._REGIME)
                    elem.setMain(lettres)
            elif len(self.getJoueurs())>=5 and len(self.getJoueurs())<=6:
                for elem in self.getJoueurs():
                    lettres=""
                    for i in range(15):
                        lettres+=random.choice(self.REGIME)
                    elem.setMain(lettres)
            elif len(self.getJoueurs())>=7 and len(self.getJoueurs())<=8:
                for elem in self.getJoueurs():
                    lettres=""
                    for i in range(11):
                        lettres+=random.choice(self.REGIME)
                    elem.setMain(lettres)"""
    
        

    def getLettresJoueur(self, socketId : any) -> list[str]:
        if socketId!=None:
            return self.getJoueurFromSockId(socketId).getMain()
        else :
            list=[]
            for elem in self.getJoueurs():
                list.append(elem.getMain())
            return list

    # def setLettresJoueursCafe(self):
    #     #version pour banane cafe
    #     if len(self.getJoueurs())>=2 and len(self.getJoueurs())<=4:
    #         for i in range(21):
    #             for elem in self.getJoueurs():
    #                 lettre=random.choice(self.REGIME)
    #                 self.REGIME.remove(lettre)
    #                 elem.getMain().append(lettre)
                    
    #     elif len(self.getJoueurs())>=5 and len(self.getJoueurs())<=6:
    #         for i in range(15):
    #             for elem in self.getJoueurs():
    #                 lettre=random.choice(self.REGIME)
    #                 self.REGIME.remove(lettre)
    #                 elem.getMain().append(lettre)
    #     elif len(self.getJoueurs())>=7 and len(self.getJoueurs())<=8:
    #         for i in range(11):
    #             for elem in self.getJoueurs():
    #                 lettre=random.choice(self.REGIME)
    #                 self.REGIME.remove(lettre)
    #                 elem.getMain().append(lettre)

    # def piocheCafe(self, socketId : str, tuileAEchanger: str)-> list[any]:
    #     à mettre dans la classe bananecafe
    #     main=self.getJoueurFromSockID(socketId).getMain()
    #     main.pop(tuileAEchanger)
    #     nvlettre=""
    #     for i in range(3):
    #         nvlettre=random.choice(self.REGIME)
    #         main.append(nvlettre)
    #         self.REGIME.remove(nvlettre)
    #     return main

    # def setLettresJoueursSolitaire(self, nbTuiles: int):
    #     for i in range(nbTuiles):
    #         lettre=random.choice(self.REGIME)
    #         self.REGIME.remove(lettre)
    #         self.getJoueurN(0).getMain().append(lettre)
    
    # def piocheSolitaire(self)
    #     à mettre dans la classe banane solitaire directement
    #     nvmain=self.getJoueurN(0).getMain()
    #     s=random.choice(self.REGIME)
    #     nvmain.append(s)
    #     self.REGIME.remove(s)
    #     return nvmain

    # def setLettresJoueursChrono(self, nbTuiles: int):
    #     version pour chrono
    #     for i in range(nbTuiles):
    #         for elem in self.getJoueurs():
    #             lettre=random.choice(self.REGIME)
    #             self.REGIME.remove(lettre)
    #             elem.getMain().append(lettre)
