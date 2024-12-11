import random, json
from itertools import permutations
from abc import ABC, abstractmethod

class Joueur:
    def __init__(self, nom: str):
        self._nom = nom
        self._main = [] # cartes du joueur
    
    def getNom(self) -> str:
        return self._nom 
    
    def getMain(self) -> list[str]:
        return self._main.copy()
    
    def aEnMain(self, carte: str) -> bool:
        return carte in self._main

    def ajouteCarte(self, carte: str):
        self._main.append(carte)
    
    def enleveCarte(self, carte) -> str:
        if carte in self._main:
            i = self._main.index(carte)
            return self._main.pop(i)
        return ""
    
    def __str__(self):
        return self._nom + ": " + str(self._main)
    
class Jeu(ABC):
    dictionnaire = set(open("dictMots.txt", "r").read().split("\n"))
    motLenMax = len(max(dictionnaire, key=lambda w: len(w)))
    
    def __init__(self, nomDuJeu, joueursMax=1):
        self._nomDuJeu = nomDuJeu
        self._joueursMax = joueursMax

        self._joueurs = []
    
    def ajouteJoueur(self, j: Joueur) -> bool:
        """
        Ajout un joueur si il y a de la place et si il n'y a personne avec le meme pseudo
        @param j: objet Joueur
        @returns boolean si le joueur a été ajouté ou non
        """
        # si il y a deja quelqu'un avec le meme pseudo
        dejaPresent = any([j.getNom().lower() == jj.getNom().lower() for jj in self._joueurs])

        if not dejaPresent and len(self._joueurs) < self._joueursMax:
            self._joueurs.append(j)
            return True
        return False
    
    def enleveJoueur(self, pseudo: str) -> bool:
        """
        Ajoute un utilisateur dependant de son pseudo
        @param pseudo: str le pseudo du joueur
        @returns boolean si il a été enlevé ou non
        """
        for i in range(len(self._joueurs)):
            if self._joueurs[i].getNom() == pseudo:
                self._joueurs.pop(i)
                return True
        return False
    
    def estPlein(self) -> bool:
        return len(self._joueurs) == self._joueursMax

    def setJoueursMax(self, m: int):
        self._joueursMax = m
    
    def getJoueursMax(self) -> int:
        return self._joueursMax

    def getNumJoueurs(self) -> int:
        return len(self._joueurs)

    def getJoueurs(self) -> list[Joueur]:
        # juste un copie de la liste internet. Les joueurs sont pas des copies
        return self._joueurs.copy() 
    
    def getJoueurI(self, i: int) -> Joueur:
        if i < len(self._joueurs):
            return self._joueurs[i]


class LongWord(Jeu):
    ALPHABET=['A','A','A','A','A','A','A','A','A','E','E','E','E','E','E',
    'E','E','E','E','E','E','E','E','E','I','I','I','I','I','I','I','I',
    'O','O','O','O','O','O','U','U','U','U','U','U','Y','B','B','C','C','D','D','D','F','F','G','G','H','H','J','K',
    'L','L','L','L','L','M','M','M','N','N','N','N','N','N','P','P','Q','R',
    'R','R','R','R','R','S','S','S','S','S','S','T','T','T','T','T','T','V',
    'V','W','X','Z','Z']
    
    def __init__(self, joueursMax=2):
        super().__init__("Le Plus Long Mot", joueursMax)
        self._pointsJoueurs = {} # {pseudo: points}
    
    def getPtsJoueurs(self) -> dict[str, int]:
        return self._pointsJoueurs


    def numTentatives(self) -> int:
        """
        Vue que quand quelqu'un fait un tentative, leur points sont mis dans _pointsJoueurs
        On peut compter combien de gens ont fait un tentative en comptent combien d'elements sont dans _pointsJoueurs
        """    
        return len(self._pointsJoueurs)


    def ajoutePtJoueur(self, pseudo: str, points: int):
        if pseudo not in self._pointsJoueurs:
            self._pointsJoueurs[pseudo] = 0
        self._pointsJoueurs[pseudo] += points
    
    def resetJeu(self):
        self._pointsJoueurs = {}
        self._joueurs = {}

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
            c2=random.choice(self.ALPHABET)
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
            l += self.genereLettre(self.choice())
        return l

    # MOTMAX : trouve le mot le plus long avec les lettres données
    def motMax(self, lettres):
        lettres = lettres.upper()
        sortie=''
        longueur=len(lettres) #? devrais etre init a la longeur max d'un mot dans Jeu.dictionnaire ?
        t=False
        while (longueur > 0 and t==False):
            for comb in permutations(lettres,longueur):
                comb=''.join(comb)
                if comb in Jeu.dictionnaire:
                    sortie=comb
                    print(sortie)
                    t=True
                    break
            longueur -= 1
        return sortie

    # VERIFMOT : verifie que les lettres correspondent et qu'il 
    # utilise pas trop de lettre et que le mot qu'il forme
    # soit dans le dictionnaire
    def estValide(self, mot, lettres):
        if len(lettres) < len(mot): # mot plus long que nombre de lettres
            return False
        lettres = list(lettres)
        mot = mot.upper()
        for i in range(len(mot)):
            indLettre = -1
            if mot[i] in lettres:
                indLettre = lettres.index(mot[i])
            if indLettre == -1:
                return False
            lettres.pop(indLettre)
        
        if mot not in Jeu.dictionnaire: 
            return False
        return True

    # testing
if __name__ == "__main__":
    lw=LongWord()
    assert len(lw.motMax("OSTFISNLNAOICNI")) == Jeu.motLenMax, "Mot max ne correspond pas"