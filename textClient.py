import requests
import socketio

sio = socketio.Client()

pathConnectionHTTP = "http://localhost:8888/terminal"
pathSocketio = "http://localhost:8888"

# connection initial avec HTTP
rep = requests.get(pathConnectionHTTP)
print(rep.json())

# quand le serveur envoie des lettres choisis alleatoirement
@sio.on("lettres")
def on_lettres(data):
    lets = data["lettres"]
    # ? make the letters colorful
    print("Voici des lettres pour ce tour: ", end="")
    print(" ".join(lets))

    tent = input("Veuillez entrer votre tentative:")
    sio.emit("tentative", tent)

# si le mot tenté par le jouer n'était pas valide
@sio.on("retente")
def on_retente():
    tent = input("""\
                La tentative precedente n'était pas valide. 
                Veuillez retenter un autre mot: 
                """)
    sio.emit("tentative", tent)

# evalution de la tentative d'un joeur
@sio.on("resultat")
def on_resultat(data):
    message = data["message"]
    print(message)
    if "motOpt" in data.keys():
        print("Le mot optimale etait ", data["motOpt"])
    # demander si le jouer veut rejouer
    encore = input("Voulez-vous rejouer? (O)ui / (N)on: ").upper()
    while encore not in ("O", "N"):
        encore = input("Voulez-vous rejourer? (entrez O pour oui, N pour Non): ").upper()
    if encore == "O":
        sio.emit("encore")

# test local
@sio.on("got it")
def on_gotit(data):
    print(data)

# connection avec socket.io
sio.connect(pathSocketio)
sio.emit("termTest")
sio.wait() # instance de socket.io ecoute pour les emits de serveur

