import flask as fl
import os, sys
import argparse as argp
from bs4 import BeautifulSoup
import requests
import flask_socketio as flio
from Classes import *
from Classes import Banana

#from lasses import *

app = fl.Flask(__name__)
socketio = flio.SocketIO(app)

global gDict
gDict = {
    "objJeu": None, 
    "posJoueur":0, "timerPartie": 40,
    "joueursMax": 2, "tailleTirage":10,
    "modeScrabble": False,
    "indices": {}, 
    "leaderJeu": "" # SocketID d'un joueur
}

app.config["HOME_DIR"] = os.path.dirname(__file__)

@app.route("/")
def acceuil():
    return fl.send_file(os.path.join(app.config["HOME_DIR"], "hub/templates/index.html"))

@app.route("/hub/script/<path:filepath>")
def serveScriptsHub(filepath: str):
    return fl.send_from_directory(os.path.join(app.config["HOME_DIR"], "hub/script/"), filepath)

@app.route("/MotPlusLong/")
def longestWordPage():
    return fl.send_file(os.path.join(app.config["HOME_DIR"], "mpl/templates/index.html"))

@app.route("/MotPlusLong/script/<path:filepath>")
def serveScriptsMPL(filepath: str):
    return fl.send_from_directory(os.path.join(app.config["HOME_DIR"], "mpl/script/"), filepath)

@app.route("/OptiMot/")
def OptiMotPage():
    return fl.send_file(os.path.join(app.config["HOME_DIR"], "opm/templates/index.html"))

@app.route("/OptiMot/script/<path:filepath>")
def serveScriptOptiMot(filepath: str):
    return fl.send_from_directory(os.path.join(app.config["HOME_DIR"], "opm/script/"), filepath)

@app.route("/existeJoueur/<string:pseudo>")
def existeJoueur(pseudo: str):
    if gDict["objJeu"] is None:
        return "false"
    
    cond = pseudo.lower() in [joueur.getNom().lower() for joueur in gDict["objJeu"].getJoueurs()] # si ce pseudo est deja en jeu
    # si le pseudo du joueur existe parmis les joueurs connecté
    return "true" if cond else "false"

def commenceJeu(liste):
    global gDict
    gDict["objJeu"].genererLettres()
    gDict["objJeu"].motMax()
    socketio.emit("lettresTirage", { "lettres" : gDict["objJeu"].getLettres(), "timer": gDict["timerPartie"] })
    gDict["indices"]=genereIndice()

@socketio.on("connect")
def onConnect():
    global gDict
    # une fois une connection, si il n'y a pas un jeu initie deja, on en cree un
    print("* CONNECTION D'UN CLIENT *")
    # on dit au client qu'il a reussi a se connecter
    typeJeu = gDict["objJeu"].getNomDuJeu() if gDict["objJeu"] is not None else ""
    flio.emit("connected", {"typeJeu":typeJeu, # typeJeu = "MPL" | "OptiMot" | ""
                            "modeScrabble": gDict["modeScrabble"], # boolean si on veut etre en mode scrabble (que pour MPL)
                            "scrabbleValeurs": PlusLongMot.POINTS_LETTRES})  # les valeurs pour chaque lettre du mode scrabble

