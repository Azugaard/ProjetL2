import random
from Classes.Joueur import *
from Classes.Jeux import *
from Classes.Banana import *

class BananaSolitaire(Banana):

    def __init__(self, tailleTirage: int, langue: str = "FR", test = False):
        super().__init__("BananaSolitaire", tailleTirage, 1, langue, test)

    #? jsp quoi ajouter ici
