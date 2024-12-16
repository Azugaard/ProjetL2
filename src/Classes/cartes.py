from abc import ABC, abstractmethod
from enum import Enum


class Carte(ABC):
    """
    Classe abstrait pour mieux manipuler CarteLettre et CarteAction
    """

    def __init__(self, valeur: any, estAction: bool = False):
        self._valeur = valeur
        self._action = estAction
    
    def estCarteAction(self) -> bool:
        """Renvoi si la carte est un objet CarteAction"""
        return self._carteAction

    def val(self) -> any:
        """Renvoi le valeur de la carte"""
        return self._valeur
    
    def __eq__(self, val) -> bool:
        """Permet d'utiliser l'opeateur "==" sur les objects cartes"""
        return self._valeur == val
    
    def __str__(self) -> str:
        return str(self._valeur)

class CarteLettre(Carte):
    """
    C'est un class Carte mais on specifie just que la valeur est un string
    """

    def __init__(self, valeur: str):
        super().__init__(valeur)
    
class TypeAction(Enum):
    """
    Enumeration des differents Types d'actions pour OptiMot
    """
    MOINS4 = 1
    MOINS5 = 2
    ECHANGER = 3
    ECHANGER_T = 4
    INTERDIT = 5
    
    def __str__(self) -> str:
        return str(self.name)

class CarteAction(Carte):
    """
    Classe definit pour les cartes action pour OptiMot
    """

    def __init__(self, valeur: TypeAction, interdits: list[CarteLettre] = None):
        super().__init__(valeur, True)
        self._interdits = [] #TODO make set
        if interdits is not None: # si une liste d'interdits est donné, recopie les cartes
            for carte in interdits:
                self._interdits.append(carte)

    
    def ajouteCarteInterdit(self, carte: CarteLettre):
        """Ajoute un carte interdit de plus (si besoin)"""
        self._interdits.append(carte)
    
    def getInterdits(self) -> list[CarteLettre]:
        """Renvoi la liste des Cartes Valeurs interdits a ce tour 

        Seulement utile pour les cartes de type TypeAction.INTERDIT"""
        return self._interdits.copy()
    
    def __str__(self):
        actionStr = str(self.val())
        if self == TypeAction.INTERDIT:
            actionStr += "[" + "".join(map(str, self._interdits)) + "]"
        
        return actionStr
    
if __name__ == "__main__":

    c1: Carte = CarteAction(TypeAction.INTERDIT, [CarteLettre(l) for l in "ABCDEFG"])
    c2: Carte = CarteLettre("A")
    c3: Carte = CarteAction(TypeAction.ECHANGER)
    c4: Carte = CarteAction(TypeAction.INTERDIT, [CarteLettre(l) for l in "ABCDEFG"])
    c5: Carte = CarteAction(TypeAction.INTERDIT, [CarteLettre(l) for l in "FGE"])
    # for c in c1.getInterdits():
    #     print(c)
    lst = [c1, c2, c3]
    print(tuple(map(str,lst)))

    assert c3 in lst
    assert "A" in lst
    assert TypeAction.INTERDIT in lst
    assert c1.getInterdits() == c4.getInterdits()
    assert c1.getInterdits() != c5.getInterdits()
    assert c1.getInterdits() == list("ABCDEFG")
    assert TypeAction.MOINS4 not in lst
    assert str(c3) == "ECHANGER"
    assert str(TypeAction.ECHANGER_T) == "ECHANGER_T"
