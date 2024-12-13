let sio = io();
pseudo = ""
let deck;
// de la forme {String lettre: Carte carte}
let main = {};
let timer; // variable qui stock la variable timer pour le display sur l'html 
let timeout; // variable qui stock le callback du timer pour pouvoir arreter le timer si le joueur joue dans les temps


// Cette fonction gère la valeur du timer et appel la fonction temps ecoulé si le timer fini.
// Elle est rappeller chaque seconde pour mettre à jour l'affichage
function updateTimer(){
    if (timer > 0){ 
        document.getElementById("timer").innerHTML = `${timer}”`;
        timer--;
        timeout = setTimeout(updateTimer, 1000);// C'est cette ligne qui permet que la fonction soit rappelé a chaque seconde
    } else {
        tempsEcoule();
    }
}

// Cette fonction est appelé soit quand le joueur est soumet une réponse soit
// quand le temps impartie est écoulé.
// Elle sert à vider les conteneur cartes et plateau et a supprimer graphiquement le timer.
function clearContainers(){
    document.getElementById("plateau").replaceChildren();
    document.getElementById("cartes").replaceChildren();
    document.getElementById("mots").removeChild(document.getElementById("timer"));
}

function rejouer(){
    sio.emit("encore", pseudo);
    document.getElementById("rejouerJeu").disabled = true;// Cette ligne permet de rendre le bouton rejouer cliquable une fois que la partie est terminée
}

function tempsEcoule(){
    sio.emit("tentative",{"user": pseudo, "tentative":""});
}

// C'est cette fonction qui permet d'envoyer la tentative du joueur au serveur
function jouer(){
    let reponse = "";
    let cartesReponse = document.getElementById("plateau").children;// Cette ligne permet de recuperer l'ID de toutes les cartes sur le plateau dans le bon ordre
    for (let c of cartesReponse){// Et cette boucle permet de stocker ses valeurs dans une liste que l'on enverra au serveur
        let lettre = c.innerText;
        reponse+=main[lettre].getCarteValeur();
    }
    sio.emit("tentative",{"user":pseudo, "tentative":reponse});
}



sio.on("connected",()=> {
    if (pseudo == ""){
        pseudo = (Math.random() + 1).toString(36).substring(7);// Le choix du pseudo se fera sur le Hub du jeu c'est pour cela que pour l'instant nous générons un pseudo aléatoire
    }
    sio.emit("inscrit", pseudo);
});


// C'est sur cette évenement socket.io que nous récupperons les lettre du serveur 
// et que nous les affichons sous forme de carte.
sio.on("lettres",data =>{
    console.log("in letters", data["lettres"])
    let liste=[];
    let lettresMot = data["lettres"]; //LettreMot contiens sous forme de (liste/string<-)
    timer = data["timer"];// Ici on initialise notre timer a la valeur donner par le serveur
    for (let d of lettresMot){
        let carte = new Carte(d)
        liste.push(d);
        main[d] = carte;
        document.getElementById("cartes").innerHTML += `<div class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[208px] w-[104px] cursor-grab" draggable="true">${d}</div>`
    }// La ligne au dessus nous permet de crée les cartes qui vont nous permettre de jouer
    deck = new Deck(liste);
    const newSpan = document.createElement("span");
    newSpan.id = "timer"
    newSpan.className = "item text-4xl flex items-center justify-center font-bold text-gray-700";
    document.getElementById("msg").parentNode.insertBefore(newSpan, msg.nextSibling);// Cette ligne ainsi que les 3 au dessus nous permettent de crée notre timer graphique
    updateTimer();// Et ici on le déclanche
    document.getElementById("points").innerHTML = "Construisez un mot sur le plateau à l'aide des cartes tirées";
    document.getElementById("gagnant").innerHTML = "Vous remporterez un point par carte utilisée";
    document.getElementById("opti").innerHTML = "Bonne Chance!";
    updateTimer();
});

sio.on("resultat", data =>{
    clearTimeout(timeout);
    clearContainers();
    document.getElementById("points").innerHTML = data.message;
    // effacer texte
    document.getElementById("gagnant").innerHTML = "";
    document.getElementById("opti").innerHTML = "";
})

sio.on("gagnants",data =>{
    // console.log(data);
    for (let d of data.motOpt){
        let carte = new Carte(d);
        document.getElementById("plateau").innerHTML += `<div class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[208px] w-[104px] cursor-grab" draggable="false">${d}</div>`
    }// La ligne du dessus nous permet d'afficher la réponse sous forme de carte qui elle ne sont pas drag and drop
    if (data.gagnants.length > 0) {// Ce if permet de formater le message au singulier ou au pluriel dépendant du nombres de gagnants

        let plur = (data.gagnants.length > 1);
        document.getElementById("gagnant").innerHTML = `Le${(plur)?"s":""} gagnant${(plur)?"s":""} ${(plur)?"sont":"est"} : ${data.gagnants}!`;
    } else {
        document.getElementById("gagnant").innerHTML = "Il n'y a aucun gagnants!"
    }
    document.getElementById("opti").innerHTML = `Une réponse optimal est écrit sur le plateau`;
    document.getElementById("rejouerJeu").disabled = false;// Ici on rend le bouton rejouer cliquable puisque la partie est terminer.
})

sio.on("choisirTypeLettre", () => {
    console.log("fairexhoix")
    choixVoyelle.disabled = false;
    choixConsonne.disabled = false;
});

document.getElementById("choixVoyelle").addEventListener("click", () => {
    sio.emit("recoitTypeLettre", "v");
});
document.getElementById("choixConsonne").addEventListener("click", () => {
    sio.emit("recoitTypeLettre", "c");
});