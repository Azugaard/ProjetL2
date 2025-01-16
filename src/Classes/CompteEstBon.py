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
    

    def verifUneTentative(self, expression: str) -> tuple[bool, int]:
        """
        Verifie si le tentative du joueur est valide, puis applique l'operation souhaitee

        @param (str) expression: l'expression mathematique saisait. Il ne doit PAS avoid d'espaces entre les opererands et l'operateur. (ex: "321+8383838=8384159")

        @returns (tuple[bool, int, int, int])
                                    Si le string est un expression valide, renvoie (True, operand1, operand2, resultat de l'operation), 
                                    sinon si dvision par zero (False, -1, 0, -1)
                                    sinon (False, -1, -1, -1)
        """

        # on utilise du regex pour verifie que le string match bien + on recuper les operands et operateurs
        matched = re.match(r"^(\d+)([+\-*/])(\d+)=(\d+)$", expression)
        if matched is not None:
            a,c,b,d = matched.group(1,2,3,4)
            ai, bi, ci = int(a), int(b), int(c)

            # fait le calcule
            matched = 0
            if c == '+': matched = ai + bi
            if c == '-': matched = ai - bi
            if c == '*': matched = ai * bi
            if c == '/': 
                if bi == 0: # division by 0
                    return (False, -1, 0, -1)
                matched = ai // bi

            if matched == ci:
                return (True, ai, bi, ci)

        return (False, -1, -1, -1)
    

    def verificationTentativeComplete(self, etapes: list[str]):
        cartesEnMain = self.getNombresAUtiliser() 
        for et in etapes:
            verifUneTentative(et)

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