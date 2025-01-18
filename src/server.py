import flask as fl
import os, sys
import argparse as argp
from bs4 import BeautifulSoup
import requests
import flask_socketio as flio
from Classes import *
# from Classes import Banana

#from lasses import *

app = fl.Flask(__name__)
socketio = flio.SocketIO(app, always_connect=True)

# global gDict
# gDict = {
#     "objJeu": None, "typesLettres":[],
#     "posJoueur":0, "timerPartie": 40,
#     "joueursMax": 2, "tailleTirage":10,
#     "modeScrabble": False, 
#     "leaderJeu": "" # SocketID d'un joueur
# }
global rooms, timerMPL, roomCmpt
rooms = {} ## forme: roomId (room\d) : dict
timerMPL = 40
roomCmpt = 0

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

@app.route("/Banana/")
def BananaBasePage():
    return fl.send_file(os.path.join(app.config["HOME_DIR"], "banana/templates/index.html"))

@app.route("/Banana/script/<path:filepath>")
def serveScriptsBanana(filepath: str):
    return fl.send_from_directory(os.path.join(app.config["HOME_DIR"], "banana/script/"), filepath)

@app.route("/CompteEstBon/")
def CompteEstBonPage():
    return fl.send_file(os.path.join(app.config["HOME_DIR"], "ceb/templates/index.html"))

@app.route("/CompteEstBon/script/<path:filepath>")
def serveScriptCompteEstBon(filepath: str):
    return fl.send_from_directory(os.path.join(app.config["HOME_DIR"], "ceb/script/"), filepath)


##! peut etre inutile?
@app.route("/existeJoueurDansRoom/<string:pseudo>/<string:room>")
def existeJoueur(pseudo: str, room: str):
    global rooms
    if rooms == {}:
        return "false"
    
    cond = pseudo.lower() in [joueur.getNom().lower() for joueur in rooms[room]["objJeu"].getJoueurs()] # si ce pseudo est deja un jeu
    # si le pseudo du joueur existe parmis les joueurs connecté
    return "true" if cond else "false"

def getRoom(socketId: str):
    rooms = flio.rooms(sid=socketId)
    for r in rooms:
        # les rooms qu'un client est cense etre dedans: son propre + une autre de jeu
        if r != socketId:
            return r
    return None # si le joueur n'est pas encore dans une room

def commenceJeu(room):
    global rooms
    OJ = rooms[room]["objJeu"]
    OJ.genererLettres()
    socketio.emit("lettresTirage", { "lettres" : rooms[room]["objJeu"].getLettres(), "timer": timerMPL }, to=room)
    rooms[room]["indices"] = genereIndice(room)

def getRoomsDispo() -> dict[str, dict]:
    global rooms
    # dico de la forme: {idRoom: dico donnees room}
    roomsDisponibles = {}
    for roomId, roomInfo in rooms.items():
        if roomInfo["objJeu"] == None:
            continue
        if "objJeuPrincipale" in roomInfo:
            nomDuJeu = "Chiffres Et Lettres"
        else:
            nomDuJeu = roomInfo["objJeu"].getNomDuJeu()
        # si ce jeu n'a pas encore commence 
        if nomDuJeu == "MPL" and not roomInfo["objJeu"].getJeuEnCours() or not roomInfo["objJeu"].estPlein():
            roomsDisponibles[roomId] = {
                "nomDuJeu": nomDuJeu, 
                "numJoueurs": roomInfo["objJeu"].getNumJoueurs()
            }
            # seulement Mot Plus Long n'a pas de limite de joueurs
            if nomDuJeu != "MPL":
                roomsDisponibles[roomId]["numJoueursMax"] = roomInfo["objJeu"].getJoueursMax()
    return roomsDisponibles

@socketio.on("connect")
def onConnect():
    print("* CONNECTION D'UN CLIENT *")
    # on dit au client qu'il a reussi a se connecter
    # flio.emit("connected", {"typeJeu":typeJeu, # typeJeu = "MPL" | "OptiMot" | ""
    #                         "modeScrabble": gDict["modeScrabble"], # boolean si on veut etre en mode scrabble (que pour MPL)
    #                         "scrabbleValeurs": PlusLongMot.POINTS_LETTRES})  # les valeurs pour chaque lettre du mode scrabble
    flio.emit("connected")
    flio.emit("roomsDispo", getRoomsDispo())


