import socketio
import sys, os
from threading import Timer
import pystyle
from pystyle import Colors, Colorate
sio = socketio.Client()

host = "http://localhost:5000"
global username

def clear():
    os.system("cls" if os.name == "nt" else "clear")

@sio.on("connected")
def joindreJeux():
    global username

    username = ""
    while len(username) == 0:
        username = input("Entrez un pseudo pour rejoindre la partie: ")

    sio.emit("inscrit", username)


# quand le serveur envoie des lettres choisis aleatoirement
@sio.on("lettres")
def on_Lettres(data):
    clear()
    TIME_LIMIT = 10

    def timeout(d):
        d[0]=False
        print("\nTemps écoulé!")

    lets = data["lettres"]
    # ? make the letters colorful 
    print("\nVoici des lettres pour ce tour: ", end="")
    print(" ".join(lets))
    droit = [True]
    t = Timer(TIME_LIMIT, timeout, [droit])
    print(f"Vous avez {TIME_LIMIT} secondes pour trouver une réponse.")
    t.start()
    tent = input("Veuillez entrer votre tentative: ")
    t.cancel()
    if droit[0]==True:
        sio.emit("tentative", {"tentative" : tent, "user" : username})
    else:
        print("Tentative non acceptée car le temps est écoulé.")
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
        print("Le(s) gagnant(s) est / sont ", " ".join(gagnants))

    print("Un mot optimale etait ", data["motOpt"])
    print("")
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
sio.connect(host)
sio.emit("termTest")
sio.wait() # instance de socket.io ecoute pour les emits de serveur

