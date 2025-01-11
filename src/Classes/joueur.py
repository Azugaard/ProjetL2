# from ClassesCartes import *
from Classes.cartes import *


class Joueur:
    def __init__(self, nom: str, socketId: str):
        self._nom = nom
        self._socketId = socketId
        self._main = [] # cartes du joueur

    def aEnMain(self, carte: Carte) -> bool:
        """Renvoi si le joueur a cette carte en main"""

        #* NOTE: If I manage to write the __eq__() in CarteAction correctly
        #*       we won't need to do so many checks. Because equality between
        #*       INTERDIT cards would include their banned letters too
        #*       for now it needs to be functional, so this is the placeholder.
        #*       Same applies for enleveCarte()

        estInterdit = carte.val() == TypeAction.INTERDIT
        if estInterdit:
            for c in self._main:
                if c.val() == TypeAction.INTERDIT and c.getInterdits() == carte.getInterdits():
                    return True
            return False
        # fonctionne car list a un methode __contains__() qui verifie l'egalité.
        # et on a definie __eq__() dans Carte
        return carte in self._main

    def ajouteCarte(self, carte: Carte):
        """Ajoute un carte a la main du joueur"""
        self._main.append(carte)
    
    def enleveCarte(self, carte: Carte) -> "(Carte|None)":
        """
        Enleve un carte de la main du joueur qui correspond a celui donné

        @param `carte`: la carte a enleve de la main du joueur
        @returns Object Carte enlevé ou None si la carte n'est pas present dans la main
        """
        estInterdit = carte.val() == TypeAction.INTERDIT
        for i,carteMain in enumerate(self._main):
            # si la carte a enlever est INTERDIT et la carte courant est INERDIT
            if estInterdit and carteMain.val() == TypeAction.INTERDIT:
                # si les deux cartes interdit les memes lettres, ils sont egaux
                if carteMain.getInterdits() == carte.getInterdits():
                    return self._main.pop(i)
            #sinon ils sont egaux just si leurs valeurs sont egaux
            elif carteMain == carte:
                return self._main.pop(i)
        
        return None
    
    def setMain(self, cartes: list[Carte]):
        """Remplace la main du joueur par un main donnee"""
        self._main = cartes.copy()

    def getNom(self) -> str:
        """Renvoie le pseudo du joueur"""
        return self._nom 
    
    def getSocketId(self) -> str:
        """Renvoie le socketId du jouer """
        return self._socketId

    def getMain(self) -> list[Carte]:
        """Renvoi une liste des cartes dans la main du joueur"""
        return self._main.copy()
    
    
    def __str__(self):
        # nom: tout les cartes convertis en string
        return self._nom + ": " + str(tuple(map(str, self._main)))


if __name__ == "__main__":
    cl: list[Carte] = [CarteAction(TypeAction.ECHANGER),
                       CarteLettre("Z"), CarteLettre("C"),
                       CarteAction(TypeAction.MOINS5)]
    
    j1: Joueur = Joueur("Ronflex", "abcd")
    j1.ajouteCarte(cl[2])
    j1.ajouteCarte(cl[3])

    assert j1.aEnMain(cl[2]), "Carte " + str(cl[2]) + " devrais etre praisent"
    assert j1.aEnMain(cl[3]), "Carte " + str(cl[3]) + " devrais etre praisent"
    assert not j1.aEnMain(cl[1]), "Joueur n'est pas sensé avoir cette carte en main (how??)"
    assert j1.getNom() == "Ronflex", "Erreur: le nom du joueur est Ronflex"
    j1.enleveCarte(cl[2])
    assert not j1.aEnMain(cl[2]), "Joueur devrais pas avoir de carte " + str(cl[2]) + " en main"

    j1.ajouteCarte(CarteAction(TypeAction.INTERDIT, "ABCD"))
    assert j1.aEnMain(CarteAction(TypeAction.INTERDIT, "BCAD"))
    print(str(j1))