def nouveauJeu(typeJeu: str, joueur: Joueur, tailleTirage: int = 10, modeScrabble: int  = False, 
                joueursMax: int = 2, tempsLimite: int = 60, rounds: int = 2, roomAJoindre: str = "") -> str:
    """Creer une nouvelle room avec l'instance du jeu specifie
    et y ajout le joueur passe en param. 
    Renvoie l'id de la room creee."""
    global rooms, roomCmpt
    
    OJ = None
    tt = (tailleTirage if tailleTirage >= 5 else 10)
    JM = (joueursMax if joueursMax > 0 else 2)
    dico = {}

    if typeJeu == "MPL":
        OJ = PlusLongMot(lettresMax=tt , scrabble=modeScrabble) 
        if roomAJoindre == "":
            dico = {
                "posJoueur": 0, "tailleTirage": tailleTirage,
                "modeScrabble": modeScrabble, "leaderJeu": "",
                "objJeu": OJ, "indices": {} 
            }
        else: # cas ChiffresEtLettres
            rooms[roomAJoindre]["objJeu"] = OJ
    elif typeJeu == "OptiMot":
        OJ = OptiMot(joueursMax=JM)
        dico =  {"objJeu": OJ}
    elif typeJeu == "BananaCafe":
        OJ = BananaCafe(JM)
        dico = {"objJeu": OJ}
    elif typeJeu == "BananaSolitaire":
        OJ = BananaSolitaire(tt)
        dico = {"objJeu": OJ}
    elif typeJeu == "BananaChrono":
        OJ = BananaChrono(tt, JM, test = True)
        dico = {"objJeu": OJ}
    elif typeJeu == "CompteEstBon":
        OJ = CompteEstBon(JM, tempsLimite)
        if roomAJoindre == "":
            dico = {"objJeu": OJ, "tempsLimite": tempsLimite}
        else: # cas ChiffresEtLettres
            rooms[roomAJoindre]["objJeu"] = OJ
    elif typeJeu == "ChiffresEtLettres":
        OJPrincipale = ChiffresEtLettres(JM, rounds)
        OJPrincipale.initialiseScoreJoueur(joueur.getNom()) # obligatoire a faire pour chaque joueur
        OJ = PlusLongMot(JM, tt, modeScrabble)
        dico = {"objJeu": OJ, "objJeuPrincipale": OJPrincipale,
                "posJoueur": 0, "tailleTirage": tailleTirage,
                "modeScrabble": modeScrabble, "leaderJeu": "",
                "indices": {}, "tempsLimite": tempsLimite,
                "joueursMax": JM}
    
    if roomAJoindre == "":
        roomAct = "room" + str(roomCmpt)
        roomCmpt += 1
        rooms[roomAct] = dico
    else:
        roomAct = roomAJoindre
    OJ.ajouteJoueur(joueur)
    flio.join_room(roomAct, joueur.getSocketId())
    return roomAct

def nouveauJeu2(typeJeu: str, joueur: Joueur, params: dict[str, any]):
    """
    Cree un nouveau instance de jeu et room a partir des parametres de jeu donnee.
    
    @param (str) typeJeu: le jeu que nous voulons cree (ex: MPL, BananaChrono, OptiMot, ...)
    @param (Joueur) joueur: le joueur qui cree le jeu depuis le hub
    @param (dict[str, any]) params: les parametres de cette jeu (joueurs max, mode scrabble, ...)
    
    @returns (str) l'id du room qui a ete cree. De la forme /room\d+/ (regex)
    """
    global rooms, roomCmpt

    OJ = None # objet jeu
    TT = 10 # taille tirage
    JMAX = 2 # joueurs max
    TLIMITE = 60 # temps limite
    ROUNDS = 2 # pour chiffres et lettres
    modeScrabble = params.get("modeScrabble") == True
    print("mode scrabbel:", modeScrabble, params.get("modeScrabble"))

    # traitement des valeurs integer et defaults
    if "tailleTirage" in params:
        TT = int(params["tailleTirage"])
        TT = TT if TT >= 5 else 10
    if "joueursMax" in params:
        JMAX = int(params["joueursMax"])
        JMAX = JMAX if JMAX > 0 else 2
    if "tempsLimite" in params:
        TLIMITE = int(params["tempsLimite"])
    if "rounds" in params: # pour chiffres et lettres
        ROUNDS = int(params["rounds"])
    
    
    #! present while implementation is under way
    params["jeuLang"] = "EN"
    
    # traitement de la creation de chaque type de jeu
    roomInfo = {}
    if typeJeu in ("MPL", "ChiffresEtLettres"):
        roomInfo = {
            "posJoueur": 0, "tailleTirage": TT,
            "modeScrabble": modeScrabble, "leaderJeu": "",
            "indices": {}
        }

    if typeJeu == "MPL":
        OJ = PlusLongMot(JMAX, TT, modeScrabble, params["jeuLang"])

    elif typeJeu == "OptiMot":
        OJ = OptiMot(JMAX, langue = params["jeuLang"])

    elif typeJeu == "BananaCafe":
        OJ = BananaCafe(JMAX, params["jeuLang"])

    elif typeJeu == "BananaSolitaire":
        OJ = BananaSolitaire(TT, params["jeuLang"])

    elif typeJeu == "BananaChrono":
        OJ = BananaChrono(TT, JMAX, langue = params["jeuLang"])

    elif typeJeu == "CompteEstBon":
        OJ = CompteEstBon(JMAX, TLIMITE)
        roomInfo["tempsLimite"] = TLIMITE

    elif typeJeu == "ChiffresEtLettres":
        OJPrincipale = ChiffresEtLettres(JMAX, ROUNDS)
        OJPrincipale.initialiseScoreJoueur(joueur.getNom())
        roomInfo["objJeuPrincipale"] = OJPrincipale
        roomInfo["joueursMax"] = JMAX
        roomInfo["tempsLimite"] = TLIMITE
        roomInfo["langue"] = params["jeuLang"]

    
    roomInfo["objJeu"] = OJ
    roomAct = f"room{roomCmpt}" # l'id du jeu
    roomCmpt += 1

    rooms[roomAct] = roomInfo
    # on ajoute le joueur au jeu et on le fait join le room aussi
    OJ.ajouteJoueur(joueur)
    flio.join_room(roomAct)
    return roomAct

