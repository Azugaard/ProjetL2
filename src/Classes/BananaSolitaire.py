from Classes.Joueur import *
from Classes.Jeux import *
from Classes.Banana import *

# Cette classe est plutot solitaire ici

class BananaSolitaire(Banana):

    def __init__(self, tailleTirage: int, langue: str = "FR", demo = False):
        super().__init__("BananaSolitaire", tailleTirage, 1, langue, demo)