@socketio.on("inscriptionClient")
def onInscriptionClient(data: dict):
    global gDict

    pseudo = data["pseudo"]
    typeJeu = data["typeJeu"]
    OJ = gDict["objJeu"]

    if OJ is None:
        print("* INITIATION DU OBJET DE JEU *")
        if typeJeu == "MPL":
            OJ = PlusLongMot(gDict["joueursMax"], gDict["tailleTirage"], gDict["modeScrabble"]) 
            gDict["objJeu"] = OJ
        elif type == "OptiMot" :
            OJ = OptiMot(gDict["joueursMax"])
            gDict["objJeu"] = OJ
        else:
            OJ = Banana(gDict["joueursMax"])
            gDict["objJeu"] = OJ


    #* traitement des echeques d'inscription
    responseEchec = {"raison": "Impossible de joindre le jeu, "}
    finDuRaisonEchec = ""
    #TODO change this to be a flask route request
    pseudoDejaPresent = existeJoueur(pseudo) == "true"

    if OJ.getJeuEnCours():
        finDuRaisonEchec = "une partie est deja en cours"
    elif OJ.getNomDuJeu() != typeJeu:
        finDuRaisonEchec = "un jeu different est en cours"
        responseEchec["autreJeu"] = True
    elif pseudoDejaPresent:
        finDuRaisonEchec = f"le pseudo {pseudo} existe deja"
        responseEchec["pseudoPresent"] = True
    elif OJ.estPlein() and OJ.getNomDuJeu() != "MPL":
        finDuRaisonEchec = "le salon est plein"
    
    if finDuRaisonEchec:
        responseEchec["raison"] += finDuRaisonEchec + "!"
        flio.emit("echecInscription", responseEchec)
        return None


    socketId = fl.request.sid
    # cree un object Joueur pour ce client et l'ajout au liste des joueurs du jeu
    if OJ.getNomDuJeu() == "OptiMot":
        nouvJoueur = JoueurOptiMot(pseudo, socketId)
    else:
        nouvJoueur = Joueur(pseudo, socketId)
    OJ.ajouteJoueur(nouvJoueur)
    print(f"* UTILISATEUR \033[36m{pseudo}\033[0m INSCRIT *")

    if OJ.getNomDuJeu() == "MPL":
        # recuper le socketID du joueur qui demarera la partie
        leaderJeu = OJ.getJoueurN(0).getSocketId()

        #* on utilise just le mot "room" dans ces titres d'evenements, mais on n'utilise pas vraiement les rooms de socket
        if fl.request.sid == leaderJeu:
            gDict["leaderJeu"] = leaderJeu # on a just besoin de le set dans le dico une fois
            print("* UN JOUEUR EST L'HÔTE! *")
            flio.emit("waitingRoomMain")
        else:
            print("* UN JOUEUR À REJOINT LA WAITING ROOM! *")
            flio.emit("waitingRoomAnnexe")
            socketio.emit("updateNumJoueurs", OJ.getNumJoueurs(), to=gDict["leaderJeu"])
    
    elif OJ.estPlein() and OJ.getNomDuJeu() == "Banana":
        OJ.distribuerLettres()
        for j in OJ.getJoueurs:
            flio.emit("envoieCartes",{"cartes" : list(map(str,j.getMain()))}, to = j.getSocketId())


    
    elif OJ.estPlein() and OJ.getNomDuJeu() == "OptiMot": # cas de OptiMot
        OJ.distribuerCartes()
        plateau = OJ.getPlateau()
        socketio.emit("nouvPlateau", plateau)
        flio.emit("aToi", to=OJ.getJoueurN(0).getSocketId())
        for j in OJ.getJoueurs():
            flio.emit("modifCartes", {"cartes":list(map(str,j.getMain())), "remplace": True}, to=j.getSocketId())

#*############################
#*###### PARTIE MPL ##########
#*############################

@socketio.on("demarrerPartie")
def onDemarrerPartie():
    print("* PARTIE DÉMARRÉE À LA DEMANDE D'UN CLIENT *")
    if gDict["objJeu"] is not None and gDict["objJeu"].getNomDuJeu() == "MPL":
        print("* DEMARRAGE DE LA PARTIE, DEBUT DU CHOIX DES LETTRES *")
        gDict["objJeu"].setJeuEnCours(True)
        jCourant = gDict["posJoueur"]
        flio.emit("choisirTypeLettre", {"voyelles": 0, "consonnes": 0}, to=gDict["objJeu"].getJoueurN(jCourant).getSocketId())
        gDict["posJoueur"] = (jCourant+1) % gDict["objJeu"].getNumJoueurs()

