import random, os
from abc import ABC
from Classes.Joueur import *
from Classes.Cartes import *

def toFreq(strList: list[str]) -> dict[str, int]:
    """
    Construit un dictionnaire de frequences correspondant a chaque element
    qui est present dans strList

    @param (list[str]) strList: list (ou autre type iterable) contennant
                                des strings (avec repetitions possibles)
    @returns (dict[str,int]) pour chaque cle, sa valeur est combien de fois elle apparais dans strList

    Exemple:
    >>> toFreq("hellothere")
    {'h':2, 'e':3, 'l':2, 'o':1, 't':1, 'r':1}
    """
    frequencies = {}
    for s in strList:
        if s not in frequencies:
            frequencies[s] = 0
        frequencies[s] += 1
    return frequencies

def freqSousFreq(freq1: dict[str, int], freq2: dict[str, int]) -> bool:
    """
    Verifie que tout les lettres de freq1 apparaissent max le meme
    nombre de fois dans freq2 et minimum 1 fois (on peut pas avoir 
    un lettre qui est dans freq1 et pas freq2)

    @param (dict[str,int]) freq1, freq2: dictionnaire representant la frequence
                                         de chaque caractere dans un liste
    @returns (bool) True si pour tout caractere c de freq1, c dans freq2 et freq1[c] <= freq2[c]. 
                    Sinon False
    """
    
    # pour tout caractere c de freq 1, verifie qu'il est present dans freq 2
    # et que sa frequence dans freq1 ne depase pas celle de freq2
    return all([c in freq2 and freq1[c] <= freq2[c] for c in freq1])

class Jeu(ABC):
    
    def __init__(self, nomDuJeu: str, joueursMax: int = 1):
        self._nomDuJeu = nomDuJeu # "MPL" | "OptiMot"
        self._joueursMax = joueursMax
        self._jeuEnCours = False
        self._joueurs = []
    
    def ajouteJoueur(self, j: Joueur) -> bool:
        """
        Ajout un joueur si il y a de la place et si il n'y a personne avec le meme pseudo
        @param (Joueur) j: le joueur a ajouter
        @returns (bool) si le joueur a été ajouté ou non
        """
        # si il y a deja quelqu'un avec le meme pseudo
        dejaPresent = any([j.getNom().lower() == jj.getNom().lower() for jj in self._joueurs])

        if not dejaPresent and not self.estPlein():
            self._joueurs.append(j)
            return True
        return False
    
    def enleveJoueur(self, socketId: str) -> bool:
        """
        Ajoute un utilisateur dependant de son socketId
        @param (str) socketId: le socketId d'un jouer
        @returns (bool) si le joueur a ete enleve ou non
        """
        for i in range(len(self._joueurs)):
            if self._joueurs[i].getSocketId() == socketId:
                print(f"* SORTIE DE JOUER {self._joueurs[i].getNom()} *")
                self._joueurs.pop(i)
                return True
        print("* SORTIE D'UN UTILISATEUR NON INSCRIT *")
        return False
    
    def estPlein(self) -> bool:
        """Renvoi si le nombre de joueurs a atteint le nombre max de joueurs que peut avoir le jeu"""
        return len(self._joueurs) == self._joueursMax
    
    def setJoueursMax(self, limit: int):
        """Modifier le nombre nombre maximum de joueurs du jeu"""
        self._joueursMax = limit
    
    def setJeuEnCours(self, etat: bool):
        """Change si le jeu a demaree ou non"""
        self._jeuEnCours = etat

    def getNomDuJeu(self) -> str:
        """Renvoi le nom du jeu auquel appartien cette instance d'objet"""
        return self._nomDuJeu
    
    def getJoueursMax(self) -> int:
        """Renvoi le nombre maximum de joueurs du jeu"""
        return self._joueursMax

    def getNumJoueurs(self) -> int:
        """Renvoi combien de joueurs sont dans le jeu en ce momment"""
        return len(self._joueurs)

    def getJoueurs(self) -> list[Joueur]:
        """Renvoi une liste de tout les joueurs dans le jeu 
        
        (les objets Joueur sont des references aux objets original et **non pas des copies**)"""
        return self._joueurs.copy() 
    
    def getJoueurN(self, n: int) -> Joueur:
        """Renvoi le n-ieme joueur dans le jeu (si il existe), sinon None"""
        if n < len(self._joueurs):
            return self._joueurs[n]
    
    def getJoueurFromSockID(self, socketID: str) -> "(Joueur|None)":
        """Renvoi le joueur avec le socket ID correspondant s'il existe, sinon None"""
        joueur = None
        i = 0
        # pour chaque jouer, regarde si sont socketID match
        while i < len(self._joueurs) and joueur is None:
            if self._joueurs[i].getSocketId() == socketID:
                joueur = self._joueurs[i]
            i += 1
        
        return joueur
    
    def getJoueurFromPseudo(self, pseudo: str) -> "(Joueur|None)":
        "Renvoi le joueur avec le pseudo correspondant, si il existe, sinon None"
        joueur = None
        i = 0
        while i < len(self._joueurs) and joueur is None:
            if self._joueurs[i].getNom() == pseudo:
                joueur = self._joueurs[i]
            i += 1
        
        return joueur
    
    def getJeuEnCours(self) -> bool:
        """Renvoi si la partie de cette objet a deja demarree"""
        return self._jeuEnCours
    
    def __eq__(self, val: any) -> bool:
        """L'egalité d'un objet jeu est representé par son titre"""
        return self._nomDuJeu == val

