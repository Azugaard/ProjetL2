import random, json, os
from itertools import permutations
from abc import ABC, abstractmethod

class Joueur:
    def __init__(self, nom: str, socketId: str):
        self._nom = nom
        self._socketId = socketId
        self._main = [] # cartes du joueur
    
    def getNom(self) -> str:
        """Renvoie le pseudo du joueur"""
        return self._nom 
    
    def getSocketId(self) -> str:
        """Renvoie le socketId du jouer """
        return self._socketId

    def getMain(self) -> list[str]:
        """Renvoi une liste des cartes dans la main du joueur"""
        return self._main.copy()
    
    def aEnMain(self, carte: str) -> bool:
        """Renvoi si le joueur a cette carte en main"""
        return carte in self._main

    def ajouteCarte(self, carte: str):
        """Ajoute un carte a la main du joueur"""
        self._main.append(carte)
    
    def enleveCarte(self, carte: str) -> str:
        """
        Enleve un carte de la main du joueur qui correspond a celui donné

        @param `carte`: la carte a enleve de la main du joueur
        @returns string du carte enleve ou "" si la carte n'est pas present dans la main
        """
        if carte in self._main:
            i = self._main.index(carte)
            return self._main.pop(i)
        return ""
    
    def __str__(self):
        return self._nom + ": " + str(self._main)

class CarteValeur:

    def __init__(self, valeur: str):
        self._valeur = valeur
    
    def val(self) -> str:
        """Renvoi la valeur de cette carte"""
        return self._valeur

class TypeAction:
    """
    Enumeration des differents Types d'actions pour OptiMot
    """
    MOINS4 = 1
    MOINS5 = 2
    ECHANGER = 3
    ECHANGERT = 4
    INTERDIT = 5

class CarteAction:
    """
    Classe definit pour les cartes action pour OptiMot
    """

    def __init__(self, typeAct: TypeAction, interdits: list[CarteValeur] = None):
        self._typeAction = typeAct
        self._interdits = []
        if interdits is not None: # si une liste d'interdits est donné, recopie les cartes
            for carte in interdits:
                self._interdits.append(carte)

    
    def ajouteCarteInterdit(self, carte: CarteValeur):
        """Ajoute un carte interdit de plus (si besoin)"""
        self._interdits.append(carte)
    
    def getEffect(self) -> TypeAction:
        """Renvoi l'effect de cette carte"""
        return self._typeAction
    
    def getInterdits(self) -> list[CarteValeur]:
        """Renvoi la liste des Cartes Valeurs interdits a ce tour 

        Seulement utile pour les cartes de type TypeAction.INTERDIT"""
        return self._interdits.copy()

class Jeu(ABC):
    # attributes statiques de Class
    dictionnaire = set(open(os.path.join(os.path.dirname(__file__), "dictMots.txt"), "r").read().split("\n"))
    motLenMax = len(max(dictionnaire, key=lambda w: len(w)))
    
    def __init__(self, nomDuJeu: str, joueursMax: int = 1):
        self._nomDuJeu = nomDuJeu
        self._joueursMax = joueursMax

        self._joueurs = []
    
    def ajouteJoueur(self, j: Joueur) -> bool:
        """
        Ajout un joueur si il y a de la place et si il n'y a personne avec le meme pseudo
        @param j: objet Joueur
        @returns boolean si le joueur a été ajouté ou non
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
        @param socketId: str le socketId d'un jouer
        @returns boolean si il a été enlevé ou non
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
    
    def getJoueurFromSockID(self, socketID: str) -> Joueur:
        """Renvoi le joueur avec le socket ID correspondant s'il existe, sinon None"""
        joueur = None
        i = 0
        # pour chaque jouer, regarde si sont socketID match
        while i < len(self._joueurs) and joueur is None:
            if self._joueurs[i].getSocketId() == socketID:
                joueur = self._joueurs[i]
            i += 1
        
        return joueur