@socketio.on("receptionTypeLettre")
def onReceptionTypeLettre(lettreType: str):
    """Choix du joueur de soit un voyelle soit un consonne"""
    global gDict
    if lettreType != "":
        gDict["objJeu"].ajoutTypeLettre(lettreType) # on log leur choix
    lets = gDict["objJeu"].getTypesLettres()
    nbVoys = lets.count("v") # nombre de voyelles 
    nbCons = lets.count("c") # nombre de consonnes 
    # si il y a toujours pas eu tout les choix
    if len(lets) < gDict["objJeu"].getLettresMax()-2:
        jCourant = gDict["posJoueur"]
        flio.emit("choisirTypeLettre",{"voyelles": nbVoys, "consonnes": nbCons}, to=gDict["objJeu"].getJoueurN(gDict["posJoueur"]).getSocketId())
        # update l'indice de quel joueur doit choisire ensuit
        gDict["posJoueur"] = (jCourant+1) % gDict["objJeu"].getNumJoueurs()
    else:
        print("* LES JOUEURS ONT CHOISIT LES TYPES DE LETTRES *")
        print("* VOYELLES:", nbVoys,"*")
        print("* CONSONNES:", nbCons,"*")
        commenceJeu(lets)

def genereIndice():
    motIndice, ptsMotIndice = gDict["objJeu"].motMax()
    vraiMot=motIndice.lower()
    url = "https://fr.wikwik.org/"
    url_complet = f"{url}{vraiMot}"
    page = requests.get(url_complet)
    soup = BeautifulSoup(page.content, "html.parser")
    longueur=len(vraiMot)
    premlettre=vraiMot[0]
    nat=soup.find("a", class_="ex")
    nature = nat.get_text(strip=True)
    cara=nat.find_parent("li").get_text(strip=True)
    caracteristique=cara.replace(nature, "").strip()
    indices={"1" : longueur, "2" : caracteristique, "3" : premlettre}
    print(indices)
    return indices
    
@socketio.on("getIndice")
def getIndice(data):
    chiffre=data["chiffre"]
    flio.emit("affichageIndices", gDict["indices"])

def trouverGagnant():
    global gDict

    # on recuper la dictionnaire de points de tout les joueurs
    tentativesJoueurs = gDict["objJeu"].getTentativesJoueurs()
    ptsMax = 0
    gagnants = []
    # calcule des joueurs gagnants + les points maximum
    for user, tent in tentativesJoueurs.items():
        pts = tent["pts"]
        if pts > ptsMax:
            gagnants = [user]
            ptsMax = pts
        elif ptsMax != 0 and pts == ptsMax:
            gagnants.append(user)
    motOpt, ptsMotOpt = gDict["objJeu"].motMax()
    #defMotOpt=larousse.get_definitions(motOpt)
    defMotOpt="n'est plus disponible à cause du temps de recherche parfois un peu trop long"
    print(f"* MOT OPTIMAL: \033[38;5;220m\"{motOpt}\" ({ptsMotOpt}pts)\033[0m *")
    gDict["objJeu"].resetJeu() # reinisialize le jeu. Si un joueur rejou, on les reajoutera au jeu
    gDict["posJoueur"] = 0

    socketio.emit("gagnantsFinJeu", {"gagnants" : gagnants,
                                "motOpt" : motOpt, "ptsMotOpt": ptsMotOpt,
                                "toutesTentatives": tentativesJoueurs, "definition": defMotOpt})

@socketio.on("motTentativeMPL")
def onMotTentativeMPL(data): #* data est un dico de forme {user: str, tentative: str}
    jeu = gDict["objJeu"]
    pseudo = data["user"]
    tentative = data["tentative"].upper()
    motEstValide = len(tentative) > 0 and jeu.estValide(tentative)
    if motEstValide:
        pts = jeu.calcValeurMot(tentative) if jeu.modeScrabble else len(tentative)
        jeu.ajouteTentativeJoueur(pseudo, tentative)
        # print(jeu.getPtsJoueurs())
        formatStr = "MOT VALIDE: {} Points!!"
        flio.emit("resultatTentativeMPL", {"message": formatStr.format(pts)})
    else:
        jeu.ajouteTentativeJoueur(pseudo, "")
        flio.emit("resultatTentativeMPL", {"message": "MOT INVALIDE: 0 Points!!"})
    
    print(f"* {pseudo} A TENTE \"{tentative}\": {'VALIDE' if motEstValide else 'INVALIDE'} *")
    # si tout le monde a envoye un mot, on peut determiner le(s) gagnant(s)
    # print(jeu.numTentatives())
    # print(jeu.getJoueursMax())
    if jeu.numTentatives() == jeu.getNumJoueurs():
        print("* TOUT LE MONDE A JOUE, RECHERCHE DE GAGNANT *")
        trouverGagnant()

