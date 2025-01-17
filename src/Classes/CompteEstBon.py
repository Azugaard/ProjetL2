import random, re
from Classes.Jeux import Jeu
from Classes.Joueur import Joueur

global reponseLaPlusOptimale
reponseLaPlusOptimale = -1000

class CompteEstBon(Jeu):

    OPERANDS_PIOCHABLE = list(range(1,11))*2 + [25, 50, 75, 100]
    OPERATEURS = ['+', '-', '*', '/']

    def __init__(self, joueursMax: int, test=False):
        super().__init__("CompteEstBon", joueursMax)
        if test == True:
            self._nombresAUtiliser = [1,2,3,4,5,6]
            self._aRetrouver = 16
        else:
            self._aObtenir = random.randint(101, 999) # le nombre que les joueurs doivent retrouver
            self._nombresAUtiliser = [] # les 6 nombres qu'a le joueur pour trouver a reponse
        self._reponsesJoueurs = {} # dict de form: {pseudo: nombre_calcule}
    

    def _verifUneTentative(self, expression: str) -> tuple[bool, int]:
        """
        Verifie si le tentative du joueur est valide, puis applique l'operation souhaitee

        @param (str) expression: l'expression mathematique saisait. Il ne doit PAS avoid d'espaces entre les opererands et l'operateur. (ex: "321+8383838=8384159")

        @returns (tuple[bool, int, int, int])
                                    Si le string est un expression valide, renvoie (True, operand1, operand2, resultat de l'operation), 
                                    sinon si dvision par zero (False, -1, 0, -1)
                                    sinon (False, -1, -1, -1)
        """

        # on utilise du regex pour verifie que le string match bien + on recuper les operands, operateurs et le resultat
        matched = re.match(r"^(-?\d+)([+\-*/])(-?\d+)=(-?\d+)$", expression)
        if matched is not None:
            a,c,b,d = matched.group(1,2,3,4)
            ai, bi, di = int(a), int(b), int(d)

            # fait le calcule
            matched = 0
            if c == '+': matched = ai + bi
            if c == '-': matched = ai - bi
            if c == '*': matched = ai * bi
            if c == '/': 
                if bi == 0: # division by 0
                    return (False, -1, 0, -1)
                matched = ai // bi

            # verifie si l'operation entre les deux operandes donne le resultat donne
            if matched == di:
                return (True, ai, bi, di)

        return (False, -1, -1, -1)
    

    def verificationTentativeComplete(self, etapes: list[str]):
        """ Verifie que toutes les etapes dans la tentative
        envoyee sont valide c.a.d. pas de cartes echangees / inventees,
        pas de division par 0, syntax correcte

        @param (list[str]) etapes: liste d'etapes effectuees par le joueur (ex. forme ["1+2=3",...])

        @returns (tuple[bool, int]) 
                si la tentative est bonne, un tupple (True, resultat final) est renvoye,
                sinon (False, code d'erreur) est renvoye (1-division par 0, 2-autre probleme, 3-operandes pas dans la main)
        """
        cartesEnMain = self.getNombresAUtiliser() 
        resFinal = -1;
        for i, et in enumerate(etapes):
            correct, op1, op2, res = self._verifUneTentative(et)
            # cas: division par zero
            if not correct and op2 == 0:
                return (False, 1)
            # un autre probleme
            elif not correct:
                return (False, 2)
            else:
                if op1 in cartesEnMain and op2 in cartesEnMain:
                    cartesEnMain.remove(op1)
                    cartesEnMain.remove(op2)

                    cartesEnMain.append(res)
                    if i == len(etapes)-1:
                        resFinal = res
                else: # operandes pas dans la main
                    return (False, 3)
        return (True, resFinal)


    def genereNombresAUtiliser(self) -> list[int]:
        """
        Genere les 6 nombres que les joueur doivent utiliser.
        Ils sont mis directement dans l'attribute nombresAUtiliser et dans les mains des joueurs
        """
        pourChoisir = CompteEstBon.OPERANDS_PIOCHABLE.copy()
        random.shuffle(pourChoisir)
        for _ in range(6):
            self._nombresAUtiliser.append(pourChoisir.pop())
        
        # on initialise tout les mains des joueurs
        for joueur in self.getJoueurs():
            joueur.setMain(self._nombresAUtiliser.copy())

        return self._nombresAUtiliser.copy()

    def _reponseOptimale():
        """Calcule la meilleure reponse possible avec des nombres donne"""
        pass

    def calculerGagnants(self) -> list[str]:
        """Calcule le classement pour une partie de CEB
        
        @returns tableau de strings pour permettre l'affichage des resultats
        """
        reponseLePlusProche = ["", -1000, 1000] # pseudo, reponse, temps

        #! commented out as _reponseOptimale isnt defined yet, so this
        #! method returns at least the list of scores for now
        # reponseOptimal = self._reponseOptimal()
        # # on voit si y a quelqu'un qui a trouve la reponse optimale
        # for pseudo, (resultat, temps) in self._reponsesJoueurs.items():
        #     if resultat == reponseOptimal and temps < reponseLePlusProche[2]:
        #         reponseLePlusProche = [pseudo, reponseOptimal, temps]
        
        # if reponseLePlusProche[0] == "": # y a personne qui a trouve la reponse optimale
        #     for pseudo, (resultat, temps) in self._reponsesJoueurs.items():
        #         difference = abs(reponseOptimal-resultat)
        #         if (difference < reponseLePlusProche[2]
        #             or (difference == reponseLePlusProche[2] and temps < reponseLePlusProche[2])):
        #             reponseLePlusProche = [pseudo, reponseOptimal, temps]
        
        resultats = []
        for pseudo, (resultat, temps) in self._reponsesJoueurs.items():
            if not(resultat ==-1 and temps==0):
                if (pseudo == reponseLePlusProche[0]):
                    resultats.insert(0, "----------------")
                    resultats.insert(0, f"gagnant: {pseudo}: {resultat} ({temps}s)")    
                else:
                    resultats.append(f"{pseudo}: {resultat} ({temps}s)")
            else:
                resultats.append(f"{pseudo} n'a pas répondu à temps loser")
        return resultats




    def toutesLesReponses(self) -> bool: 
        """Renvoie un boolean disant si on a toutes les reponses des joueurs"""
        return len(self._reponsesJoueurs) == self._joueursMax

    def getNombresAUtiliser(self) -> list[int]:
        """Renvoi les nombres de base que doit utiliser les joueurs"""
        return self._nombresAUtiliser.copy()
    
    def getAObtenir(self) -> int:
        """Renvoie le nombre a retrouve"""
        return self._aObtenir
    
    def setReponseJoueur(self, reponse: int, temps: int,  joueur: Joueur):
        """Enregistre la reponse et le temps donne pour le joueur donne"""
        self._reponsesJoueurs[joueur.getNom()] = (reponse, temps)

if __name__ == "__main__":

    ceb = CompteEstBon(1, 1, test=True)

    assert (False, -1, -1, -1) == ceb._verifUneTentative("12++10=20")
    assert (True, 9, 10, 21) != ceb._verifUneTentative("9+10=21")
    assert (True, 77, 11, 7) == ceb._verifUneTentative("77/11=7")
    assert (True, 16) == ceb.verificationTentativeComplete(["6*2=12", "12+4=16"])
    # operandes pas en main
    assert (False, 3) == ceb.verificationTentativeComplete(["6*0=0", "12+4=16"])