class JeuLettre(Jeu, ABC):

    # attributes statiques de Class
    dictionnaire = {}
    for lang in ("FR", "EN"):
        dictionnaire[lang] = set(open(os.path.join(os.path.dirname(__file__), f"dictMots{lang}.txt"), "r").read().split("\n")) 
    
    lenMotMax = len(max(dictionnaire, key=lambda w: len(w))) #? I never use this?????

    def __init__(self, nomDuJeu: str, joueursMax: int = 1, langue: str = "FR"):
        super().__init__(nomDuJeu, joueursMax)
        self._langue = langue
    
    def setLangue(self, langue: str):
        """Met a jour la langue du dictionnaire de jeu"""
        # on le met a jour seulement si la langue existe
        if langue in JeuLettre.dictionnaire:
            self._langue = langue
            
    def getLangue(self) -> str:
        """Renvoi la language courant du dictionnaire de jeu"""
        return self._langue
    
    def estValide(self, mot: str) -> bool:
        """Renvoi si un mot donnee est present dans JeuLettre.dictionnaire"""
        #! tout les mots de JeuLettre.dictionnaire doivent etre en MAJUSCULE
        return mot.upper() in JeuLettre.dictionnaire[self._langue]

class PlusLongMot(JeuLettre):

    #? Changement Possible ?
    ALPHABET = list("JKQWXY" + "BCFGHPVZ"*2 + "DM"*3 + "L"*5 + "NORSTU"*6 + "I"*8 + "A"*9 + "E"*15)
    POINTS_LETTRES = toFreq(ALPHABET) # associe une frequence a chaque lettre

    def __init__(self, joueursMax: int = 2, lettresMax: int = 10, scrabble: bool = False, langue: str = "FR", demo: bool = False, nbDemo = 0):
        super().__init__("MPL", joueursMax, langue)
        self._tentativesJoueurs = {} # {pseudo: {"mot": str, "pts": int}
        self._lettres = ""
        self._typesLettres = [] # liste des types de lettres a que les joueurs vont choisir (consonnes et voyelles)
        self._numLettresMax = lettresMax
        self.modeScrabble = scrabble #! is public
        self._demo = demo
        self.nbDemo = nbDemo

    def ajouteTentativeJoueur(self, pseudo: str, tentative: str):
        """Ajout `tentative` pour le joueur `pseudo`"""
        self._tentativesJoueurs[pseudo] = {"mot": tentative, 
                                           "pts": self.calcValeurMot(tentative) if self.modeScrabble else len(tentative) 
                                           }
    
    #* redefines: Jeu::ajouteJoueur
    def ajouteJoueur(self, joueur: Joueur) -> bool:
        """Ajoute un joueur a la liste des joueurs"""
        dejaPresent = any(joueur.getNom().lower() == j.getNom().lower() for j in self._joueurs)
        
        if not dejaPresent and not self.estPlein(): # to avoid race conditions
            self._joueurs.append(joueur)
            return True
        return False
        
    def calcValeurMot(self, mot: str) -> int:
        """Calcule la valeur d'un mot dependant de PlusLongMot.POINTS_LETTRES"""
        return sum([PlusLongMot.POINTS_LETTRES[c] for c in mot])

    def resetJeu(self):
        self._tentativesJoueurs = {}
        # self._joueurs = [] # _joueurs privé à Jeu
        for joueur in self.getJoueurs(): # vider tout les joueurs
            self.enleveJoueur(joueur.getSocketId())
        self._typesLettres = []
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

    def genererLettres(self):
        """Genere les lettres de tirage pour la partie des joueurs"""
        if self._demo:
            if self.nbDemo == 0:
                lettres="CHOANT"
            else:
                lettres="GANUE"
        else:
            lettres=""
            # il faut 2 voyelles minimum d'apres nouveaux specifications
            lettres += self.piocheLettre("v")
            lettres += self.piocheLettre("v")
            for i in range(len(self._typesLettres)):
                lettres += self.piocheLettre(self._typesLettres[i])
        
        self._lettres = lettres

    
    def motMax(self, wordList: set[str] = None, lettresPermis: list[str] = None) -> tuple[str,int]:
        """
        Dans un liste de mots, trouve le mot qui a la plus grande
        valeur ET qui est construit avec max les memes occurrences
        de lettres qui sont present dans la liste donnee `lettres`

        @param (set[str]) wordList: l'ensemble de mots parmis lequels on va chercher le maximum
                                    Par default c'est notre dictionnaire JeuLettre.dictionnaire
        @param (list[str]) lettresPermis: de characteres contenant
                                          les occurences de lettres dont chaque mot dans wordList
                                          n'a pas le droit de depasser
        @returns (tuple[str,int]) le mot dans wordList qui a la plus grand valeur, et son valeur
        """
        # Les lettres default sont les lettres de tirage de la classe
        lettres = self._lettres if lettresPermis is None else lettresPermis
        wordList = JeuLettre.dictionnaire[self.getLangue()] if wordList is None else wordList
        baseFreqs = toFreq(lettres)

        motValMax = ("", 0)
        # for each word in our word list
        for word in wordList:
            # calculate the frequencies of all the letters of the word
            wordFreqs = toFreq(word)
            # Verifie que wordFreqs est "sous ensemble" de baseFreqs
            if freqSousFreq(wordFreqs,baseFreqs):

                if self.modeScrabble: # si on utilise la mode scrable
                    ptsSum = self.calcValeurMot(word)
                    if ptsSum > motValMax[1]:
                        motValMax = (word, ptsSum)
                else: # si on utilise la mode longueur
                    if len(word) > motValMax[1]: # if the current word is longer
                        motValMax = (word, len(word))
        
        return motValMax

    # redefines JeuLettre::estValide
    def estValide(self, mot: str) -> bool:
        """Verifie si un `mot` donné est valid par rapport aux lettres du jeu en cours et le dictionnaire

        Pour qu'un mot soit valid, il doit:
        - Avoir MAX le meme occurence de chaque lettre parmis le lettre de tirage
        - Etre present dans notre dictionnaire de mots qui sont valide

        @param (str) mot: le mot qu'on veut verifie la validite
        @returns (bool) si le mot est valid ou non
        """
        
        freqLT = toFreq(self._lettres) # frequences des lettres tirages
        freqMTent = toFreq(mot) # frequences du mot tentative
        return freqSousFreq(freqMTent, freqLT) and super().estValide(mot)

    def setLettresMax(self, limit: int):
        """Changer la longeur max d'un mot"""
        self._numLettresMax = limit
    
    def ajoutTypeLettre(self, val: str):
        """Ajoute d'un type de lettre pour le tirage"""
        self._typesLettres.append(val)
    
    def getTypesLettres(self) -> list[str]:
        """Renvoi les types de lettres pour le tirage"""
        return self._typesLettres.copy()

    
    def getLettresMax(self) -> int:
        """Renvoi la longeur max d'un mot"""
        return self._numLettresMax
    
    def getLettres(self) -> str:
        """Renvoi le string contennant les lettres random du jeu en cours"""
        return self._lettres
    
    def getTentativesJoueurs(self) -> dict[str, dict]:
        """Renvoi une dictionnaire des tentatives de tous les joueurs 
        Forme du dict: {pseudo: {"mot": str, "pts": int}}
        """
        return {pseudo:data.copy() for pseudo,data in self._tentativesJoueurs.items()}

    def numTentatives(self) -> int:
        """Renvoi combien de gens ont deja tenté un mot (et qui ont donc aussi reçu des points)"""    

        # Vue que quand quelqu'un fait un tentative, leur points sont mis dans _tentativesJoueurs
        # On peut compter combien de gens ont fait un tentative en comptent combien d'elements sont dans _tentativesJoueurs
        return len(self._tentativesJoueurs)