@socketio.on("rejouerMPL")
def onRejouerMPL(pseudo: str):
    global gDict
    jeu = gDict["objJeu"]

    jeu.ajouteJoueur(Joueur(pseudo, fl.request.sid))
    flio.emit("resultatTentativeMPL", {"message": "En attente des autres joueurs!"})

    # recommence le system pour qu'un joueur commence le jeu
    idMain = gDict["objJeu"].getJoueurN(0).getSocketId()
    if fl.request.sid==idMain:
        gDict["leaderJeu"] = idMain
        print("* UN JOUEUR EST L'HÔTE! *")
        flio.emit("waitingRoomMain")
    else :
        print("* UN JOUEUR À REJOINT LA WAITING ROOM! *")
        flio.emit("waitingRoomAnnexe")

#*##################################
#*######## FIN PARTIE MLP ##########
#*##################################

#?##################################
#?####### PARTIE OPTIMOT ###########
#?##################################

def envoieTourProchain():
    global gDict
    nbTour = gDict["objJeu"].prochainTour()
    socketio.emit("nouvPlateau", gDict["objJeu"].getPlateau()) # envoie le nouveau etat du plateau a tout les joueurs
    flio.emit("aToi", to=gDict["objJeu"].getJoueurN(nbTour).getSocketId()) # dit au joueur que c'est a lui de jouer

def partieFini(nbCartesAction: int = 0) -> dict:
    objJeu = gDict["objJeu"]
    scores = objJeu.getScoresJoueurs() # recuper etat des scores courant
    premierFini = objJeu.getJoueurEnCours() # le premier joueur a ne plus avoir de cartes
    premierFiniId = premierFini.getSocketId()
    objJeu.setScoreJoueur(premierFiniId, 10*nbCartesAction + scores[premierFiniId])
    finPartie = False

    # on initialize les resultats avec le score du premier a avoir fini
    scoresJoueurs = {premierFini.getNom(): objJeu.getScoreJoueur(premierFiniID)}
    for sockJoueur, score in scores.items():
        if sockJoueur != premierFiniId: # score deja enregistre
            continue
        joueur = objJeu.getJoueurFromSockID()

        # on compte le spoints du joueur dependant des cartes restant dans sa main
        points = 0
        cartesJoueur = joueur.getMain()
        for carte in cartesJoueur:
            if carte.estCarteAction():
                points += 10
            else:
                points += 1

        # on donne au joueur son score precedent + son score avec ce qui lui rest en main
        nouveauScore = points + score
        objJeu.setScoreJoueur(sockJoueur, nouveauScore)
        scoresJoueurs[joueur.getNom()] = nouveauScore
        # Traitement du cas de fin de partie
        if nouveauScore >= 50:
            finPartie = True
        objJeu.distribuerCartes(False)
        envoieTourProchain()
    return {'partieFini' : finPartie, 'scores' : scoresJoueurs}

