import random, json
from itertools import permutations
from abc import ABC, abstractmethod

class Joueur:
    pass

class Jeu(ABC):
    alphabet=[]
    
    def __init__(self):
        self.alphabet=['A','B','C','D','E','F','G','H','I','J','K',
        'L','M','N','O','P','Q','R','S','T','U','V','W','X','Y','Z']

class LongWord(Jeu):
    ALPHABET=['A','A','A','A','A','A','A','A','A','E','E','E','E','E','E',
    'E','E','E','E','E','E','E','E','E','I','I','I','I','I','I','I','I',
    'O','O','O','O','O','O','U','U','U','U','U','U','Y','B','B','C','C','D','D','D','F','F','G','G','H','H','J','K',
    'L','L','L','L','L','M','M','M','N','N','N','N','N','N','P','P','Q','R',
    'R','R','R','R','R','S','S','S','S','S','S','T','T','T','T','T','T','V',
    'V','W','X','Z','Z']
    
    # def __init__(self):
    #     pass

    # CHOICE : génère un "c" ou "v" pour GENERELETTRE
    def choice(self):
        l=["c","v"]
        c=random.choice(l)
        return c

    # GENERELETTRE : génère une seule lettre par rapport à la
    # demande voyelle/consonne (ici actuellement généré aléatoirement
    # conformément au cahier des charges de la phase 1
    def genereLettre(self, typelettre):
        voyelle='AEIOUY'
        consonne='BCDFGHJKLMNPQRSTVWXZ' 
        if typelettre=='v':
            v2=random.choice(self.ALPHABET)
            while v2 not in voyelle:
                v2=random.choice(self.ALPHABET)
            return v2
        elif typelettre=='c':
            c2=random.choice(self.CONSONNE)
            while c2 not in consonne:
                c2=random.choice(self.ALPHABET)
            return c2
        '''else:
            print("Vous n'avez pas écrit ce qui était attendu") '''

    # GENEREMOT : utilise nombreLettres fois GENERELETTRE pour
    # creer un mot
    def genereMot(self, nombreLettres):
        l=""
        for i in range(nombreLettres):
            l.append(self.genereLettre(self.choice()))
        return l

    # MOTMAX : trouve le mot le plus long avec les lettres données
    def motMax(self, lettres):
        sortie=''
        longueur=len(lettres)
        # dictionnaire transformé en set pour faire les recherches plus vite
        dictionnaire=set(open("ODS9.txt","r").read().split("\n"))
        t=False
        while (longueur > 0 and t==False):
            for comb in permutations(lettres,longueur):
                comb=''.join(comb)
                if comb in dictionnaire:
                    sortie=comb
                    print(sortie)
                    t=True
                    break
            longueur -= 1
        return sortie

    # VERIFMOT : verifie que les lettres correspondent et qu'il 
    # utilise pas trop de lettre et que le mot qu'il forme
    # soit dans le dictionnaire
    def verifMot(self, mot, lettres):
        longueurLettres=len(lettres)
        longueurMot=len(mot)
        while (longueurLettres>0):
            for i in range(longueurMot):
                if mot[i] not in lettres:
                    return False
            lettres.pop(mot[i])
        longueur-=1
        dictionnaire=set(open("ODS9.txt","r").read().split("\n"))
        if mot not in dictionnaire: 
            return False
        return True

    # testing
if __name__ == "__main__":
    lw=LongWord()
    print(lw.motMax('VOINEPIESQC'))