@socketio.on("inscriptionClient")
def onInscriptionClient(data: dict):
    global rooms

    pseudo = data["pseudo"]
    roomAct = ""
    socketId = fl.request.sid
    # cree un object Joueur pour ce client
    nouvJoueur = Joueur(pseudo, socketId)
    typeJeu = data["typeJeu"]

    if data["newGame"]:
        print(f"* INITIATION D'UN NOUVEAU OBJET DE JEU {typeJeu} *")
        # if typeJeu == "MPL":
        #     ms = (True if (data["modeScrabble"] == True or data["modeScrabble"] == "true") else False)
        #     roomAct = nouveauJeu(typeJeu, nouvJoueur, tailleTirage=int(data["tailleTirage"]), modeScrabble=ms)
        # elif typeJeu == "OptiMot" or typeJeu == "BananaCafe":
        #     roomAct = nouveauJeu(typeJeu, nouvJoueur, joueursMax=int(data["joueursMax"]))
        # elif typeJeu == "BananaSolitaire":
        #     roomAct = nouveauJeu(typeJeu, nouvJoueur, tailleTirage = int(data["tailleTirage"]))
        # elif typeJeu == "BananaChrono":
        #     roomAct = nouveauJeu(typeJeu, nouvJoueur, joueursMax = int(data["joueursMax"]),
        #                         tailleTirage = int(data["tailleTirage"]))
        # elif typeJeu == "CompteEstBon":
        #     roomAct = nouveauJeu(typeJeu, nouvJoueur, joueursMax=int(data["joueursMax"]),
        #                         tempsLimite=int(data["tempsLimite"]))
        # elif typeJeu == "ChiffresEtLettres":
        #     ms = (True if (data["modeScrabble"] == True or data["modeScrabble"] == "true") else False)
        #     roomAct = nouveauJeu(typeJeu, nouvJoueur, tailleTirage=int(data["tailleTirage"]), 
        #                         joueursMax = int(data["joueursMax"]), rounds = int(data["rounds"]),
        #                         tempsLimite = int(data["tempsLimite"]), modeScrabble = ms)
        roomAct = nouveauJeu2(typeJeu, nouvJoueur, data)

        jeuCree = rooms[roomAct]["objJeu"]

        roomDetails = {
            "nomDuJeu": jeuCree.getNomDuJeu(),
            "numJoueurs": 1, #jeuCree.getNumJoueurs(),
        }
        if "objJeuPrincipale" in rooms[roomAct]:
            roomDetails["nomDuJeu"] = "ChiffresEtLettres"


        if not roomDetails["nomDuJeu"] == "MPL":
            roomDetails["numJoueursMax"] = jeuCree.getJoueursMax()

        # pour ajouter un nouveau jeu au liste des jeux disponibles a ceux dans le hub
        if not ("objJeuPrincipale" in rooms[roomAct]
            and rooms[roomAct]["objJeuPrincipale"].getNbJeuEnCours() != 0):
            flio.emit("updateRoomDispo", {"roomId": roomAct, "type": "nouveauJeu", "jeu": roomDetails}, broadcast = True)
    else:
        roomTrouvee = False
        if data["room"] in rooms:
            dicoRoom = rooms[data["room"]]
            if "objJeuPrincipale" in dicoRoom: # C&L
                if nouvJoueur.getNom() not in dicoRoom["objJeuPrincipale"].getScores():
                    dicoRoom["objJeuPrincipale"].initialiseScoreJoueur(nouvJoueur.getNom())
                if dicoRoom["objJeu"] is None: # premier joueur a joindre
                    # on cree le nouvel jeu
                    roomAct = nouveauJeu(typeJeu, nouvJoueur, modeScrabble=dicoRoom["modeScrabble"],
                                        tailleTirage=dicoRoom["tailleTirage"], tempsLimite=dicoRoom["tempsLimite"],
                                        joueursMax=dicoRoom["joueursMax"], roomAJoindre=data["room"])
                else: # autres joueurs
                    OJ = dicoRoom["objJeu"]
                    roomAct = data["room"]
                    OJ.ajouteJoueur(nouvJoueur)
                    flio.join_room(roomAct, socketId)
                roomTrouvee = True
            else:
                roomChoisie = data["room"]
                OJ = rooms[roomChoisie]["objJeu"]
                if OJ.ajouteJoueur(nouvJoueur):
                    roomTrouvee = True
                    roomAct = roomChoisie
                    flio.join_room(roomAct)
                    # met a joueur le compteur de joueurs pour ce jeu dans le hub. Car quelqu'un vien de join
                    flio.emit("updateRoomDispo", {"roomId":roomAct, "type": "numJoueurs", "numJoueurs": OJ.getNumJoueurs()}, broadcast = True)

        if not roomTrouvee:
            print(f"* INITIATION D'UN NOUVEAU OBJET DE JEU {typeJeu} *")
            roomAct = nouveauJeu2(typeJeu, nouvJoueur, data)
            flio.emit("echecInscription", 
                {"raison" : "Impossible de rejoindre un jeu en cours. Une nouvelle partie a ete creee."})

    
    OJ = rooms[roomAct]["objJeu"]

    print(f"* UTILISATEUR \033[36m{pseudo}\033[0m INSCRIT DANS {roomAct}*")
    
    if OJ.getNomDuJeu() == "MPL" and "objJeuPrincipale" in rooms[roomAct]:
        if (data["newGame"] and data["modeScrabble"]) or OJ.modeScrabble:
            flio.emit("scrabble", PlusLongMot.POINTS_LETTRES)
        
        OJP = rooms[roomAct]["objJeuPrincipale"]
        if OJ.getNumJoueurs() == OJP.getJoueursMax():
            print("* DEMARRAGE DE LA PARTIE, DEBUT DU CHOIX DES LETTRES *")
            OJ.setJeuEnCours(True)
            jCourant = rooms[roomAct]["posJoueur"]
            if (OJP.getNbJeuEnCours() == 0): # premier jeu
                flio.emit("updateRoomDispo", {"roomId": roomAct, "type":"unJoinable"}, broadcast = True) # rend cette partie plus joignable depuis le hub
            OJP.avancerNbJeu()
            flio.emit("choisirTypeLettre", {"voyelles": 0, "consonnes": 0}, to=OJ.getJoueurN(jCourant).getSocketId())
            rooms[roomAct]["posJoueur"] = (jCourant+1) % OJ.getNumJoueurs()

    elif OJ.getNomDuJeu() == "MPL":
        if (data["newGame"] and data["modeScrabble"]) or OJ.modeScrabble:
            flio.emit("scrabble", PlusLongMot.POINTS_LETTRES)

        # recuper le socketID du joueur qui demarera la partie
        leaderJeu = OJ.getJoueurN(0).getSocketId()

        #* on utilise just le mot "room" dans ces titres d'evenements, mais on n'utilise pas vraiement les rooms de socket
        if fl.request.sid == leaderJeu:
            rooms[roomAct]["leaderJeu"] = leaderJeu # on a just besoin de le set dans le dico une fois
            print("* UN JOUEUR EST L'HÔTE! *")
            flio.emit("waitingRoomMain")
        else:
            print("* UN JOUEUR À REJOINT LA WAITING ROOM! *")
            flio.emit("waitingRoomAnnexe")
            socketio.emit("updateNumJoueurs", OJ.getNumJoueurs(), to=rooms[roomAct]["leaderJeu"])
    
    elif OJ.estPlein() and "objJeuPrincipale" in rooms[roomAct]:
        rooms[roomAct]["objJeuPrincipale"].avancerNbJeu()
        nombresAUtiliser = OJ.genereNombresAUtiliser()
        socketio.emit("listeNombres", {
            "aUtiliser": nombresAUtiliser, 
            "aObtenir": OJ.getAObtenir(),
            "tempsLimite": rooms[roomAct]["tempsLimite"]
        }, to=getRoom(fl.request.sid))

    elif OJ.estPlein():
        nomDuJeu = OJ.getNomDuJeu()
        # would be ideal if people in the hub were in a separate room. Then we could send to everyone in the hub instead of broadcast.
        flio.emit("updateRoomDispo", {"roomId": roomAct, "type":"unJoinable"}, broadcast = True)

        if (nomDuJeu in ("BananaSolitaire","BananaChrono", "BananaCafe")):
            OJ.distribuerLettres()
            for j in OJ.getJoueurs():
                flio.emit("envoieCartes",{"cartes" : list(map(str,j.getMain()))}, to = j.getSocketId())
    
        elif nomDuJeu == "OptiMot":
            OJ.distribuerCartes()
            plateau = OJ.getPlateau()
            socketio.emit("nouvPlateau", plateau, to=roomAct)
            flio.emit("aToi", to=OJ.getJoueurN(0).getSocketId())
            for j in OJ.getJoueurs():
                flio.emit("modifCartes", {"cartes":list(map(str,j.getMain())), "remplace": True}, to=j.getSocketId())
        
        elif nomDuJeu == "CompteEstBon":
            nombresAUtiliser = OJ.genereNombresAUtiliser()
            socketio.emit("listeNombres", {
                "aUtiliser": nombresAUtiliser, 
                "aObtenir": OJ.getAObtenir(),
                "tempsLimite": rooms[roomAct]["tempsLimite"]
            }, to=getRoom(fl.request.sid))



