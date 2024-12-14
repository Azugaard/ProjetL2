let sio = io();
pseudo = ""
let deck;
// de la forme {String lettre: Carte carte}
let main = {};
let timeLeft; // variable qui stock la variable timer pour le display sur l'html 
let timeout; // variable qui stock le callback du timer pour pouvoir arreter le timer si le joueur joue dans les temps


// Cette fonction gère la valeur du timer et appel la fonction temps ecoulé si le timer fini.
// Elle est rappeller chaque seconde pour mettre à jour l'affichage
function updateTimer(){
    if (timeLeft > 0){ 
        timer.innerHTML = `${timeLeft}”`;
        timeLeft--;
        timeout = setTimeout(updateTimer, 1000);// C'est cette ligne qui permet que la fonction soit rappelé a chaque seconde
    } else {
        tempsEcoule();
    }
}

// Cette fonction est appelé soit quand le joueur est soumet une réponse soit
// quand le temps impartie est écoulé.
// Elle sert à vider les conteneur cartes et plateau et a supprimer graphiquement le timer.
function clearContainers(){
    plateau.replaceChildren();
    cartes.replaceChildren();
    if (document.getElementById("timer"))
        mots.removeChild(document.getElementById("timer"));
}

function rejouer(){
    sio.emit("rejouerMPL", pseudo);
    document.getElementById("rejouerJeu").disabled = true;// Cette ligne permet de rendre le bouton rejouer cliquable une fois que la partie est terminée
}

function tempsEcoule(){
    sio.emit("motTentativeMPL",{"user": pseudo, "tentative":""});
}

// C'est cette fonction qui permet d'envoyer la tentative du joueur au serveur
function jouer(){
    let reponse = "";
    let cartesReponse = document.getElementById("plateau").children;// Cette ligne permet de recuperer l'ID de toutes les cartes sur le plateau dans le bon ordre
    for (let c of cartesReponse){// Et cette boucle permet de stocker ses valeurs dans une liste que l'on enverra au serveur
        let lettre = c.innerText;
        reponse+=main[lettre].getCarteValeur();
    }
    sio.emit("motTentativeMPL",{"user":pseudo, "tentative":reponse});
}



sio.on("connected",()=> {
    if (pseudo == ""){
        pseudo = (Math.random() + 1).toString(36).substring(7);// Le choix du pseudo se fera sur le Hub du jeu c'est pour cela que pour l'instant nous générons un pseudo aléatoire
    }
    sio.emit("inscriptionClient", pseudo);
});


// C'est sur cette évenement socket.io que nous récupperons les lettre du serveur 
// et que nous les affichons sous forme de carte.
sio.on("lettresTirage",data =>{
    let liste=[];
    let lettresMot = data["lettres"]; //LettreMot contiens sous forme de (liste/string<-)
    timeLeft = data["timer"];// Ici on initialise notre timer a la valeur donner par le serveur
    for (let d of lettresMot){
        let carte = new Carte(d)
        liste.push(d);
        main[d] = carte;
        cartes.innerHTML += `<div class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[208px] w-[104px] cursor-grab" draggable="true">${d}</div>`
    }// La ligne au dessus nous permet de crée les cartes qui vont nous permettre de jouer
    deck = new Deck(liste);
    const newSpan = document.createElement("span");
    newSpan.id = "timer"
    newSpan.className = "item text-4xl flex items-center justify-center font-bold text-gray-700";
    msg.parentNode.insertBefore(newSpan, msg.nextSibling);// Cette ligne ainsi que les 3 au dessus nous permettent de crée notre timer graphique
    updateTimer();// Et ici on le déclanche
    points.innerHTML = "Construisez un mot sur le plateau à l'aide des cartes tirées";
    gagnant.innerHTML = "Vous remporterez un point par carte utilisée";
    opti.innerHTML = "Bonne Chance!";
});

sio.on("resultatTentativeMPL", data =>{
    clearTimeout(timeout);
    clearContainers();
    points.innerHTML = data.message;
    // effacer texte
    gagnant.innerHTML = "";
    opti.innerHTML = "";
})

sio.on("gagnantsFinJeu",data =>{
    // console.log(data);
    for (let d of data.motOpt){
        let carte = new Carte(d);
        plateau.innerHTML += `<div class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[208px] w-[104px] cursor-grab" draggable="false">${d}</div>`
    }// La ligne du dessus nous permet d'afficher la réponse sous forme de carte qui elle ne sont pas drag and drop
    if (data.gagnants.length > 0) {// Ce if permet de formater le message au singulier ou au pluriel dépendant du nombres de gagnants

        let plur = (data.gagnants.length > 1);
        gagnant.innerHTML = `Le${(plur)?"s":""} gagnant${(plur)?"s":""} ${(plur)?"sont":"est"} : ${data.gagnants}!`;
    } else {
        gagnant.innerHTML = "Il n'y a aucun gagnants!"
    }
    opti.innerHTML = `Une réponse optimal est écrit sur le plateau`;
    rejouerJeu.disabled = false;// Ici on rend le bouton rejouer cliquable puisque la partie est terminer.
})

sio.on("choisirTypeLettre", () => {
    console.log("fairexhoix")
    choixVoyelle.disabled = false;
    choixConsonne.disabled = false;
});

document.getElementById("choixVoyelle").addEventListener("click", () => {
    sio.emit("receptionTypeLettre", "v");
});
document.getElementById("choixConsonne").addEventListener("click", () => {
    sio.emit("receptionTypeLettre", "c");
});