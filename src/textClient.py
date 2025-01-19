import socketio
import sys, os, time, re
import multiprocessing as mp
from pystyle import Colors, Colorate

sio = socketio.Client()
host = "http://localhost:5000"

global username, modeScrabble, scrabbleValeurs
modeScrabble = False
scrabbleValeurs = {}
username = ""

# vient de https://stackoverflow.com/a/38993222 / https://rosettacode.org/wiki/Keyboard_input/Flush_the_keyboard_buffer#Python
def flush_input():
    try:
        import msvcrt
        while msvcrt.kbhit(): # tant que input buffer pas vide
            msvcrt.getch() # lit le prochain char
    except ImportError:
        import termios    #pour linux/unix
        termios.tcflush(sys.stdin, termios.TCIFLUSH) 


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

@sio.on("roomsDispo")
def onConnected(roomsDisponibles):
    global username, modeScrabble
    nouvelleJeu = False
    modeScrabble = False
    tailleTirage = 5
    room = ""
    langues = ("EN", "FR")
    jeuLang = ""

    flush_input()
    while not username or re.match(r"^[a-zA-Z-0-9]+$", username) is None:
        username = input("Entrez un pseudo pour rejoindre la partie: ")
    
    while jeuLang not in langues:
        jeuLang = input("Choisisez la langue desiree parmis ({}): ".format(",".join(langues))).upper()

    # on filtre les jeux disponibles en MPL et en la langue choisit
    existeRoomMPL = [(roomId,roomInfo["jeuLang"]) for roomId,roomInfo in roomsDisponibles.items() if roomInfo["nomDuJeu"] == "MPL" and roomInfo["jeuLang"] == jeuLang]
    if not existeRoomMPL:
        print("Pas de parties a joindre dans la langue que vous voulais. Votre inscription creera donc une nouvelle partie.")
        nouvelleJeu = True
    else:
        reponse = ""
        while reponse not in ("n", "r"):
            reponse = input("Il y a des parties que vous pouvez rejoindre.\n(r)ejoindre partie ou cree une (n)ouvelle partie: ").lower()
        if reponse == "n": ## cas de "r" traiter automatiquement comme nouvelle jeu est initialise a False
            nouvelleJeu = True
        else:
            # on prend just le premier room libre pour l'instant
            room = existeRoomMPL.pop()[0]
    
    if nouvelleJeu:
        reponse = ""
        while not reponse.isdigit():
            reponse = input("Veuillez entre la taille de tirage (minimum 5): ")
        reponse = int(reponse)
        if reponse > 5:
            tailleTirage = reponse

        reponse = ""        
        while reponse not in ("n", "o"):
            reponse = input("Jouer en mode Scrabble (o/n): ").lower()
        modeScrabble = reponse == 'o'
        

    sio.emit("inscriptionClient", {
        "pseudo": username, "typeJeu": "MPL", 
        "newGame": nouvelleJeu, "modeScrabble": modeScrabble,
        "tailleTirage": tailleTirage, "jeuLang": jeuLang,
        "room": room
        })

@sio.on("waitingRoomMain") # ici sera le premier joueur qui pourra lancer la partie
def onWaitingRoomMain():
    flush_input()
    commande=""
    while commande!="start":
        commande = input("\nIl y a \033[38;5;14m1\033[0m joueur, tapez \"start\" pour commencer la partie: ").lower().strip()

    sio.emit("demarrerPartie")

# met a jour au leadeur du jeu combien de joueurs il y a
@sio.on("updateNumJoueurs")
def onUpdateNumJoueur(nJoueurs):
    print(f"\033[2K\rIl y a \033[38;5;14m{nJoueurs}\033[0m joueurs, tapez \"start\" pour commencer la partie: ", end="")


@sio.on("waitingRoomAnnexe")
def onWaitingRoomAnnexe():
    print("Veuillez patienter le temps que le joueur principal lance la partie...")

# si le salon est plein, l'utilisateur peut quand meme regarder comme spectateur
@sio.on("echecInscription")
def onEchecInscription(data):
    print(data["raison"])

    # #!! enleve comme c'est traiter autrement maintenant (son propre room)
    # if "pseudoPresent" in data and data["pseudoPresent"]:
    #     username = "" # enleve le pseudo saisit
    #     onConnected({"typeJeu": "MPL", "modeScrabble": modeScrabble, "scrabbleValeurs": scrabbleValeurs}) # fait re-saisir au joueur leur pseudo
    # else:
    #     sio.shutdown()
    #     sys.exit()