@socketio.on("cartesAction")
def onCartesActions(data):
    global gDict

    OJ = gDict["objJeu"]
    joueur = OJ.getJoueurEnCours()


    cartesPosees = data["cartes"]
    nbCartes = len(cartesPosees)
    if len(cartesPosees) == 0: # si le joueur n'a pas pose de carte action
        print(f"* JOUEUR {joueur} N'A PAS POSE DES CARTES ACTIONS*")
        return None

    dicoActions = { #todo see if way to transform sting straight into the enum type by adding method in enum
        "MOINS4" : TypeAction.MOINS4,
        "MOINS5": TypeAction.MOINS5,
        "ECHANGER": TypeAction.ECHANGER,
        "ECHANGER_T": TypeAction.ECHANGER_T,
        "INTERDIT": TypeAction.INTERDIT
        }

    cartesDonnees = []
    for c in cartesPosees:
        if isinstance(c, list): # ça veut dire que c'est une carte interdits
            _, lettres = c
            carte: Carte = CarteAction(dicoActions["INTERDIT"], lettres)
        else:
            carte: Carte = CarteAction(dicoActions[c])
        cartesDonnees.append(carte)

    if "cible" not in data.keys():
        cible = None
    else:
        cible = data["cible"]

    reussit = OJ.jouerActions(cartesDonnees, cible)
    if reussit:
        print(f"* JOUEUR {joueur} A POSE UNE / DES CARTE(S) ACTION*")
        #? possible de poser des cartes action comme ses dernieres cartes??
        #! non, jeu se fini quand un joueur pose tout ses lettres
        if len(OJ.getJoueurEnCours().getMain()) == 0: ## condition de fin de la manche
            infoFin = partieFini(nbCartes)
            socketio.emit("finManche",(infoFin))
    else:
        print("* IMPOSSIBLE DE POSER DES CARTES ACTION *")
        flio.emit("coupImpossible")


@socketio.on("jouerLettres")
def onJouerLettres(data):
    global gDict
    OJ = gDict["objJeu"]
    print("cartes placees par joeur:", data["cartes"])
    cartes = [CarteLettre(c) for c in data["cartes"]]
    lignesIncorrectes = OJ.jouerLettres(cartes, data["plateauModifie"], data["lignesASupprimer"])
    print("lignes incorrectes: ", lignesIncorrectes)
    if lignesIncorrectes == None:
        flio.emit("coupImpossible")
    else:
        flio.emit("lignesIncorrectes", lignesIncorrectes)
    
    if lignesIncorrectes is not None and len(lignesIncorrectes) == 0:
        if len(OJ.getJoueurEnCours().getMain()) == 0: ## condition de fin de la manche
            infoFin = partieFini()
            print(infoFin)
            socketio.emit("finManche",(infoFin))
        else:
            envoieTourProchain()

@socketio.on("jeter")
def onJeter(data): # data: (liste des strings) cartes jetees
    global gDict
    cartes = [CarteLettre(c) for c in data]
    listNouvCartes, reussit = gDict["objJeu"].jeterCartes(cartes)
    if not reussit:
        flio.emit("echecJette")
    else:
        cartesStr = list(map(str, listNouvCartes))
        flio.emit("modifCartes", {"cartes": cartesStr, "remplace": False})
        envoieTourProchain()


@socketio.on("piocher")
def onPiocher():
    global gDict
    nouvCarte = str(gDict["objJeu"].piocherCarte())
    flio.emit("modifCartes", {"cartes" : [nouvCarte], "remplace": False})
    envoieTourProchain()

@socketio.on("finPartie")
def onFinPartie(rejouer):
    joueurId = fl.request.sid
    joueur = gDict["objJeu"].getJoueurFromSockID(joueurId)
    onSortie(joueurId)
    if (rejouer):
        gDict["objJeu"].ajouteJoueur(joueur)

#?#################################
#?#################################
#?#################################

