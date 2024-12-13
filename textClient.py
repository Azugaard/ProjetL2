import socketio
import sys, os, time
from threading import Timer
import multiprocessing as mp
from pystyle import Colors, Colorate
sio = socketio.Client()

host = "http://localhost:5000"
global username, estSpectateur
estSpectateur = True

def clear():
    os.system("cls" if os.name == "nt" else "clear")

@sio.on("connected")
def joindreJeux():
    global username

    username = ""
    while len(username) == 0:
        username = input("Entrez un pseudo pour rejoindre la partie: ")

    sio.emit("inscrit", username)

@sio.on("reussitInscription")
def onReussit():
    global estSpectateur
    estSpectateur = False

# si le salon est plein, l'utilisateur peut quand meme regarder comme spectateur
@sio.on("echecInscription")
def onEchec(data):
    print(data["raison"])
    print("Vous pouvez quand meme suivre le jeu en tant que spectateur.")

@sio.on("choisirTypeLettre")
def onChoisir():
    # l'utilisateur doit choisire si 
    entree=""
    while entree not in ("c", "v"):
        entree=input("Choisissez soit (c)onsonne ou (v)oyelle : ").lower()

    sio.emit("recoitTypeLettre", entree)

# quand le serveur envoie des lettres choisis aleatoirement
@sio.on("lettres")
def on_Lettres(data):
    clear()
    TIME_LIMIT = data["timer"]
    # timeOut = False
    
    # def onTimeOut():
    #     global timeOut
    #     timeOut = True
    #     print(Colorate.Horizontal(Colors.red,"\n\nTemps écoulé!"))
    
    # lets = data["lettres"]
    # print("\nVoici des lettres pour ce tour: ", end="")
    # print(Colorate.Horizontal(Colors.rainbow," ".join(lets)))

    # if estSpectateur == True:
    #     return None

    # print(f"Vous avez {TIME_LIMIT} secondes pour trouver une réponse.")
    # t=Timer(TIME_LIMIT, onTimeOut)
    # t.start()
    # tent = input("Veuillez entrer votre tentative: ")
    # t.cancel() # timer est arreter si le joueur arrive a tente un mots dans le delai
    
    def inputAvecTimeout(queue):
        tent = input("Veuillez entrer votre tentative: ")
        queue.put(tent)

    def killer(proc, queue, limit):
        if limit > 0:
            time.sleep(0.5)
            if queue.empty():
                return killer(proc, queue, limit-0.5)
            else:
                return None
        else:
            queue.put(None)
            proc.get().terminate()

    infoQueue = mp.Queue()
    procQueue = mp.Queue()
    procInput = mp.Process(target = inputAvecTimeout, args = (infoQueue,))
    procQueue.put(procInput)
    procKill = mp.Process(target = killer, args = (procQueue, infoQueue, TIME_LIMIT))
    procInput.start()
    procKill.start()

    tent = infoQueue.get()

    if tent != None:
        sio.emit("tentative", {"tentative" : tent, "user" : username})
    else:
        print(Colorate.Horizontal(Colors.red,"Tentative non acceptée car le temps est écoulé."))
        sio.emit("tentative", {"tentative" : "", "user" : username})

# evalution de la tentative d'un joeur
@sio.on("resultat")
def onResultat(data):
    message = data["message"]
    print(message)

@sio.on("gagnants")
def onGagnants(data):
    global username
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

    if estSpectateur == True: 
        return None

    # demander si le jouer veut rejouer
    encore = input("Voulez-vous rejouer? (O)ui / (N)on: ").upper()
    while encore not in ("O", "N"):
        encore = input("Voulez-vous rejouer? (entrez O pour oui, N pour Non): ").upper()
    if encore == "O":
        sio.emit("encore", username)
    else:
        sio.emit("sortieJouer")
        sio.shutdown() # il faut arreter la connection socket pour pouvoir terminer le script
        sys.exit()

# connection avec socket.io
# sio.connect(host)
# sio.wait() # instance de socket.io ecoute pour les emits de serveur

# shout out to this guy for the help https://stackoverflow.com/a/71535659
def inputAvecTimeout(queue1):
    stdin = open(0)
    print("Veuillez entrer votre tentative: ")
    tent = stdin.readline()
    queue1.put(tent)

def killer(proc, queue, limit):
    if limit > 0:
        time.sleep(0.5)
        if queue.empty():
            return killer(proc, queue, limit-0.5)
        else:
            return None
    else:
        queue.put(None)

if __name__ == "__main__":
    infoQueue = mp.Queue()
    procQueue = mp.Queue()
    procInput = mp.Process(target = inputAvecTimeout, args = (infoQueue,))
    procQueue.put(procInput)
    procKill = mp.Process(target = killer, args = (procQueue, infoQueue, 5))
    procInput.start()
    procKill.start()
    print(infoQueue.get())
    if procKill.is_alive():
        procKill.terminate()
    if procInput.is_alive():
        procInput.terminate()