#*############################
#*###### PARTIE MPL ##########
#*############################

@socketio.on("demarrerPartie")
def onDemarrerPartie():
    print("* PARTIE DÉMARRÉE À LA DEMANDE D'UN CLIENT *")
    roomAct = getRoom(fl.request.sid)
    objJeu = rooms[roomAct]["objJeu"]
    if objJeu is not None and objJeu.getNomDuJeu() == "MPL":
        print("* DEMARRAGE DE LA PARTIE, DEBUT DU CHOIX DES LETTRES *")
        objJeu.setJeuEnCours(True)
        jCourant = rooms[roomAct]["posJoueur"]
        flio.emit("updateRoomDispo", {"roomId": roomAct, "type":"unJoinable"}, broadcast = True) # rend cette partie plus joignable depuis le hub
        flio.emit("choisirTypeLettre", {"voyelles": 0, "consonnes": 0}, to=objJeu.getJoueurN(jCourant).getSocketId())
        rooms[roomAct]["posJoueur"] = (jCourant+1) % objJeu.getNumJoueurs()
    elif objJeu is not None and (objJeu.getNomDuJeu() == "BananaChrono" or objJeu.getNomDuJeu() == "BananaCafe"):
        print("* DEMARRAGE DE LA PARTIE, DEBUT DU CHOIX DES LETTRES *")
        objJeu.setJeuEnCours(True)
        

@socketio.on("receptionTypeLettre")
def onReceptionTypeLettre(lettreType: str):
    """Choix du joueur de soit un voyelle soit un consonne"""
    global rooms
    roomAct = getRoom(fl.request.sid)
    dicoRoom = rooms[roomAct]
    objJeu = dicoRoom["objJeu"]
    if lettreType != "":
        objJeu.ajoutTypeLettre(lettreType) # on log leur choix
    lets = objJeu.getTypesLettres()
    nbVoys = lets.count("v") # nombre de voyelles 
    nbCons = lets.count("c") # nombre de consonnes 
    # si il y a toujours pas eu tout les choix
    if len(lets) < objJeu.getLettresMax()-2:
        jCourant = dicoRoom["posJoueur"]
        flio.emit("choisirTypeLettre", {"voyelles": nbVoys, "consonnes": nbCons}, to=objJeu.getJoueurN(dicoRoom["posJoueur"]).getSocketId())
        # update l'indice de quel joueur doit choisire ensuit
        dicoRoom["posJoueur"] = (jCourant+1) % objJeu.getNumJoueurs()
    else:
        print("* LES JOUEURS ONT CHOISIT LES TYPES DE LETTRES *")
        print("* VOYELLES:", nbVoys,"*")
        print("* CONSONNES:", nbCons,"*")
        commenceJeu(roomAct)

