from Classes.Jeux import Jeu


class ChiffresEtLettres(Jeu):

    def __init__(self, joueursMax: int = 2, nbRounds: int = 6):
        super.__init__("ChiffresEstLettres", joueursMax)
        self._nbJeuxTotale = nbRounds*3
        self._nbJeuEnCours = 0
    
    def getJeuxTotale():
        """Renvoie le nombre total """
        return self._nbJeuEnCours
    
    def getNbJeuEncours():
        """Renvoie le nombre de jeu en cours"""
        return self._nbJeuEnCours