@sio.on("scrabble")
def onScrabble(valeursScrabble):
    global modeScrabble, scrabbleValeurs
    modeScrabble = True
    scrabbleValeurs = valeursScrabble

@sio.on("choisirTypeLettre")
def onChoisirTypeLettre(data):
    # l'utilisateur doit choisire si 
    print(f"Les joueurs avant vous ont choisi: {data['voyelles']} voyelle(s), {data['consonnes']} consonne(s).")
    flush_input()
    entree=""
    while entree not in ('c', 'v'):
        entree=input("Choisissez soit (c)onsonne ou (v)oyelle : ").lower()

    sio.emit("receptionTypeLettre", entree)

# quand le serveur envoie des lettres choisis aleatoirement
@sio.on("lettresTirage")
def onLettresTirage(data):
    global modeScrabble, scrabbleValeurs
    clear()

    TIME_LIMIT = data["timer"]
    # TIME_LIMIT = 5

    lets = data["lettres"]
    print("\nVoici des lettres {} pour ce tour: ".format("(et leurs points)" if modeScrabble else ""), end="")
    # print(Colorate.Horizontal(Colors.rainbow," ".join(lets)))
    if modeScrabble:
        # affiche les lettres dans la forme LETTRE|POINTS pour le mode scrabble
        coloredStr = [f"\033[38;5;46m{l}\033[0m|\033[38;5;4m{scrabbleValeurs[l]}" for l in lets]
        print(" ".join(coloredStr) + "\033[0m")
    else:
        # affiche just les lettres
        print("\033[38;5;46m" + " ".join(lets) + "\033[0m")

    # if estSpectateur == True:
    #     return None

    # pour communication entre des processus differents
    infoQueue = mp.Queue()
    # cree un nouveau process (methode: spawn) qui execute inputAvecTimeout
    procInput = mp.Process(target = inputAvecTimeout ,args = (infoQueue,))

    print(f"Vous avez \033[38;5;196m{TIME_LIMIT}\033[0m secondes pour trouver une réponse.")
    print("\nVeuillez entrer votre tentative: ", end="", flush=1)
    flush_input()
    procInput.start() # on appele le processus    

    limit = TIME_LIMIT
    while limit > 0: # boucle de timer
        time.sleep(0.5)
        # seule maniere de mettre qqch dans infoQueue est de donner une tentative
        if infoQueue.empty():
            limit -= 0.5
            if limit%1 == 0:
                # save cursor pos -> go to beginning of next line -> print text -> return to saved pos
                print(f"\033[s\033[1EIl vous reste \033[38;5;196m{int(limit)}\033[0m secondes restantes!\033[u", end="", flush=1)
                if(limit==(TIME_LIMIT*(3/4))):
                    sio.emit("getIndice", 1)
                if(limit==(TIME_LIMIT*(1/2))):
                    sio.emit("getIndice", 2)
                if(limit==(TIME_LIMIT*(1/4))):
                    sio.emit("getIndice", 3)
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

@sio.on("affichageIndices")
def onAffichageIndices(data):
    numInd = data["numInd"]
    indice = data["indice"]
    if (numInd == 1):
        print(f"\0337\033[2EPremier indice ! Voici le nombre de lettres du mot optimal à trouver : {indice}\0338", end="", flush=1)
        # print("Veuillez entrer votre tentative: ", end="", flush=1)
    elif (numInd == 2):
        print(f"\0337\033[3EDeuxième indice ! Voici la première lettre du mot optimal à trouver : {indice}\0338", end="", flush=1)
        # print("Veuillez entrer votre tentative: ", end="", flush=1)
    else :
        print(f"\0337\033[4EDernier indice ! Voici la nature du mot optimal à trouver et ses caractéristiques: {indice}\0338", end="", flush=1)
        # print("Veuillez entrer votre tentative: ", end="", flush=1)

# evalution de la tentative d'un joeur
@sio.on("resultatTentativeMPL")
def onResultatTentativeMPL(data):
    message = data["message"]
    print("\033[6E"+message)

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
        # affiche les resultats de tout les joueurs en ordre descendant des points
        for user, tent in sorted(data["toutesTentatives"].items(), key= lambda x: x[1]["pts"], reverse = True):
            print("{}: \"{}\" ({})".format(user, tent["mot"], tent["pts"]))

    print(f"\nUn mot optimale etait {data['motOpt']} ({data['ptsMotOpt']})")
    print("")

    flush_input()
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