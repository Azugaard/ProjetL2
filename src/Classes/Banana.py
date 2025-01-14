class Banana(Jeu, ABC):
    REGIME = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)

    def __init__(self, joueursMax: int = 8):
        super().__init__("BANANA", joueursMax)
        self._tentativesJoueurs = {}

    def motEstValide(self, mot: str) -> bool:
        return (mot in Jeu.dictionnaire)

    def grilleEstValide(self, mot: str) -> bool:
        return  and motEstValide(mot)