class PlusLongMot(Jeu):
    ALPHABET=['A','A','A','A','A','A','A','A','A','E','E','E','E','E','E',
    'E','E','E','E','E','E','E','E','E','I','I','I','I','I','I','I','I',
    'O','O','O','O','O','O','U','U','U','U','U','U','Y','B','B','C','C','D','D','D','F','F','G','G','H','H','J','K',
    'L','L','L','L','L','M','M','M','N','N','N','N','N','N','P','P','Q','R',
    'R','R','R','R','R','S','S','S','S','S','S','T','T','T','T','T','T','V',
    'V','W','X','Z','Z']
    #? Changement Possible ?
    # ALPHABET = list("JKQWXY" + "BCFGHPVZ"*2 + "DM"*3 + "L"*5 + "NORSTU"*6 + "I"*8 + "A"*9 + "E"*15)

    def __init__(self, joueursMax: int = 2, lettresMax: int = 10):
        super().__init__("PlusLongMot", joueursMax)
        self._tentativesJoueurs = {} # {pseudo: {"mot": str, "pts": int}
        self._lettres = ""
        self._numLettresMax = lettresMax

    def getLettresMax(self) -> int:
        """Renvoi la longeur max d'un mot"""
        return self._numLettresMax
    
    def setLettresMax(self, limit: int):
        """Changer la longeur max d'un mot"""
        self._numLettresMax = limit
    
    def getLettres(self) -> str:
        """Renvoi le string contennant les lettres random du jeu en cours"""
        return self._lettres
    
    def getTentativesJoueurs(self) -> dict[str, dict]:
        """Renvoi une dictionnaire des tentatives de tous les joueurs de form {pseudo: tentative}"""
        return self._tentativesJoueurs.copy()

    def numTentatives(self) -> int:
        """Renvoi combien de gens ont deja tenté un mot (et qui ont donc aussi reçu des points)"""    

        # Vue que quand quelqu'un fait un tentative, leur points sont mis dans _pointsJoueurs
        # On peut compter combien de gens ont fait un tentative en comptent combien d'elements sont dans _pointsJoueurs
        return len(self._tentativesJoueurs)

    def ajouteTentativeJoueur(self, pseudo: str, tentative: str):
        """Ajout `tentative` pour le joueur `pseudo`"""
        self._tentativesJoueurs[pseudo] = {"mot": tentative, "pts": len(tentative)}
        
    def resetJeu(self):
        self._tentativesJoueurs = {}
        self._joueurs = []

    # CHOICE : génère un "c" ou "v" pour PIOCHELETTRE
    def choice(self) -> str:
        if random.random() > 0.5:
            return "c"
        else: 
            return "v"
    
    # PIOCHELETTRE : génère une seule lettre par rapport à la
    # demande voyelle/consonne (ici actuellement généré aléatoirement
    # conformément au cahier des charges de la phase 1 (peut-etre avec cum_weights dans random.choices()))
    def piocheLettre(self, typelettre: str) -> str:
        """
        Dependant d'un type de lettre donné, renvoi au hasard un consonne ou un voyelle

        Si `typelettre` est:
        - "v": renvoyer un voyelle au hasard
        - "c": renvoyer un consonne au hasard
        """

        voyelle='AEIOUY'
        consonne='BCDFGHJKLMNPQRSTVWXZ' 
        if typelettre=='v':
            v2=random.choice([lettre for lettre in self.ALPHABET if lettre in voyelle])
            return v2
        elif typelettre=='c':
            c2=random.choice([lettre for lettre in self.ALPHABET if lettre in consonne])
            return c2

    # GENERERLETTRE : utilise nombreLettres fois PIOCHELETTRE pour
    # creer un mot
    def genererLettres(self, typesLettres: list[str]):
        """A partire d'un liste de strings 'v' et 'c', choisit un nombre de voyelles et consonnes correspondants"""
        lettres=""
        # il faut 2 voyelles minimum d'apres nouveaux specifications
        lettres += self.piocheLettre("v")
        lettres += self.piocheLettre("v")
        for i in range(len(typesLettres)-2):
            lettres += self.piocheLettre(typesLettres[i])
        
        self._lettres = lettres

    # MOTMAX : trouve le mot le plus long avec les lettres données
    def motMax(self) -> str:
        """Renvoi le plus long mot valid qu'on peut former avec les lettres du jeu"""
        sortie=''
        longueur=len(self._lettres)
        t=False
        while (longueur > 0 and t==False):
            for comb in permutations(self._lettres,longueur):
                comb=''.join(comb)
                if comb in Jeu.dictionnaire:
                    sortie=comb
                    t=True
                    break
            longueur -= 1
        return sortie

    # VERIFMOT : verifie que les lettres correspondent et qu'il 
    # utilise pas trop de lettre et que le mot qu'il forme
    # soit dans le dictionnaire
    def estValide(self, mot: str) -> bool:
        """Verifie si un `mot` donné est valid par rapport aux lettres du jeu en cours et le dictionnaire
        
        Pour qu'un mot soit valid, il doit:
        - Pas depaser le nombre de lettres dans `lettres`
        - Avoir MAX le meme occurence de chaque lettre dans `lettres`
        - Etre present dans notre dictionnaire de mots qui sont valide
        """

        if len(self._lettres) < len(mot): # mot plus long que nombre de lettres
            return False
        lettres = list(self._lettres) # split le string en list
        mot = mot.upper()
        for i in range(len(mot)):
            indLettre = -1
            if mot[i] in lettres:
                indLettre = lettres.index(mot[i])
            if indLettre == -1:
                return False
            lettres.pop(indLettre)
        
        return mot in Jeu.dictionnaire