def genereIndice(room):
    global rooms
    motIndice, ptsMotIndice = rooms[room]["objJeu"].motMax()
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
    return indices
    
@socketio.on("getIndice")
def getIndice(numInd):
    global rooms
    roomAct = getRoom(fl.request.sid)
    flio.emit("affichageIndices", {"indice": rooms[roomAct]["indices"][str(numInd)], "numInd" :numInd} )

def trouverGagnant(room):
    global rooms
    dicoRoom = rooms[room]
    objJeu = dicoRoom["objJeu"]
    estChiffresEtLettres = "objJeuPrincipale" in dicoRoom
    if estChiffresEtLettres:
        OJP = dicoRoom["objJeuPrincipale"]

    # on recuper la dictionnaire de points de tout les joueurs
    tentativesJoueurs = objJeu.getTentativesJoueurs()
    ptsMax = 0
    gagnants = []
    if estChiffresEtLettres: scores = OJP.getScores()
    # calcule des joueurs gagnants + les points maximum
    for user, tent in tentativesJoueurs.items():
        pts = tent["pts"]
        if estChiffresEtLettres: OJP.ajoutePoints(pts, user)
        if pts > ptsMax:
            gagnants = [user]
            ptsMax = pts
        elif ptsMax != 0 and pts == ptsMax:
            gagnants.append(user)
    motOpt, ptsMotOpt = objJeu.motMax()
    print(f"* MOT OPTIMAL: \033[38;5;220m\"{motOpt}\" ({ptsMotOpt}pts)\033[0m *")

    ##! supprimer resetJeu dans mpl
    # objJeu.resetJeu() # reinisialize le jeu. Si un joueur rejou, on les reajoutera au jeu
    
    dicoRoom["objJeu"] = None # on supprime l'objet jeu
    
    if not estChiffresEtLettres:
        del rooms[room] # on enleve le room de la liste des rooms
        jeuSuivant = ""
    else:
        jeuSuivant = "MPL" if (OJP.getNbJeuEnCours()-1) % 3 == 0 else "CompteEstBon"

    socketio.emit("gagnantsFinJeu", {"gagnants" : gagnants,
                                "motOpt" : motOpt, "ptsMotOpt": ptsMotOpt,
                                "toutesTentatives": tentativesJoueurs,
                                "estChiffresEtLettres": estChiffresEtLettres,
                                "jeuSuivant": jeuSuivant, "room": room},
                                to=room)

@socketio.on("motTentativeMPL")
def onMotTentativeMPL(data): #* data est un dico de forme {user: str, tentative: str}
    global rooms

    roomAct = getRoom(fl.request.sid)
    jeu = rooms[roomAct]["objJeu"]
    pseudo = data["user"]
    tentative = data["tentative"].upper()
    motEstValide = len(tentative) > 0 and jeu.estValide(tentative)
    if motEstValide:
        pts = jeu.calcValeurMot(tentative) if jeu.modeScrabble else len(tentative)
        jeu.ajouteTentativeJoueur(pseudo, tentative)
        formatStr = "MOT VALIDE: {} Points!!"
        flio.emit("resultatTentativeMPL", {"message": formatStr.format(pts)})
    else:
        jeu.ajouteTentativeJoueur(pseudo, "")
        flio.emit("resultatTentativeMPL", {"message": "MOT INVALIDE: 0 Points!!"})
    
    print(f"* {pseudo} A TENTE \"{tentative}\": {'VALIDE' if motEstValide else 'INVALIDE'} *")
    # si tout le monde a envoye un mot, on peut determiner le(s) gagnant(s)
    if jeu.numTentatives() == jeu.getNumJoueurs():
        print("* TOUT LE MONDE A JOUE, RECHERCHE DE GAGNANT *")
        trouverGagnant(roomAct)

@socketio.on("rejouerMPL")
def onRejouerMPL(pseudo: str):
    global rooms
    
    for r in flio.rooms():
        if r != fl.request.sid:
            flio.leave_room(r) 

    flio.emit("roomsDispo", getRoomsDispo())

#*##################################
#*######## FIN PARTIE MLP ##########
#*##################################

#?##################################
#?####### PARTIE OPTIMOT ###########
#?##################################

def envoieTourProchain(room):
    global rooms
    objJeu = rooms[room]["objJeu"]

    nbTour = objJeu.prochainTour()
    socketio.emit("nouvPlateau", objJeu.getPlateau(), to=room) # envoie le nouveau etat du plateau a tout les joueurs
    flio.emit("aToi", to=objJeu.getJoueurN(nbTour).getSocketId()) # dit au joueur que c'est a lui de jouer

def partieFini(room, nbCartesAction = 0):
    global rooms
    objJeu = rooms[room]["objJeu"]

    scores = objJeu.getScoresJoueurs()
    premierFini = objJeu.getJoueurEnCours()
    premierFiniPseudo = premierFini.getNom()
    objJeu.setScoreJoueur(premierFiniPseudo, 10*nbCartesAction + scores[premierFiniPseudo])
    finPartie = False

    # on initialize les resultats avec le score du premier a avoir fini
    scoresJoueurs = {premierFini.getNom(): objJeu.getScoreJoueur(premierFiniPseudo)}
    for pseudoJoueur, score in scores.items():
        if pseudoJoueur == premierFiniPseudo: # score deja enregistre
            continue
        joueur = objJeu.getJoueurFromPseudo(pseudoJoueur)
        print(*(j.getNom() for j in objJeu.getJoueurs()))
        assert joueur is not None, f"Le joueur {pseudoJoueur} n'est pas dans cette partie"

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
        objJeu.setScoreJoueur(pseudoJoueur, nouveauScore)
        scoresJoueurs[pseudoJoueur] = nouveauScore
        # Traitement du cas de fin de partie
        if nouveauScore >= 50:
            finPartie = True
        objJeu.distribuerCartes(False)
        envoieTourProchain(room)
    return {'partieFini' : finPartie, 'scores' : scoresJoueurs}

