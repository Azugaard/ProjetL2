class Banana(Jeu, ABC):
    REGIME = list("JKQWXY" + "GHZ"*2 + "BFPV"*3 + "CDM"*4 + "L"*7 + "NORSTU"*9 + "I"*12 + "A"*14 + "E"*21)

    def __init__(self, joueursMax: int = 8, ):
        super().__init__("BANANA", joueursMax)
        self._tentativesJoueurs = {} # {pseudo: {"mot": str, "pts": int}

    
    def resetJeu(self):
        self._tentativesJoueurs = {}
        # self._joueurs = [] # _joueurs privé à Jeu
        for joueur in self.getJoueurs(): # vider tout les joueurs
            self.enleveJoueur(joueur.getSocketId())
        self.setJeuEnCours(False)

    def piocheLettre(self, typelettre: str) -> str:
        """
    Dependant d'un type de lettre donné, renvoi au hasard un consonne ou un voyelle

    Si `typelettre` est:
    - "v": renvoyer un voyelle au hasard
    - "c": renvoyer un consonne au hasard
    """
    # TODO see if can be made better

    voyelle='AEIOUY'
    consonne='BCDFGHJKLMNPQRSTVWXZ' 
    if typelettre=='v':
        v2=random.choice([lettre for lettre in self.ALPHABET if lettre in voyelle])
        return v2
    elif typelettre=='c':
        c2=random.choice([lettre for lettre in self.ALPHABET if lettre in consonne])
        return c2

    def motEstValide(self, mot: str) -> bool:
        return (mot in Jeu.dictionnaire)

    def grilleEstValide(self, mot: str) -> bool:
    
    freqLT = toFreq(self._lettres) # frequences des lettres tirages
    freqMTent = toFreq(mot) # frequences du mot tentative
    return freqSousFreq(freqMTent, freqLT) and motEstValide