class OptiMot(Jeu):

    # de la forme: {stringLettre: combien dans le deck}
    tmpfstr = "BGHJKQWXYZ" + "CDFPV"*2 + "LMNORTU"*3 +  "S"*4 + "AI"*5 + "E"*9
    # FREQUENCES_CARTES = {char:OptiMot.tmpfstr.count(char) for char in set(tmpfstr)}
    # j'avais pas la determination de tout ecrire a la main

    def __init__(self, joueursMax: int = 2):
        super().__init__("Opti'mot", joueursMax)
        self._plateau = [[]]
        self._actionsEnCours = [] # form: [(CarteAction, tourDebut),...]
        self._numTour = 0 # indice du joueur a qui c'est leur tour
        self._pioche = [] 
        # contient les cartes jetes des mains.
        # Quand _pioche vide, shuffle _deFausse et mettre dans _pioche
        self._deFausse = []
        self._scoresJoueurs = {} # forme: {socketId: points}

    #! voir a quelles momments differents on increment _numTour

    def jouer(self, cartesValeurs: dict[tuple, CarteValeur], # forme: {(row,column):CarteValeur}
              cartesAction: list[CarteAction],
              aDeplacer: list[tuple[tuple, tuple]]): # forme: [((pos2), (pos1)), ...]
        """
        Fonction qui traite l'action fait par un joueur pendant leur tour

        @param cartesValeurs: une dict de coordonees vers ou le joueur veut placer certains cartes
        @param cartesAction: une liste de cartes action que le joueur veut placer
        @param aDeplacer: list de couples de positions pour traiter le deplacement d'un carte a un autre position

        @returns (?) liste de nouvelles positoins de cartes + suppressions de cartes ? (a voir) 
        """

        # Pour chaque ligne ou un changement a ete fait dans `_plateau`
        # il faut verifier si cette ligne est un mot valide dans le dictionnaire

        # pour les cartes deplacé, il faut verifier que la source reste un mot valid apres deplacement,
        # et que la destination est aussi valide


        pass

    def piocherCarte(self) -> (CarteValeur | CarteAction):
        """Pioche un carte pour le joueur et le met dans leur main"""

        if len(self._pioche) == 0:

            # tant que la deFausse n'est pas vide
            # deplace tout les cartes de deFausse a pioche
            while self._deFausse:
                self._pioche.append(self._deFausse.pop())
            # melange les cartes vue qu'il y a l'ordre du deck de pioche precedent
            random.shuffle(self._pioche)
        
        # prend la carte du haut et met la dans la main du joueur
        carte = self._pioche.pop()
        self.getJoueurN(self._numTour).ajouteCarte(carte)
        return carte
    
    def jeterCarte(self, aJeter: list[CarteValeur]) -> list[CarteValeur]:
        """
        - Jete des cartes de la main du joueur dans deFausse.
        - Pioche le meme nombre de cartes que jeté
        - Met ces nouvelles cartes dans la main du joueur + renvoi ces cartes

        @param aJeter: liste de cartes a jeter/enlever de la main du joueur
        @returns liste des nouvelles cartes qu'a pioché le joueur
        """
        pass
    
    #? Peut on factoriser depuis PlusLongMot et OptiMot pour mettre un "estValide" dans Jeu pour 
    #? puis on specialize/redefinie la methode dans les sous classes
    #TODO a voir si on prend un paramettre une ligne ou le mot deja construit
    def estValide(self, ligne: int) -> bool:
        """Verifie que un mot est valid et present dans notre dictionnaire de mots"""
        #? peut on avoir plusieurs fois le meme mot sur le plateau?
        mot = "".join(self._plateau[ligne])
        return mot in Jeu.dictionnaire


    def prochainTour(self):
        """Passe le tour au prochain joueur"""
        self._numTour = (self._numTour+1) % self.getNumJoueurs()
    
    def getJoueurEnCours(self) -> Joueur:
        return self.getJoueurN(self.numTour)
    

    # testing