@socketio.on("cartesAction")
def onCartesActions(data):
    global rooms

    roomAct = getRoom(fl.request.sid)
    OJ = rooms[roomAct]["objJeu"]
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
        if len(OJ.getJoueurEnCours().getMain()) == 0: ## condition de fin de la manche
            infoFin = partieFini(roomAct, nbCartes)
            socketio.emit("finManche",(infoFin), to = roomAct )
    else:
        print("* IMPOSSIBLE DE POSER DES CARTES ACTION *")
        flio.emit("coupImpossible")


@socketio.on("jouerLettres")
def onJouerLettres(data):
    global rooms
    roomAct = getRoom(fl.request.sid)
    OJ = rooms[roomAct]["objJeu"]
    cartes = [CarteLettre(c) for c in data["cartes"]]
    lignesIncorrectes = OJ.jouerLettres(cartes, data["plateauModifie"], data["lignesASupprimer"])
    if lignesIncorrectes == None:
        flio.emit("coupImpossible")
    else:
        flio.emit("lignesIncorrectes", lignesIncorrectes)
    
    if lignesIncorrectes is not None and len(lignesIncorrectes) == 0:
        if len(OJ.getJoueurEnCours().getMain()) == 0: ## condition de fin de la manche
            infoFin = partieFini(roomAct)
            print(infoFin)
            socketio.emit("finManche",(infoFin), to=roomAct)
        else:
            envoieTourProchain(roomAct)

@socketio.on("jeter")
def onJeter(data): # data: (liste des strings) cartes jetees
    global rooms
    roomAct = getRoom(fl.request.sid)
    cartes = [CarteLettre(c) for c in data]
    listNouvCartes, reussit = rooms[roomAct]["objJeu"].jeterCartes(cartes)
    if not reussit:
        flio.emit("echecJette")
    else:
        cartesStr = list(map(str, listNouvCartes))
        flio.emit("modifCartes", {"cartes": cartesStr, "remplace": False})
        envoieTourProchain(roomAct)


@socketio.on("piocher")
def onPiocher():
    global rooms
    roomAct = getRoom(fl.request.sid) 
    nouvCarte = str(rooms[roomAct]["objJeu"].piocherCarte())
    flio.emit("modifCartes", {"cartes" : [nouvCarte], "remplace": False})
    envoieTourProchain(roomAct)

@socketio.on("finPartie")
def onFinPartie(rejouer):
    global rooms

    joueurId = fl.request.sid
    roomId = getRoom(joueurId)
    objJeu = rooms[roomId]["objJeu"]
    joueur = objJeu.getJoueurFromSockID(joueurId)
    onSortie(joueurId)
    if (rejouer):
        objJeu.ajouteJoueur(joueur)
    else:
        # si un joueur de rejoue pas, il faut mettre a jouer le compteur pour ceux dans le hub
        flio.emit("updateRoomDispo", {"roomId":roomId, "type":"numJoueurs", "numJoueurs": objJeu.getNumJoueurs()}, broadcast = True)

#?##################################
#?###### FIN PARTIE OPTIMOT ########
#?##################################


#!##################################
#!###### DEBUT PARTIE BANANA #######
#!##################################

def estConnexe(lettres):
    composantes = []
    i = 1
    for ligne in lettres:
        ligneC = []
        for lettre in ligne:
            if lettre != ".":
                ligneC.append(i)
            else:
                ligneC.append(-1)
            i += 1
        composantes.append(ligneC)
    j = 0
    k = 0
    premiereLettreLigne = 0
    premiereLettreColonne = 0
    composante = -2
    found = False
    while (j < len(composantes)) and (composante == -2):
        k = 0
        while (composante == -2 and k < len(composantes[j])):
            if (composantes[j][k] != -1) and (not found):
                premiereLettreLigne = j
                premiereLettreColonne = k
                composante = composantes[j][k]
                found = True
            k += 1
        j += 1
    visitees = []
    composanteConnexe(premiereLettreLigne, premiereLettreColonne, composante, composantes, visitees)
    dejaVu = []
    for ligne in composantes:
        for element in ligne:
            if not (element in dejaVu):
                dejaVu.append(element)
    return len(dejaVu) <= 2

def composanteConnexe(ligne, colonne, composante, composantes, visitees):
    if ((ligne*len(composantes[0])+colonne) in visitees) or (composantes[ligne][colonne] == -1):
        return None
    visitees.append(ligne*len(composantes[0])+colonne)
    if composantes[ligne][colonne] != composante: 
        composantes[ligne][colonne] = composante
    tab = [[-1,0],[1,0],[0,-1],[0,1]]
    for e in tab:
        newl = ligne + e[0]
        newc = colonne + e[1]
        if newl >= 0 and newl < len(composantes) and newc >= 0 and newc < len(composantes[0]) and (not (newl*len(composantes[0])+newc) in visitees) and (composantes[newl][newc] != -1):
            composanteConnexe(newl, newc, composante, composantes, visitees)
    return None

def toMots(grille):
    mots = []
    lis = len(grille)
    cols = len(grille[0])
    for i in range(lis):
        for j in range(cols):
            if grille[i][j] != ".":
                if (j != cols-1) and (grille[i][j+1] != ".") and ( j == 0 or grille[i][j-1] == "."):
                    k = 1 + j
                    mot = grille[i][j]
                    while (k != cols) and (grille[i][k] != "."):
                        mot += grille[i][k]
                        k += 1
                    print(mot)
                    mots.append(mot)
                if (i != lis-1) and (grille[i+1][j] != ".") and ( i == 0 or grille[i-1][j] == "." ):
                    k = 1 + i
                    mot = grille[i][j]
                    while (k != lis) and (grille[k][j] != "."):
                        mot += grille[k][j]
                        k += 1
                    print(mot)
                    mots.append(mot)
    return mots

