import random, re
from Classes.Jeux import Jeu
from Classes.Joueur import Joueur

global reponseLPO1, reponseLPO2
##* on peut avoir deux reponses optimales si c'est pas le nombre
##* exacte, meme ecart mais une fois c'est plus, l'autre fois c'est moins
reponseLPO1 = -1000 # reponseLaPlusOptimal1 
reponseLPO2 = -1000 # reponseLaPlusOptimal2


class CompteEstBon(Jeu):

    OPERANDS_PIOCHABLE = list(range(1,11))*2 + [25, 50, 75, 100]
    OPERATEURS = ['+', '-', '*', '/']

    def __init__(self, joueursMax: int, tempsLimite = 60, demo=False):
        super().__init__("CompteEstBon", joueursMax)
        if demo == True:
            self._aObtenir = 961
        else:
            self._aObtenir = random.randint(101, 999) # le nombre que les joueurs doivent retrouver
        self._nombresAUtiliser = [] # les 6 nombres qu'a le joueur pour trouver a reponse
        self._reponsesJoueurs = {} # dict de form: {pseudo: nombre_calcule}
        self._tempsLimite = tempsLimite
        self._demo = demo
    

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
        if self._demo:
            self._nombresAUtiliser = [7,3,6,5,100,2]
        else: 
            pourChoisir = CompteEstBon.OPERANDS_PIOCHABLE.copy()
            random.shuffle(pourChoisir)
            for _ in range(6):
                self._nombresAUtiliser.append(pourChoisir.pop())
        
        # on initialise tout les mains des joueurs
        for joueur in self.getJoueurs():
            joueur.setMain(self._nombresAUtiliser.copy())

        # on calcule la / les reponse(s) optimale(s)
        self._reponseOptimale(res=-1, listeNombres= self._nombresAUtiliser, premiereIteration=True)

        return self._nombresAUtiliser.copy()

    def _reponseOptimale(self, res = -1, listeNombres = None, stringCalc = "", premiereIteration = False):
        """Calcule la meilleure reponse possible avec des nombres donnes"""
        global reponseLPO1, reponseLPO2
        listeNombres = [] if listeNombres is None else listeNombres

        if premiereIteration:
            for i, elem in enumerate(listeNombres):
                nouvListe = listeNombres.copy()
                nouvListe.pop(i)
                self._reponseOptimale(res = elem, listeNombres=nouvListe, stringCalc=str(elem))
        else:
            if reponseLPO1 == self._aObtenir: # reponse exacte deja trouve
                return None
            elif res == self._aObtenir: # reponse exacte trouve ici
                reponseLPO1 = res
                print(stringCalc)
                return None
            # print(res)
            difference1 = abs(self._aObtenir - res)
            difference2 = abs(self._aObtenir - reponseLPO1)
            if difference1 < difference2: # on a trouve une reponse plus optimale que precedement trouve
                reponseLPO1 = res
            elif difference1 == difference2 and res != reponseLPO1: # on a deux reponses optimale equivalentes
                reponseLPO2 = res            
            for i, elem in enumerate(listeNombres): # on continue le recherche
                nouvListe = listeNombres.copy()
                nouvListe.pop(i)
                self._reponseOptimale(res+elem, nouvListe, "("+stringCalc+"+"+str(elem)+")")
                ## deux possibilite pour - car a-b != b-a (en general)
                self._reponseOptimale(res-elem, nouvListe, "("+stringCalc+"-"+str(elem)+")")
                self._reponseOptimale(elem-res, nouvListe, "("+str(elem)+"-"+stringCalc+")")
                self._reponseOptimale(res*elem, nouvListe, "("+stringCalc+"*"+str(elem)+")")
                ## deux possibilite pour / aussi
                if elem != 0 and res % elem == 0 : # cas de division entiere
                    self._reponseOptimale(res//elem, nouvListe, "("+stringCalc+"/"+str(elem)+")")
                if res != 0 and elem % res == 0:
                    self._reponseOptimale(elem//res, nouvListe, "("+str(elem)+"/"+stringCalc+")")
                    

    def calculerGagnants(self) -> list[str]:
        """Calcule le classement pour une partie de CEB
        
        @returns tableau de strings pour permettre l'affichage des resultats
        """
        # reponseLePlusProche = ["", -1000, 1000] # pseudo, reponse, temps

        deuxRepOptimales = (True if abs(self._aObtenir - reponseLPO1) == abs(self._aObtenir - reponseLPO2) else False)
        
        gagnants = []
        meilleuresReponses = [-10000]

        # on voit si y a quelqu'un qui a trouve la reponse optimale
        for pseudo, resultat in self._reponsesJoueurs.items():
            if not deuxRepOptimales:
                if resultat == reponseLPO1:
                    gagnants.append(pseudo)
            else: # deux reponses optimales
                if resultat == reponseLPO1 or resultat == reponseLPO2:
                    gagnants.append(pseudo)

        if len(gagnants) == 0: # y a personne qui a trouve la reponse optimale
            for pseudo, resultat in self._reponsesJoueurs.items():
                # A - ancienne, N - nouvelle
                differenceA1 = abs(reponseLPO1 - meilleuresReponses[0])
                differenceN1 = abs(reponseLPO1 - resultat)
                differenceA2 = abs(reponseLPO2 - meilleuresReponses[0])
                differenceN2 = abs(reponseLPO2 - resultat)

                if not deuxRepOptimales:
                    if differenceN1 < differenceA1:
                        gagnants = [pseudo]
                    elif differenceA1 == differenceN1:
                        gagnants.append(pseudo)
                else:
                    if (differenceN1 < differenceA1 
                    or differenceN2 < differenceA2):
                        gagnants = [pseudo]
                        meilleuresReponses = [resultat]
                    elif (differenceN1 == differenceA1
                    or differenceN2 == differenceA2):
                        gagnants.append(pseudo)
                        meilleuresReponses.append(resultat)

        resultats = {}
        for pseudo, resultat in self._reponsesJoueurs.items():
            if (pseudo in gagnants):
                    pointsGagnes = 10 if (resultat == reponseLPO1 or resultat == reponseLPO2) else 7  
                    resultats[pseudo] = pointsGagnes
            else:
                resultats[pseudo] = 0
        
        return resultats


    def toutesLesReponses(self) -> bool: 
        """Renvoie un boolean disant si on a toutes les reponses des joueurs"""
        return len(self._reponsesJoueurs) == self.getNumJoueurs()

    def getNombresAUtiliser(self) -> list[int]:
        """Renvoi les nombres de base que doit utiliser les joueurs"""
        return self._nombresAUtiliser.copy()
    
    def getAObtenir(self) -> int:
        """Renvoie le nombre a retrouve"""
        return self._aObtenir

    def setReponseJoueur(self, reponse: int, joueur: Joueur):
        """Enregistre la reponse et le temps donne pour le joueur donne"""
        self._reponsesJoueurs[joueur.getNom()] = reponse

    ##! pour tester
    def setAObtenir(self, num: int):
        """Set un nouvel nombre a obtenir (pour pouvoir teste _reponseOptimal)"""
        self._aObtenir = num

if __name__ == "__main__":

    ceb = CompteEstBon(1, 1, test=True)

    assert (False, -1, -1, -1) == ceb._verifUneTentative("12++10=20")
    assert (True, 9, 10, 21) != ceb._verifUneTentative("9+10=21")
    assert (True, 77, 11, 7) == ceb._verifUneTentative("77/11=7")
    # assert (True, 16) == ceb.verificationTentativeComplete(["6*2=12", "12+4=16"])
    print(ceb.verificationTentativeComplete(["6*2=12", "12+4=16"]))
    # operandes pas en main
    assert (False, 3) == ceb.verificationTentativeComplete(["6*0=0", "12+4=16"])
    # ceb._reponseOptimale(listeNombres=ceb.getNombresAUtiliser(), premiereIteration=True)
    # assert reponseLPO1 == ceb._aObtenir
    ceb.setAObtenir(960)
    ceb._reponseOptimale(listeNombres=[7,3,6,5,100,2], premiereIteration=True)
    print("LPOs: ", reponseLPO1, reponseLPO2, "aObtenir:", 960)