class OptiMot(JeuLettre):

    LISTE_LETTRES = "BGHJKQWXYZ" + "CDFPV"*2 + "LMNORTU"*3 +  "S"*4 + "AI"*5 + "E"*9
    strLettresInterdits = ["DJFOQ", "AWHCL","SNZUD", "MCSEP", "TRGIX", "SCFDT", "GEYDS", "DBCOH"]

    def __init__(self, joueursMax: int = 2, ptsMax: int = 50, langue: str = "FR"):
        super().__init__("OptiMot", joueursMax, langue)
        self._ptsMax = ptsMax
        # initialize la pioche avec tout les lettres avec les bonnes frequences
        self._pioche: list[Carte] = [CarteLettre(l) for l in OptiMot.LISTE_LETTRES] ## liste de Cartes
        random.shuffle(self._pioche)
        self._defausse: list[Carte] = [] # contient les cartes jetes des mains.
        #! ajouter cartes action
        self._plateau: list[str] = []
        self._actionsEnCours: list[tuple[CarteAction, int]] = [] # form: [(CarteAction, tourDebut),...]
        self._numTour = 0 # indice du joueur a qui c'est leur tour 
        self._scoresJoueurs = {} # forme: {pseudo: points}

    def distribuerCartes(self, premierManche=True):
        """Distribue 10 cartes a chaque joueur qui est dans le jeu,
        met des cartes initialles sur le plateau et initialise le dictionaire
        des scores, si besoin"""
        # on initialise le dico avec les scores des joueurs
        if premierManche:
            for j in self.getJoueurs():
                self.setScoreJoueur(j.getNom(), 0)
        # recoupere des cartes de plateau
        for ligne in self._plateau:
            for lettre in ligne:
                self.jeterDansDefausse(CarteLettre(lettre))
        self._plateau = []

        while len(self._plateau) < 5: # initiation du plateau
            nouvCart = self.piocherCarte(mettreEnMain=False)
            if nouvCart.estCarteAction(): # on peut pas placer un carte action sur le plateau
                self.jeterDansDefausse(nouvCart)
            else:
                self._plateau.append(nouvCart.val())
        self._plateau.append("") #? car la dernier ligne est vide a l'initiation? yes

        for joueur in self.getJoueurs(): # distribution des cartes au joueurs
            joueur.setMain([])
            for _ in range(10):
                joueur.ajouteEnMain(self.piocherCarte(mettreEnMain=False))

    def resetJeu(self):
        """
        Remet le jeu a son etat initial:
            - Vider et remettre tout les cartes du plateau dans la defausse
            - Prendre tout les cartes des mains des joueurs et les mettre dans la defausse
            - Reinitialiser le tour en cours et les carte actions en cours
        """

        # recoupere des cartes de plateau
        for ligne in self._plateau:
            for lettre in ligne:
                self.jeterDansDefausse(CarteLettre(lettre))
        self._plateau = []
        
        # recoupere les cartes des joueurs
        for joueur in self.getJoueurs():
            for carte in joueur.getMain():
                joueur.enleveDeMain(carte)
                self.jeterDansDefausse(carte)
        
        self._numTour = 0
        while self._actionsEnCours:
            self.jeterDansDefausse(self._actionsEnCours.pop()[0])
        


    def jouerLettres(self, cartesPosees: list[CarteLettre],
                    plateauModifie: list[str],
                    lignesAvecCouvrant: list[int]) -> "(list[int]|None)": 
        """
        Fonction qui traite les lettres (de)places par un joueur pendant son tour

        @param (list[str]) cartesPosees: liste de cartes que le joueur a pose
        @param (list[str]) plateauModifie: liste de mots du plateau fournis par le joueur courant
        @param (list[int]) lignesAvecCouvrant: les lignes du plateau où on a fait un recouvrement de carte dans plateauModifie

        @returns (list[int] | None) liste des index des lignes incorrectes, None si coup impossible
        """

        ## TODO revoir toutes les conditions qui ont ete comment out
        if len(cartesPosees) == 0:
            print("* COUP IMPOSSIBLE, FAUT POSER AU MOINS UNE CARTE *")
            return None

        # print("plateau modifie:")
        # for i in plateauModifie:
        #     print(i)

        moinsDe4 = False
        moinsDe5 = False
        lettresInterdits = set()
        # regarde quelles cartes actions sont en cours (qui affecterons ce tour)
        for carte, _ in self._actionsEnCours:
            if carte == TypeAction.INTERDIT:
                lettresInterdits.union(c.getInterdits())
            elif carte == TypeAction.MOINS4:
                moinsDe4 = True
            elif carte == TypeAction.MOINS5:
                moinsDe5 = True

        joueur = self.getJoueurEnCours()
        if any(not joueur.aEnMain(c) for c in cartesPosees):
            print("* ACTION IMPOSSIBLE, JOUEUR N'A PAS LES CARTES DONNEES EN MAIN *")
            return None

        if any(carte.val() in lettresInterdits for carte in cartesPosees):
            print("* IL EST INTERDIT DE POSER UN CARTE DE CETTE LETTRE *")
            return None

        lignesIncorrectes = []
        for ligne, mot in enumerate(plateauModifie):
            # si la ligne n'est pas vide ET le nouveau mot n'est pas egal au mot precedent
            if mot != "" and mot != self._plateau[ligne]:

                # si le mot n'est pas valide OU est plus long qu'un des restreints d'un carte action
                if (not self.estValide(mot)) or (moinsDe4 and len(mot) > 4) or (moinsDe5 and len(mot) > 5):
                    lignesIncorrectes.append(ligne)

        if len(lignesIncorrectes) == 0:
            #enlevement des cartes de joueur
            for c in cartesPosees:
                joueur.enleveDeMain(c)

            
            lignesAvecCouvrant.sort(reverse=True) # car nous allons pop les lignes apres, donc on part du plus grand indice pour eviter index erreur
            for i in lignesAvecCouvrant:
                ligne = plateauModifie[i]
                for c in ligne: # on met des cartes qui etait dans le mots enleves dans la defausee
                    carte = CarteLettre(c)
                    self.jeterDansDefausse(carte)
                plateauModifie.pop(i)
            
            self._plateau = plateauModifie

            # plateau a toujours 6 lignes
            while len(self._plateau) < 6:
                self._plateau.append("")

            print("cartes du joeur en cours: ", end = "")
            for c in self.getJoueurEnCours().getMain():
                print(c, end="")
            print("") # formatage

        return lignesIncorrectes


    def jouerActions(self, cartesPosees: list[CarteAction], cible: int = None):
        """
        Parse tout les cartes actions et effectue leurs actions

        @param (list[CarteAction]) cartes: liste des cartes actions qu'a pose le joueur
        @param (int) cible: si il y a un action ECHANGER qui echange avec un joueur specifique,
                            cette cible designe qui est le joueur avec qui echanger la main
        @returns: (bool) False si il existe un carte qui n'est pas dans la main du joueur, sinon True 
        """
        
        joueur = self.getJoueurEnCours()

        # on verifie si le joueur a toutes les cartes donnees en main
        for carte in cartesPosees:
            if not joueur.aEnMain(carte):
                return False
        
        #? ordre d'execution si pose ECHANGER et ECHANGER_T en meme temps
        for carte in cartesPosees:
            # si carte Echanger ET la cible est present et n'est pas soit meme ET la cible est un joueur existant
            if carte.val() == TypeAction.ECHANGER and cible not in (None, self._numTour) and 0 <= cible < self.getNumJoueurs():
                autreJoueur = self.getJoueurN(cible)
                mainAutreJoueur = autreJoueur.getMain()

                # echange la main de l'autre joueur avec la main de cette joueur
                autreJoueur.setMain(joueur.getMain())
                joueur.setMain(mainAutreJoueur)

            elif carte == TypeAction.ECHANGER_T:
                joueurs = self.getJoueurs()
                # retient la premier main
                premierMain = joueurs[0].getMain()
                # la main de chaque joueur a celui avant eux
                for i in range(1, len(joueurs)):
                    joueurs[i-1].setMain(joueurs[i].getMain())
                # la main du dernier joueur devient celui du premier joueur
                joueurs[-1].setMain(premierMain) 
            
            self.jeterDansDefausse(joueur.enleveDeMain(carte))
            # ajoute la carte action au liste de actions en cours
            self._actionsEnCours.append((carte, self._numTour))

        return True

    def piocherCarte(self, mettreEnMain: bool = True) -> Carte:
        """
        Pioche la carte qui est sur le haut du deck pioche courant.
        Si la pioche est vide, on le remplace par la defausse shufflé.
        
        @param (bool) mettreEnMain: modifie le fonctionnement interne du pioche
                            `True`: renvoi la carte pioché et met la aussi dans la main du joueur en cours
                            `False`: renvoi juste la carte pioché (**ATTENTION**: carte sera plus present dans main/pioche/defausse et donc pourrais etre perdu)
        
        @returns (Carte) l'objet carte pioché
        """

        if not self._pioche: # si la pioche est vide

            # deplace tout les cartes dans la defausse a la pioche
            self._pioche = self._defausse
            self._defausse = []

            # melange les cartes vue qu'il y a encore l'ordre du deck de pioche precedent
            random.shuffle(self._pioche)
        
        # prend la carte du haut et met la dans la main du joueur
        carte = self._pioche.pop()

        # la carte pioché est placé dans la main du joueur
        if mettreEnMain:
            self.getJoueurN(self._numTour).ajouteEnMain(carte)
        
        return carte
    
    def jeterCartes(self, aJeter: list[CarteLettre]) -> tuple[list[Carte], bool]:
        """
        - Jete des cartes de la main du joueur dans defausse.
        - Pioche le nombre de cartes jetees + 1
        - Renvoie une liste des nouvelles cartes + boolean de si c'est les nouelles cartes ou non (succees de jet)

        @param (list[CarteLettre) aJeter: liste de cartes a jeter/enlever de la main du joueur
        @returns liste des nouvelles cartes qu'a pioché le joueur si tout 
            c'est bien passe, aJeter s'il y avait un probleme
        @returns (liste[carte], bool) liste des nouvelles cartes pioché + si le jette ET la pioche ont ete possibles
        """
        joueur = self.getJoueurEnCours()

        # for c in aJeter:
        #     print(str(c))
        #     print(joueur.aEnMain(c))

        # if any([not joueur.aEnMain(c) for c in aJeter]):
        #     print("* JET DE CARTE IMPOSSIBLE, CARTE PAS PRESENT DANS MAIN DU JOUEUR *")
        #     return (aJeter, False)

        if len(aJeter) >= (len(self._pioche) + len(self._defausse)):
            print("* ECHANGE CARTES IMPOSSIBLE, PAS ASSEZ DE CARTES DANS LA PIOCHE *")
            return (aJeter, False)
        
        nouvCartes = []
        for carte in aJeter:
            self.jeterDansDefausse(joueur.enleveDeMain(carte))
            nouvCartes.append(self.piocherCarte())
        nouvCartes.append(self.piocherCarte())

        # for _ in range(len(aJeter)+1):
        #     nouvCartes.append(self.piocherCarte())
        return (nouvCartes, True)


    def prochainTour(self) -> int:
        """
        Passe le tour a celui du prochain joueur (modifie l'attribute direcetement)
        Enleve les cartes actions actives dont leur fin et a celui du nouveau tour
        
        @returns (int) renvoi la valeur du nouveau tour
        """
        self._numTour = (self._numTour+1) % self.getNumJoueurs()

        # enleve les cartes actions de cette tour
        i = len(self._actionsEnCours)-1
        while i >= 0: # on iter a l'envere pour eviter des incoherences d'indice quand on pop
            # si cette action se termine a ce tour
            if self._actionsEnCours[i][1] == self._numTour:
                # enleve la cartes actions terminé et met la dans la defausse
                self.jeterDansDefausse(self._actionsEnCours.pop(i)[0])
            i -= 1
        
        return self._numTour
    
    def enleveJoueur(self, socketId: str) -> bool:
        quiPart = self.getJoueurFromSockID(socketId)
        if quiPart is None: # si le joueur n'existe pas
            return False
        # jete tout les cartes du joueur partant dans la defausse
        self.jeterDansDefausse(*quiPart.getMain())

        return super().enleveJoueur(socketId)

    def jeterDansDefausse(self, *cartes: Carte):
        """
        Ajout des cartes donnee dans la defausse

        @param (Carte) *cartes: ensemble de n arguments de Cartes a mettre dans la defausse
        """
        for carte in cartes:
            self._defausse.append(carte)

    def setPtsMax(self, nouvPts: int):
        self._ptsMax = nouvPts

    def setScoreJoueur(self, pseudo: str, nbPoints: int):
        """Met a jour le score d'un joueur a partir de leur pseudo"""
        self._scoresJoueurs[pseudo] = nbPoints
    
    def getJoueurEnCours(self) -> Joueur:
        return self.getJoueurN(self._numTour)
    
    def getActionsEnCours(self) -> list[tuple[CarteAction, int]]:
        """Renvoie les actions qui sont en cours pour cette tour"""
        return self._actionsEnCours.copy()
    
    def getPtsMax(self) -> int:
        return self._ptsMax
    
    def getTaillePioche(self) -> int:
        """Renvoie la taille de pioche"""
        return len(self._pioche) + len(self._defausse)
    
    def getPlateau(self) -> list[str]:
        """Renvoie une copie de plateau"""
        return self._plateau.copy()
    
    def getScoreJoueur(self, pseudo: str):
        """Retourne les points du joueur passer en parametre"""
        return self._scoresJoueurs[pseudo]
    
    def getScoresJoueurs(self) -> dict:
        """Renvoie une copie du dictionnaire des points de la forme: {pseudo: pts}"""
        return self._scoresJoueurs.copy()
    
    def getNumTour(self) -> int:
        """Renvoie le numero indicant a qui c'est le tour"""
        return self._numTour

    #!!!!!!!! que pour les testes
    def _setPlateau(self, liste: list[str]):
        self._plateau = liste.copy()

    # testing