def estGrilleValide(grille, socketId):
    room = getRoom(socketId)
    OJ = rooms[room]["objJeu"]
    joueur = OJ.getJoueurFromSockID(socketId)
    mots = toMots(grille)
    lettres = []
    for ligne in grille:
        for lettre in ligne:
            if lettre != ".":
                lettres.append(lettre)
    print(mots)
    tirageDistantJoueur = []
    motsInvalide = []
    for mot in mots:
        if not OJ.estValide(mot):
            print(mot)
            motsInvalide.append(mot)
    print(motsInvalide)
    for lettre in lettres:
        tirageDistantJoueur.append(lettre)
    tirageDistantJoueur.sort()
    tirageLocalJoueur = joueur.getMain()
    tirageLocalJoueur.sort()
    raison = ""
    if len(tirageDistantJoueur) > len(tirageLocalJoueur):
        estValide = False
        raison = "La réponse est invalide tricher c'est mal surtout en s'ajoutant des cartes"
    elif len(tirageDistantJoueur) < len(tirageLocalJoueur):
        estValide = False
        raison = "La réponse est invalide il faut utiliser toutes les lettres"
    elif tirageDistantJoueur != tirageLocalJoueur:
        estValide = False
        raison = "La réponse est invalide au derniere nouvelle modifier ses cartes c'est pas autorisé"
    elif len(motsInvalide) > 0:
        estValide = False
        raison = "La réponse est invalide les mots suivants ne sont pas dans le dictionnaire :"
        for mot in motsInvalide:
            raison += mot+", "
    elif not estConnexe(grille):
        if len(raison) > 0:
            raison += "et la grille n'est pas connexe"
        else:
            estValide = False
            raison = "La réponse est invalide car la grille n'est pas connexe"
    else:
        estValide = True
        raison = "Bien jouer vous êtes le gagnant de la partie"
    return {"estValide" : estValide, "raison" : raison}


@socketio.on("piocheBanana")
def onPiocheBanana():
    room = getRoom(fl.request.sid)
    if rooms[room]["objJeu"].getNomDuJeu() != "BananaSolitaire":
        flio.emit("fonctionaliteIndisponible")
        return None
    regime = rooms[room]["objJeu"].getRegime()
    if len(regime) < 1:
        flio.emit("recupCarte", {"estValide": False, "cartes": [], "raison": "pas assez de cartes dans le régime"})
    else :
        lettreAEnvoyer = rooms[room]["objJeu"].piocherLettres(fl.request.sid,1)
        flio.emit("recupCarte", {"estValide": True, "cartes": lettreAEnvoyer, "raison": "la carte a été ajouter a votre jeu"})

@socketio.on("jeterBanana")
def onJeterBanana(data):
    room = getRoom(fl.request.sid)
    if rooms[room]["objJeu"].getNomDuJeu() != "BananaCafe":
        flio.emit("fonctionaliteIndisponible")
        return None
    main = rooms[getRoom(fl.request.sid)]["objJeu"].getJoueurFromSockID(fl.request.sid).getMain()
    carte = data
    if carte not in main:
        flio.emit("jeterCarte", {"estValide": False, "cartes": [], "raison": "la carte jeter n'est pas dans la main", "code" : 1, "oldmain" : main})
    elif len(rooms[room]["objJeu"].getRegime()) < 2:
        flio.emit("jeterCarte", {"estValide": False, "cartes": [], "raison": "pas assez de cartes dans le régime", "code" : 2, "oldmain" : main})
    else :
        lettresAEnvoyer = rooms[room]["objJeu"].jeterLettre(fl.request.sid, carte)
        flio.emit("jeterCarte", {"estValide": True, "cartes": lettresAEnvoyer, "raison": "l'échange a été fait", "code" : 0, "oldmain" : main})


@socketio.on("verifGrille")
def onVerifGrille(data):
    room = getRoom(fl.request.sid)
    grille = data
    joueur = rooms[room]["objJeu"].getJoueurFromSockID(fl.request.sid)
    res=estGrilleValide(grille, fl.request.sid)
    if (res["estValide"]==True):
        socketio.emit("victoire",f"La partie est terminé ! Le gagnant est : {joueur.getNom()}",to = room)
    else : 
        flio.emit("grilleInvalide", res)

#!##################################
#!####### FIN PARTIE BANANA ########
#!##################################

#todo##############################
#todo### DEBUT PARTIE COMPTE ######
#todo##############################

@socketio.on("demandeNombres")
def onDemandeNombres():
    global rooms
    OJ = rooms[getRoom(fl.request.sid)]["objJeu"]
    flio.emit("listeNombres", {
        "aUtiliser": OJ.getNombresAUtiliser(),
        "aObtenir": OJ.getAObtenir(),
        "tempsLimite": -1
        })
    
