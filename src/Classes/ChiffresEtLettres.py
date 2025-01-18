from Classes.Jeux import Jeu
from Classes.Joueur import Joueur

class ChiffresEtLettres(Jeu):

    def __init__(self, joueursMax: int = 2, nbRounds: int = 2, tailleTirage: int = 10,
                modeScrabble: bool = False, tempsLimite: int = 60):
        super().__init__("ChiffresEtLettres", joueursMax)
        self._nbJeuxTotale = nbRounds*3 # premier jeu a l'index 0
        self._nbJeuEnCours = 0
        # self._modeScrabble = modeScrabble
        # self._tailleTirage = tailleTirage
        # self._tempsLimiteCEB = tempsLimite
        self._scores = {} ## format {pseudo: score}
    
    def initialiseScoreJoueur(self, pseudo: str):
        """Initialise le score pour un joueur donne a 0"""
        self._scores[pseudo] = 0

    def avancerNbJeu(self):
        """Avance le nombre de jeu par 1"""
        self._nbJeuEnCours += 1

    def getJeuxTotales(self):
        """Renvoie le nombre total """
        return self._nbJeuxTotale
    
    def getNbJeuEnCours(self):
        """Renvoie le nombre de jeu en cours"""
        return self._nbJeuEnCours
    
    def getScores(self):
        """Renvoie une copie du dictionnaire de scores"""
        return self._scores.copy()
    
    def getScoreJoueur(self, pseudo: str):
        """Renvoie le score pour un joueur identifie par son SID"""
        return self._scores[pseudo]
    
    def ajoutePoints(self, nouveauxPoints: int, pseudo: str) -> int:
        """Addition les points passes en parametre au joueur passe en parametre
        et renvoie la nouvelle somme des points"""
        self._scores[pseudo] = self.getScoreJoueur(pseudo) + nouveauxPoints
        return self._scores[pseudo]
    