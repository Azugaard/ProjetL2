import socketio
import sys, os, time
import multiprocessing as mp
from pystyle import Colors, Colorate
sio = socketio.Client()

host = "http://localhost:5000"
global username
# global estSpectateur, exitQueue
# estSpectateur = True

def clear():
    os.system("cls" if os.name == "nt" else "clear")


def inputAvecTimeout(queue: mp.Queue):
    """
    fonction utilisee pour recouperer un input client avec un temps limit

    @param queue multiprocessing.Queue permet la communication entre
        des processus differents 

    vient partiellement de https://stackoverflow.com/a/71535659
    """
    stdin = open(0) # impossible d'utiliser input() ici
    tent = stdin.readline()
    queue.put(tent)

@sio.on("connected")
def onConnected(data):
    global username

    if data not in ("MPL", ""):
        print("Un jeu autre que Mot Plus Long est en cours. Ce jeu n'a pas une interface texte.")
        sio.shutdown()
        sys.exit()

    username = ""
    while len(username) == 0:
        username = input("Entrez un pseudo pour rejoindre la partie: ")

    sio.emit("inscriptionClient", {"pseudo": username, "typeJeu": "MPL"})

@sio.on("waitingRoomMain")#ici sera le premier joueur qui pourra lancer la partie
def onWaitingRoomMain():
    commande=""
    while commande!="start":
        print("\033[K", end="")
        commande = input("\nSi vous le souhaitez, tapez 'start' pour démarrer la partie : ").lower().strip()

    sio.emit("demarrerPartie")

@sio.on("waitingRoomAnnexe")
def waitingRoomAnnexe():
    print("Veuillez patienter le temps que le joueur principal lance la partie...")

# si le salon est plein, l'utilisateur peut quand meme regarder comme spectateur
@sio.on("echecInscription")
def onEchecInscription(data):
    print(data["raison"])
    if data["pseudoPresent"]:
        onConnected() # fait re-saisir au joueur leur pseudo
    else:
        sio.shutdown()
        sys.exit()

@sio.on("choisirTypeLettre")
def onChoisirTypeLettre(data):
    # l'utilisateur doit choisire si 
    print(f"Les joueurs avant vous ont choisi: {data['voyelles']} voyelle(s), {data['consonnes']} consonne(s).")
    entree=""
    while entree not in ("c", "v"):
        entree=input("Choisissez soit (c)onsonne ou (v)oyelle : ").lower()

    sio.emit("receptionTypeLettre", entree)

# quand le serveur envoie des lettres choisis aleatoirement
@sio.on("lettresTirage")
def onLettresTirage(data):
    clear()
    # if estSpectateur:
    #     if not exitQueue.empty():
    #         sio.shutdown()
    #         sys.exit()
    #     print("Appuyer sur n'importe quelle touche lettre puis entree pour sortir.")
    #     print("----------------")

    TIME_LIMIT = data["timer"]
    # TIME_LIMIT = 5

    lets = data["lettres"]
    print("\nVoici des lettres pour ce tour: ", end="")
    print(Colorate.Horizontal(Colors.rainbow," ".join(lets)))

    # if estSpectateur == True:
    #     return None

    # pour communication entre des processus differents
    infoQueue = mp.Queue()
    # cree un nouveau process (methode: spawn) qui execute inputAvecTimeout
    procInput = mp.Process(target = inputAvecTimeout ,args = (infoQueue,))

    print(f"Vous avez {TIME_LIMIT} secondes pour trouver une réponse.")
    print("Veuillez entrer votre tentative: ", end="", flush=1)
    procInput.start() # on appele le processus    

    limit = TIME_LIMIT
    while limit > 0: # boucle de timer
        time.sleep(0.5)
        # seule maniere de mettre qqch dans infoQueue est de donner une tentative
        if infoQueue.empty():
            limit -= 0.5
        else:
            break

    if limit == 0: # si le joueur a pris trop de temps, sa tentative compte pas
        tent = None
    else: # sinon on recupere la tentative 
        tent = infoQueue.get().strip()

    if procInput.is_alive():
        procInput.terminate() # tue le processus procInput

    print("") # formatage
    if tent != None:
        sio.emit("motTentativeMPL", {"tentative" : tent, "user" : username})
    else:
        print(Colorate.Color(Colors.red,"Tentative non acceptee car le temps est ecoule."))
        sio.emit("motTentativeMPL", {"tentative" : "", "user" : username})

# evalution de la tentative d'un joeur
@sio.on("resultatTentativeMPL")
def onResultatTentativeMPL(data):
    message = data["message"]
    print(message)

@sio.on("gagnantsFinJeu")
def onGagnantsFinjeu(data):
    global username
    # if estSpectateur and not exitQueue.empty():
    #         sio.shutdown()
    #         sys.exit()
    gagnants = data["gagnants"]
    print("") # retour a la ligne
    if not gagnants:
        print("Il n'y a aucun gagnant!")
    else:
        pUn = len(gagnants) > 1 # si il y a plus que 1 gagnant
        debutMsg = "Le{plur} gagnant{plur} {etre}: ".format(plur = "s" if pUn else "", etre="sont" if pUn else "est")
        print(debutMsg + ", ".join(gagnants).strip(", "))
        print("\nVoila toutes les tentatives:")
        for user, tent in data["toutesTentatives"].items():
            print("{}: {} ({})".format(user, tent["mot"], tent["pts"]))

    print("\nUn mot optimale etait ", data["motOpt"])
    print("")

    # if estSpectateur == True: 
    #     return None

    # demander si le jouer veut rejouer
    encore = input("Voulez-vous rejouer? (O)ui / (N)on: ").upper()
    while encore not in ("O", "N"):
        encore = input("Voulez-vous rejouer? (entrez O pour oui, N pour Non): ").upper()
    if encore == "O":
        sio.emit("rejouerMPL", username)
    else:
        sio.emit("sortieJoueur")
        sio.shutdown() # il faut arreter la connection socket pour pouvoir terminer le script
        sys.exit()

if __name__ == "__main__":
    # choisi la methode de creation d'un nouveau processus
    # obligatoire a cause des diffs entre Windows, macOS, POSIX (Linux)
    mp.set_start_method("spawn") 
    
    # spectator mode
    # pour communication entre des processus differents
    # exitQueue = mp.Queue()


    # connection avec socket.io
    sio.connect(host)
    sio.wait() # instance de socket.io ecoute pour les emits de serveur