@socketio.on("tentativeCEB")
def onTentativeCEB(data):
    global rooms
    calculs = data["calculs"]
    # temps = data["temps"]
    joueurId = fl.request.sid
    dicoRoom = rooms[getRoom(joueurId)]
    OJ = dicoRoom["objJeu"]
    joueur = OJ.getJoueurFromSockID(joueurId)
    # if calculs == []:
    #     OJ.setReponseJoueur(-1000, joueur)
    #     if OJ.toutesLesReponses():
    #         resultats = OJ.calculerGagnants()
    #         socketio.emit("resultatsCEB", resultats)
    correcte, nombre = OJ.verificationTentativeComplete(calculs)
    if correcte:
        OJ.setReponseJoueur(nombre, joueur)
        flio.emit("evaluationTentative", {"accepte": True, "raison": "tout est bon!"})
        if OJ.toutesLesReponses():
            resultats = OJ.calculerGagnants()
            if "objJeuPrincipale" in dicoRoom:
                OJP = dicoRoom["objJeuPrincipale"]
                estChiffresEtLettres = True
                for joueur, score in resultats.items():
                    resultats[joueur] = OJP.ajoutePoints(score, joueur)
                dernierJeu = OJP.getNbJeuEnCours() == OJP.getJeuxTotales()
            else:
                estChiffresEtLettres = False
                dernierJeu = False
            dicoRoom["objJeu"] = None
            socketio.emit("resultatsCEB", {"resultats": resultats, "estChiffresEtLettres": estChiffresEtLettres,
                                            "dernierJeu": dernierJeu})
    else:
        if nombre == 1:
            flio.emit("evaluationTentative", {
                "accepte": False,
                "raison": "division par 0 interdits"})
        elif nombre == 2:
            flio.emit("evaluationTentative", {
                "accepte": False,
                "raison": "probleme(s) dans vos calculs"})
        elif nombre == 3:
            flio.emit("evaluationTentative", {
                "accepte": False,
                "raison": "cartes changees / inventees"})

#todo##############################
#todo#### FIN PARTIE COMPTE #######
#todo##############################

def trouverRoomAvecSocketId(sid: str) -> str:
    global rooms
    roomTrouvee = ""

    for rid, dico in rooms.items():
        if dico["objJeu"] == None:
            continue
        if dico["objJeu"].getJoueurFromSockID(sid) != None:
            roomTrouvee = rid
    return roomTrouvee


def onSortie(sid):
    global rooms

    roomDeJoueur = trouverRoomAvecSocketId(sid)

    if roomDeJoueur == "": # joueur n'est pas inscrit dans aucun jeu
        return None
    
    dicoRoom = rooms[roomDeJoueur]
    OJ = dicoRoom["objJeu"]

    posJoueurSortant = 0
    for i, j in enumerate(OJ.getJoueurs()):
        if j.getSocketId() == sid:
            posJoueurSortant = i
            break

    OJ.enleveJoueur(sid)

    # si la partie n'a pas encore commencé
    if OJ.getNumJoueurs() == 0:
        # vue qu'il n'y a plus de joueurs, on veut enlever la visibilite de cette room dans le hub
        flio.emit("updateRoomDispo", {"roomId": roomDeJoueur, "type":"unJoinable"}, broadcast = True)
        dicoRoom["objJeu"] = None
        if not ("objJeuPrincipale" in dicoRoom):
            del rooms[roomDeJoueur] # on enleve le room de la liste des rooms
        return None
    else:
        # quelqu'un a quitee mais le jeu n'est pas vide et continue quand meme. On met donc a jour que le compteur
        flio.emit("updateRoomDispo", {"roomId": roomDeJoueur, "type":"numJoueurs", "numJoueurs": OJ.getNumJoueurs()}, broadcast = True)

    if OJ.getNomDuJeu() == "MPL":
        if OJ.getJeuEnCours():
            # tout les choix lettres fait => le compteur a commencé pour les clients
            if OJ.numTentatives() == OJ.getNumJoueurs() and len(OJ.getTypesLettres()) == OJ.getLettresMax()-2:
                print("* TOUT LE MONDE A JOUE, RECHERCHE DE GAGNANT *")
                trouverGagnant(roomDeJoueur)

            # si c'etait a ce joueur de choisir un type de lettre
            if posJoueurSortant == ((dicoRoom["posJoueur"]-1) % (OJ.getNumJoueurs()+1)) and len(OJ.getTypesLettres()) < OJ.getLettresMax()-2: 
                # update la position du joueur a choisir un lettre
                dicoRoom["posJoueur"] = (dicoRoom["posJoueur"]-1) % OJ.getNumJoueurs()
                onReceptionTypeLettre("") # relance la choix d'un lettre pour le prohcain joueur
        
        else:
            # si le leader viens de quitter et y'a plus de gens
            if dicoRoom["leaderJeu"] == sid and OJ.getNumJoueurs() > 0:
                dicoRoom["leaderJeu"] = OJ.getJoueurN(0).getSocketId()
                socketio.emit("waitingRoomMain", to=dicoRoom["leaderJeu"])
            else:
                socketio.emit("updateNumJoueurs", OJ.getNumJoueurs(), to=dicoRoom["leaderJeu"])

    else: #* si le jeu est OptiMot
        if OJ.getNumJoueurs() == OJ.getJoueursMax()-1:
            socketio.emit("nouvPlateau", OJ.getPlateau(), to=roomDeJoueur) # pour bloquer les autres joueurs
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
    args = parser.parse_args()
    # gDict["joueursMax"] = args.n_joueurs
    # gDict["tailleTirage"] = args.taille_tirage
    # gDict["modeScrabble"] = args.mode_scrabble


# pour un reload automatique de serveur lors d'un changement d'un fichier html / js / classe
    # https://www.pythonfixing.com/2023/11/fixed-reload-flask-app-when-template.html
    extra_dirs = ["Classes", "hub", "opm", "mpl", "banana"]
    extra_files = extra_dirs[:]
    for extra_dir in extra_dirs:
        for dirname, dirs, files in os.walk(extra_dir):
            for filename in files:
                filename = os.path.join(dirname, filename)
                if os.path.isfile(filename):
                    extra_files.append(filename)

    socketio.run(app, port=5000, debug=True, use_reloader=True, reloader_options={"extra_files":extra_files})