if __name__ == "__main__":

    OM = OptiMot()
    j1 = Joueur("fish", "randomId")
    j2 = Joueur("shark", "ranomdId2")
    OM.ajouteJoueur(j1)
    OM.ajouteJoueur(j2)
    c1: Carte = CarteLettre("e")
    c2: Carte = CarteLettre("b")
    c3: Carte = CarteLettre("c")
    cA: Carte = CarteAction(TypeAction.ECHANGER)
    cA2: Carte = CarteAction(TypeAction.MOINS4)
    j1.ajouteEnMain(cA)
    j1.ajouteEnMain(c1)
    j1.ajouteEnMain(c2)
    print("main j1:", *list(map(str, j1.getMain())))
    # OM.jeterCartes([c1, c3])
    # print("main j1:", *list(map(str, j1.getMain())))
    print(OM.jouerActions([cA2]))
    OM._setPlateau(["h", "c", "d", "f", "i"])
    LI = OM.jouerLettres([CarteLettre("b"), CarteLettre("e")], ["h", "bec", "dee", "f", "i"], [1])
    print("LI",LI)
    print("main j1: ", *list(map(str, j1.getMain())))
    print(OM.getPlateau())
                         

    print("ASSERTION UNIT TESTING")

    plm = PlusLongMot()
    testWords = set(("hi", "there", "my", "theater", "the", "man"))
    # import time
    LETTRES = "DOPNAEURIHQIAAS" # lettres pour ANAPHRODISIAQUE
    plm._lettres = LETTRES
    JDIC = JeuLettre.dictionnaire["FR"] # dictionnaire de tout les mots valides
    
    #* note: pour les testes de estValide() avec un check dans JDIC, je sais que cette
    #*       check JDIC est aussi present dans estValide() mais je le reteste ici pour
    #*       montrer que c'est bien correcte

    print("TESTING: Plus Long Mot")
    assert plm.estValide("EURO") # euro avec LETTRES
    assert plm.estValide("RIS") # ris avec LETTRES
    assert not plm.estValide("DOPAMINE") and "DOPAMINE" in JDIC # dopamine pas avec LETTRES mais il est dans JDIC
    assert plm.estValide("HEUR") # heur avec LETTRES
    assert not plm.estValide("ERREUR") and "ERREUR" in JDIC # erreur pas avec LETTRES car trop de R et E, mais il est dans JDIC
    assert not plm.estValide("JANGO") and "JANGO" not in JDIC # jango pas avec LETTRES et est pas dans JDIC

    assert plm.motMax()[0] == "ANAPHRODISIAQUE" # c'est un mot a 15characteres et il est fait avec ces lettres (le seul)
    #* tout mots 15char avec les lettres LETTRES pour prouver au dessus
    lstMotsMax = set()
    for word in JDIC:
        freqLettres = toFreq(LETTRES)
        freqMot = toFreq(word)
        if len(word) == 15 and freqSousFreq(freqMot, freqLettres):
            lstMotsMax.add(word)
    # il y a un seul mot a 15 lettre dans JDIC fait avec LETTRES ET cette mot est "ANAPHRODISIAQUE" 
    assert len(lstMotsMax) == 1 and "ANAPHRODISIAQUE" in lstMotsMax

    LETTRES = "".join(PlusLongMot.ALPHABET)*5
    plm._lettres = LETTRES
    plm.motMax()


    print("TESTING: Opti'Mot")

    opm = OptiMot()
    p1 = Joueur("fish", "123")
    p2 = Joueur("shark", "456")
    opm.ajouteJoueur(p1)
    opm.ajouteJoueur(p2)

    # verification que joueurs present
    assert p1 in opm.getJoueurs()
    assert p2 in opm.getJoueurs()

    # verifie qu'on pioche bien les cartes
    carteTop = opm._pioche[-1]
    assert carteTop == opm.piocherCarte(mettreEnMain=False)

    # verifie qu'on a toujours les memes cartes apres le switch entre defausse et pioche quand pioche vide
    piochetmp = opm._pioche
    opm._defausse = opm._pioche
    opm._pioche = []
    piochetmp.append(opm.piocherCarte(mettreEnMain=False))
    assert all(opm._pioche.count(carte) == piochetmp.count(carte) for carte in piochetmp)

    