def onSortie(sid):
    global gDict
    OJ = gDict["objJeu"]
    if OJ is None: # pas d'objet jeu => pas de joueurs inscrits
        return None
    
    posJoueurSortant = 0
    for i, j in enumerate(OJ.getJoueurs()):
        if j.getSocketId() == sid:
            posJoueurSortant = i
            break

    OJ.enleveJoueur(sid)

    print(posJoueurSortant, gDict["posJoueur"])
    if OJ.getNomDuJeu() == "MPL":

        # si la partie n'a pas encore commencé
        if OJ.getNumJoueurs() == 0:
            OJ.resetJeu()
        elif OJ.getJeuEnCours():
            # tout les choix lettres fait => le compteur a commencé pour les clients
            if OJ.numTentatives() == OJ.getNumJoueurs() and len(OJ.getTypesLettres()) == OJ.getLettresMax()-2:
                print("* TOUT LE MONDE A JOUE, RECHERCHE DE GAGNANT *")
                trouverGagnant()

            # si c'etait a ce joueur de choisir un type de lettre
            if posJoueurSortant == ((gDict["posJoueur"]-1) % (OJ.getNumJoueurs()+1)) and len(OJ.getTypesLettres()) < OJ.getLettresMax()-2: 
                # update la position du joueur a choisir un lettre
                print(posJoueurSortant)
                print(gDict["posJoueur"])
                gDict["posJoueur"] = (gDict["posJoueur"]-1) % OJ.getNumJoueurs()
                onReceptionTypeLettre("") # relance la choix d'un lettre pour le prohcain joueur
        
        else:
            # si le leader viens de quitter et y'a plus de gens
            if gDict["leaderJeu"] == sid and OJ.getNumJoueurs() > 0:
                gDict["leaderJeu"] = OJ.getJoueurN(0).getSocketId()
                socketio.emit("waitingRoomMain", to=gDict["leaderJeu"])
            else:
                socketio.emit("updateNumJoueurs", OJ.getNumJoueurs(), to=gDict["leaderJeu"])




    else: #* si le jeu est OptiMot
        if OJ.getNumJoueurs() == OJ.getJoueursMax()-1:
            socketio.emit("nouvPlateau", OJ.getPlateau()) # pour bloquer les autres joueurs
            print("* UN JOUEUR A QUITTE OPM, LES CARTES VONT ETRE REDISTRIBUEES *")
            OJ.resetJeu()

@socketio.on("sortieJoueur")
def onSortieJoueur():
    onSortie(fl.request.sid)

@socketio.on("disconnect")
def onDisconnect():
    onSortie(fl.request.sid)



if __name__ == "__main__":

    # Definition des arguments passable au lancement du serveur
    parser = argp.ArgumentParser(
                    prog="Serveur Project Programmation",
                    description="Permet de commencer le serveur flask et servir des donnes aux clients web et textuel")

    parser.add_argument("-nt", "--taille_tirage", type=int, 
                        metavar="NUM",
                        help="Definie combien de lettres vont etre disponibles aux joueurs",
                        default=10)
    parser.add_argument("-nj", "--n_joueurs", type=int,
                        metavar="NUM",
                        help="Nombre maximum de joueurs qui peuvent joindre le jeu",
                        default=2)
    parser.add_argument("-scrb", "--mode_scrabble", type=bool,
                        help="Definit si on compte les points par rapport a la longeur d'un mot ou par rapport a des points definie.",
                        action=argp.BooleanOptionalAction)
    parser.add_argument("-cdict", "--custom_dictionary", type=str,
                        metavar = "PATH",
                        help="Change le dictionnaire pour MotPlusLong au fichier donnée",
                        default="")
    args = parser.parse_args()
    gDict["joueursMax"] = args.n_joueurs
    gDict["tailleTirage"] = args.taille_tirage
    gDict["modeScrabble"] = args.mode_scrabble

    if args.custom_dictionary != "":
        # list le fichier entier, met tout en upper, enleve les lignes vides (nouvelles lignes a la fin), separe par mot et met dans un ensemble
        # apres cela, remplace notre dictionnaire dans la classe PlusLongMot
        Jeu.dictionnaire = set(open(args.custom_dictionary, "r").read().strip("\n").upper().split("\n"))

# pour un reload automatique de serveur lors d'un changement d'un fichier html / js / classe
    # https://www.pythonfixing.com/2023/11/fixed-reload-flask-app-when-template.html
    extra_dirs = ["Classes", "hub", "opm", "mpl"]
    extra_files = extra_dirs[:]
    for extra_dir in extra_dirs:
        for dirname, dirs, files in os.walk(extra_dir):
            for filename in files:
                filename = os.path.join(dirname, filename)
                if os.path.isfile(filename):
                    extra_files.append(filename)

    socketio.run(app, port=5000, debug=True, use_reloader=True, reloader_options={"extra_files":extra_files})