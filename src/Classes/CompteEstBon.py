import random, re
from Classes.jeux import Jeu
from Classes.joueur import Joueur


class CompteEstBon(Jeu):

    OPERANDS_PIOCHABLE = list(range(1,11))*2 + [25, 50, 75, 100]
    OPERATEURS = ['+', '-', '*', '/']

    def __init__(self, joueursMax: int, tempsLimite: int, ):
        super().__init__("CompteEstBon", joueursMax)
        self._tempsLimite = tempsLimite
        self._aRetrouver = random.randint(101, 999) # le nombre que les joueurs doivent retrouver
        self._nombresAUtiliser = [] # les 6 nombres qu'a le joueur pour trouver a reponse
        self._reponsesJoueurs = {} # dict de form: {socketId: nombre_calcule}
    
    def tentativeJoueur(self, expression: str) -> tuple[bool, int]:
        """
        Verifie si le tentative du joueur est valid, puis applique l'operation souaitee

        @param (str) expression: l'expression mathematique saisait. Il ne doit PAS avoid d'espaces entre les opererands et l'operateur. (ex: "321+8383838")

        @returns (tuple[bool, int]) Il est ideal de aussi calculer le resultat ici.
                                    Si le string est un expression valid, renvoi (True, resultat de l'operation), sinon (False, 0)
        """
        #? when do we remove the operands from the player's hand
        #? when do we add the result to the player's hand

        # on utilise du regex pour verifie que le string match bien + on recuper les operands et operateurs
        matched = re.match(r"^(\d+)([+\-*/])(\d+)$", expression)
        if matched is not None:
            a,c,b = matched.group(1,2,3)
            ai, bi = int(a), int(b)

            # fait le calcule
            matched = 0
            if c == '+': matched = ai + bi
            if c == '-': matched = ai - bi
            if c == '*': matched = ai * bi
            if c == '/': matched = ai // bi

            return (True, matched)

        return (False, 0)
    
    def genereNombresAUtiliser(self) -> list[int]:
        """
        Genere les 6 nombres que les joueur doivent utiliser.
        Ils sont mis directement dans l'attribute nombresAUtiliser et dans les mains des joueurs
        """
        pourChoisir = ComptEstBon.OPERANDS_PIOCHABLE.copy()
        random.shuffle(pourChoisir)
        for _ in range(6):
            self._nombresAUtiliser.append(pourChoisir.pop())
        
        # on initialise tout les mains des joueurs
        for joueur in self.getJoueurs():
            joueur.setMain(self._nombresAUtiliser.copy())

        return self._nombresAUtiliser

    def calculerGagnants(self):
        pass


    def getNombresAUtiliser(self) -> list[int]:
        """Renvoi les nombres de base que doit utiliser les joueurs"""
        return self._nombresAUtiliser.copy()
    

if __name__ == "__main__":

    ceb = CompteEstBon(1, 1)

    assert (False, 0) == ceb.tentativeJoueur("12++10")
    assert (True, 21) != ceb.tentativeJoueur("9+10")
    assert (True, 7) == ceb.tentativeJoueur("77/11")