if __name__ == "__main__":
    lw=PlusLongMot()

    j1 = Joueur("fish", "randomId")
    print(j1.getNom())
    print(j1.getSocketId())

    #* attendre une optimisation a motMax() avant qu'on peut bien tester ça
    # assert len(lw.motMax("OSTFISNLNA")) == Jeu.motLenMax, "Mot max ne correspond pas"


    # testes de l'implementations d'un arbre de prefix pour
    # mieux structurer le dictionnaire a mots
    # et rechercher un motMax plus rapidement
    testArbreDePrefix = True
    if testArbreDePrefix:

        def buildTree(words: list[str]) -> dict[str, dict]:
            # use a recursive function to then search this and find the longest word with our given letteres
            root = {}
            for word in words:
                currNode = root
                for char in word:
                    currNode.setdefault(char, {})
                    currNode = currNode[char]
                currNode[""] = ""
                currNode = root
            return root
        
        def wordInTree(tree: dict[str, dict], word: str) -> bool:
            currNode = tree
            i = 0
            while i < len(word) and word[i] in currNode:
                currNode = currNode.get(word[i])
                i += 1
            
            return i == len(word)

        
        # Doesn't work
        def longestWordWithLetters(tree: dict[str, dict], letters: (str|list[str])) -> str:
            results = [""]
            print("START")
            print(tree.keys())
            for i in range(len(letters)):
                if letters[i] in tree:
                    word = letters[i] + longestWordWithLetters(tree[letters[i]],
                                                               letters[:i] + letters[i+1:]
                                                               )
                    results.append(word)
                print(letters[i])
            
            print(results)
            maxWord = max(results, key = lambda x: len(x))
            print(maxWord)
            return maxWord
            

        def countChars(tree):

            if not tree:
                return 0
            else:
                s = 0
                for letter in tree:
                    s += 1 + countChars(tree[letter])
                return s
        
        
        testWords = ("hi", "there", "my", "theater", "the", "man")
        tree = buildTree(testWords)
        # import json
        # print(json.dumps(tree, indent=4))
        print(longestWordWithLetters(tree, "teaht"))
        # WORD = "AA"
        # print(longestWordWithLetters(tree, "D"))
