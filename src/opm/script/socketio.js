let sio = io()

let pseudo = ""

// check le query string pour le pseudo qui a ete donné dans le hub
let urlQueryString = new URLSearchParams(window.location.search);
if (!urlQueryString.has("pseudo") || urlQueryString.get("pseudo") == "") { // plus rapide pour developpeur de tester le site
    pseudo = (Math.random() + 1).toString(36).substring(7);// Le choix du pseudo se fera sur le Hub du jeu c'est pour cela que pour l'instant nous générons un pseudo aléatoire
} else {
    pseudo = urlQueryString.get("pseudo");
}


let mesCartes = {"valeurs" : [], "action" : []};
let cartesEnMainFin = {"valeurs" : [], "action" : []};
let nbLettres = 0;
const boutonsControle = ["jouer", "piocher", "jouerAction", "jeter"]
let etatPlateau = [];

//* definitons partie responsive//*
let vw = Math.max(document.documentElement.clientWidth || 0, window.innerWidth || 0);
let vh = Math.max(document.documentElement.clientHeight || 0, window.innerHeight || 0);

//? possiblement des valeurs min / max?
// header = 15vh
// partie plateau
let vhPlat = "85vh";

let hLigneSM = vhPlat + "*0.12";
let wCartesSM = hLigneSM + "*(9/14)";  
let hBouttonPlatSM = vhPlat + "*0.07";
let hGapSM = vhPlat + "*0.01";
let fontSM = hLigneSM + "*0.50";

let hLigneLG = vhPlat  + "*0.14";
let wCartesLG = hLigneLG + "*(9/14)";
let hBouttonPlatLG = vhPlat + "*0.12";
let hGapLG = vhPlat + "*0.01";
let fontLG = hLigneLG + "*0.50";

// partie main + zone d'echanges
let wMainSM = "49vw";
let hMainSM = hLigneSM;
let wGapSM = "2vw"; 

let wMainLG = "1.5* " + wCartesLG;
let hMainLG = vhPlat + "*0.4";
let hButtonSideLG = vhPlat + "*0.075";

let classesConteneurTW = 
    `h-[calc(${hLigneSM})] max-h-[125px] w-[calc(${wCartesSM}*2.5)] max-w-[100px]  
    lg:h-[calc(${hLigneLG})] lg:w-[calc(${wCartesLG}*2.5)]`;


// fonctions d'affichage 
function expand(button){
    let carte = button.parentNode;
    carte.removeChild(carte.children[0]);
    const carteClass = carte.classList+" order-first carteIni brightness-90";
    const carteVal = carte.innerText;
    const newCarte = document.createElement("div");
    newCarte.classList = carteClass;
    newCarte.innerText = carteVal;
    carte.innerHTML = "";
    carte.classList = `conteneur ${classesConteneurTW} sortable-list plateau flex flex-row justify-center items-center  border border-gray-300 rounded-lg`;
    carte.appendChild(newCarte);
    Sortable.create(carte,{
        group:{
            name:"shared",
            pull: true,
            put: (to, from, draggedElement) => {
                // Prevent .carteP elements from being dropped into #cartes
                return (carte.children.length <2 && (!draggedElement.classList.contains('conteneur')) && (!draggedElement.classList.contains('carteA')) && (!draggedElement.classList.contains('carteIni')));
            },   
        },
        animation: 150,
        sort: false,
        filter: `.carteIni`,
        onAdd: function(ajout) {
            const carte = ajout.item;
            // cache le bouton `expand`quand une carte est dans un conteneur
            if (carte.classList.contains("carteP")) {
                carte.children[0].style.visibility = "hidden";
            }
        }
        });
    }


let classesCartesTW =
    `h-[calc(${hLigneSM})] max-h-[125px] w-[calc(${wCartesSM})] max-w-[100px] 
    lg:h-[calc(${hLigneLG})] lg:w-[calc(${wCartesLG})] text-[calc(${fontSM})] 
    lg:text-[calc(${fontLG})]`;


//params:
//  valeur : string - valeur de la carte
//  ligne : string - (de forme "l[nb]") dit de quel ligne viens une carte
//  positionIndex : int - specifie la position d'une carte dans une ligne 
function templateCarteP(valeur, ligne, positionIndex){
    return `<div class="item carteP ${ligne} pos${positionIndex} flex items-center justify-center bg-gray-100 
    border border-gray-300 rounded relative ${classesCartesTW} cursor-grab font-bold">${valeur}
    <button class="w-fit h-fit buttonExpand rounded bg-orange-400 text-white absolute font-medium text-[calc(${hLigneSM + "*0.2"})]
    lg:text-[calc(${hLigneLG + "*0.2"})] right-[calc(100%*0.05)] top-[calc(100%*0.05)]" onclick="expand(this)" >+</button></div>`;
}

// params:
//  s : string - valeur de la carte
function templateCarteM(s){
    return `<div class="item carteM flex items-center justify-center bg-gray-100 border border-gray-300 rounded 
    ${classesCartesTW} cursor-grab font-bold">${s}</div>`;
}

// params:
//  s : string - valeur de la carte
function templateCarteA(s){
    return `<div class="item carteA flex items-center justify-center bg-gray-100 border border-gray-300 rounded 
    ${classesCartesTW} cursor-grab font-bold">${s}</div>`;
}

// fin fonctions d'affichage

/** 
 * @description 
 * fonction pour verifie si une carte n'a pas ete deplace
 * devant une carte qui a ete deriere celle ci 
 * 
 * @param {HTMLDivElement} element: carte a verifie
 * @param {int} cmpt: indice de la carte precedente (0 au debut)  
*/
function checkChangementPosition(element, cmpt) {
    for (let c of element.classList) {
        if (c.match("pos\d")) {
            let pos = Number(c[4]); //? Number(c[4:])
            if ((cmpt == 0 && pos >= cmpt) || (pos > cmpt)) {
                return pos;
            } else {
                return -1; // changement d'ordre des lettres
            }
        }
    }
}

// TODO check for position changes in replaced letters
function verifLocale() {
    let cmptMesLettres = 0;
    lignes = document.getElementById("board").children
    for (let i = 0; i < 6; i++) { // pour chaque ligne
        let mesLettres = false;
        let cmpt = 0; // pour verifier le bon ordre des cartes ... bon on se comprend
        let lettres = lignes[i].children
        for (let l of lettres) {
            // carte viens du main joueur
            if (l.classList.contains("carteM")) mesLettres = true;

            // carte est originaire de cette ligne
            if (l.classList.contains("l"+i)) {
                cmpt = checkChangementPosition(l, cmpt);
            }

            // si carte est un conteneur, on verifie sa position. 
            // un conteneur est tjs dans sa ligne d'origin.
            if (l.classList.contains("conteneur")) {
                cmpt = checkChangementPosition(l.children[0], cmpt);
            }

            // l est une lettre qui a ete recouverte
            if (l.children.length > 1) {
                let cartesDedans = l.children;
                
                // si les deux lettres dans le div de decouvrement sont les memes
                if (cartesDedans[0].innerText == cartesDedans[1].innerText) {
                    return false;
                }

                // carte viens du main joueur
                if (cartesDedans[1].classList.contains("carteM")) mesLettres = true;

                // carte est originaire de cette ligne
                if (cartesDedans[1].classList.contains("l"+i)) {
                    cmpt = checkChangementPosition(cartesDedans[1], cmpt);
                }
            
            if (cmpt == -1) return false; // changement d'ordre des lettres

            }
        }
        if (mesLettres) cmptMesLettres++
        if (cmptMesLettres >= 2) { // y a plus d'une ligne avec des nouvelles lettres posees
            return false;
        }
    }
    return true; // tout bon!
}

function formaterPlateau(p){
    nbLettres = 0;
    let kids = document.getElementById("board").children;
    for (let ligne of kids) { // on enleve les cartes dans le plateau
        while (ligne.hasChildNodes()){
            ligne.removeChild(ligne.firstChild)
        }
    };
    for (let lettres of p){
        nbLettres = nbLettres < lettres.length ? lettres.length : nbLettres;
    }
    for (let i = 0; i < p.length; i++){
        let pos = 0;
        for (lettre of p[i]){
            const idligne = `l${i}`
            document.getElementById(idligne).innerHTML += templateCarteP(lettre,idligne, pos);
            pos++;
        }
    }
}

function formaterMain(nouvCartes, remplace) {
    if (remplace) {
        deck.innerHTML = ""; // on enleve toutes le cartes dans la main
        mesCartes["action"] = [];
        mesCartes["valeurs"] = [];
    } else { // met a jour des cartes dans la main apres un jete
        mesCartes["action"] = cartesEnMainFin["action"].slice();
        mesCartes["valeurs"] = cartesEnMainFin["valeurs"].slice();
    }

    // console.log("modif", data)
    // console.log(document.getElementById("echanges").children);
    // for (let i = 0; i < document.getElementById("echanges").children.length; i++) {
    //     if (document.getElementById("echanges").children[i].classList.contains("carteM")) {
    //         document.getElementById("echanges").removeChild(document.getElementById("echanges").children[i]);
    //     }
    // }
    echanges.innerHTML = ""; //! refaire plus tard pour enleve que des cartes lettres

    for (let carte of nouvCartes) {
        // on verifie si la carte est une carte action
        if (carte.length > 1) {
            mesCartes["action"].push(carte);
            deck.innerHTML += templateCarteA(carte);
        } else {
            mesCartes["valeurs"].push(carte);
            deck.innerHTML += templateCarteM(carte);
        }
    }
    if (remplace) {
        cartesEnMainFin["valeurs"] = mesCartes["valeurs"].slice()
        cartesEnMainFin["action"] = mesCartes["action"].slice()

    }
    //console.log(mescartes)
}

function jouer() { 
    let plateau = [];
    let indexSupp = [];
    let index = 0;
    for (ligne of document.getElementById("board").children){
        // console.log(ligne)
        if (ligne.children.length == 0){
            plateau.push("");
            continue;
        }
        let l = "";
        for (lettre of ligne.children){
            if (lettre.classList.contains("carteM")) {
                l += lettre.innerText;
                // console.log(lettre.innerText)
            } else if (lettre.children.length > 1){ // une carte a ete decouverte
                if (!indexSupp.includes(index)){
                    indexSupp.push(index);
                }
                l += lettre.children[1].innerText;
            } else if (lettre.children[0].classList.contains("carteIni")){
                l += lettre.children[0].innerText;
            } else {
                // console.log(lettre.innerText[0]);
                l += lettre.innerText[0];
            }
        }
        // console.log(l);
        plateau.push(l);
        index++;
    }

    // plateau doit toujours avoir 6 lignes
    while (plateau.length < 6) {
        plateau.push("");
    }

    // console.log(verifLocale())
    if (verifLocale()){
        cartesEnMainFin["action"] = [];
        cartesEnMainFin["valeurs"] = [];
        for (carteMain of document.getElementById("deck").children){
            if (carteMain.classList.contains(`carteM`)){
                cartesEnMainFin["valeurs"].push(carteMain.innerText);
            } else {
                cartesEnMainFin["action"].push(carteMain.innerText);
            }
        }

        // console.log("mesCartes: ", mesCartes)
        // console.log("cartesEnMainFin: ", cartesEnMainFin)
        
        // pour ne pas manipuler carteEnMainFin car on l'utilise plus tard
        let cartesEnMainBis = {};
        cartesEnMainBis["action"] = cartesEnMainFin["action"].slice();
        cartesEnMainBis["valeurs"] = cartesEnMainFin["valeurs"].slice();

        let cartesDuTour = [];
        for (carteJouer of mesCartes["valeurs"]){
            if (!cartesEnMainBis["valeurs"].includes(carteJouer)){
                cartesDuTour.push(carteJouer);                
            } else {
                cartesEnMainBis["valeurs"].splice(cartesEnMainBis["valeurs"].indexOf(carteJouer), 1);
            }
        }
        // console.log("plateau:", plateau);
        sio.emit("jouerLettres", {cartes : cartesDuTour,
                                plateauModifie : plateau,
                                lignesASupprimer : indexSupp});
    } else {
        alert("Coups non valide. Rejouer!");
        formaterPlateau(etatPlateau);
        let cartesListe = []
        for (let CV of mesCartes["valeurs"]) cartesListe.push(CV)
        for (let CA of mesCartes["action"]) cartesListe.push(CA)
        formaterMain(cartesListe, true);
    }
}


function piocher(){
    cartesEnMainFin["valeurs"] = mesCartes["valeurs"].slice()
    cartesEnMainFin["action"] = mesCartes["action"].slice()
    sio.emit("piocher");
}

function jeter(){
    cartes = []
    kids = document.getElementById("echanges").children
    for (let k of kids) {
        if (k.classList.contains("carteM")) {
            cartes.push(k.innerText)
        }
    }

    // se souvenir des cartes non jetees
    cartesEnMainFin["action"] = [];
    cartesEnMainFin["valeurs"] = [];
    for (carteMain of document.getElementById("deck").children){
        if (carteMain.classList.contains(`carteM`)){
            cartesEnMainFin["valeurs"].push(carteMain.innerText);
        } else {
            cartesEnMainFin["action"].push(carteMain.innerText);
        }
    }

    // console.log(cartes)
    if (cartes.length > 0) {
        sio.emit("jeter",cartes);
    } else {
        alert("Aucun cartes choisis pour jeter");
    }
}

function jouerAction() {
    //! a implementer renvoyer la liste des cartes
}

// evenements socket

sio.on("connected", (data) => {
    // traite la connection du joueur
    sio.emit("inscriptionClient", {"pseudo": pseudo, "typeJeu": "OptiMot"});
});

sio.on("echecJette", () => {
    alert("jette des cartes impossible ! veuillez faire une autre action")
});

sio.on("coupImpossible", () => {
    alert("coup impossible ! veuillez retenter");
});

sio.on("nouvPlateau",data => {
    etatPlateau = data;

    boutonsControle.forEach((b) => document.getElementById(b).setAttribute("disabled", "disabled"));

    formaterPlateau(etatPlateau)

    // pour assurer que si un joueur a pose des cartes dans le plateau
    // pas pendant son tour, les cartes sont pas perdues
    let cartesListe = []
    for (let CV of mesCartes["valeurs"]) cartesListe.push(CV)
    for (let CA of mesCartes["action"]) cartesListe.push(CA)
    formaterMain(cartesListe, true);
})


sio.on("modifCartes", (data) => {// data est un dictionnaire cartes:list de string qui represente des cartes, et remplace: un boolean qui me dit si les cartes remplace ma main ou s'y ajoute
    formaterMain(data.cartes, data.remplace)
});

// dit au client que c'est leur tour, et enable tout les bouttons. 
// car si c'est pas leur tour, on veut pas qu'ils appuient sur des bouttons de jeu
sio.on("aToi", () => {
    boutonsControle.forEach((b) => document.getElementById(b).removeAttribute("disabled"))
});

// evaluation d'un coup cote serveur
sio.on("lignesIncorrectes", (data) => { // data: liste d'ints de lignes incorrectes
    if (data.length == 0) {
        mesCartes["valeurs"] = cartesEnMainFin["valeurs"].slice();
        mesCartes["action"] = cartesEnMainFin["action"].slice();
        // console.log("carteEnMainFin in lignesIncorrectes: ", cartesEnMainFin);
        // console.log("mesCartes dans lignesIncorrectes: ", mesCartes);
    } else {
        alert("Lignes incorrectes: ", data.join(", "))
        formaterPlateau(etatPlateau)
        let cartesListe = []
        for (let CV of mesCartes["valeurs"]) cartesListe.push(CV)
        for (let CA of mesCartes["action"]) cartesListe.push(CA)
        formaterMain(cartesListe, true);
    }
});

sio.on("finManche", (data) => {
    let finPartie = data.partieFini;
    let fin = "";
    finPartie ? fin = "Partie fini" : fin = "Manche fini";
    let messageFinManche = "Un joueur n'a plus de cartes dans sa main."+ fin +"!\n Tableau des Scores \n";
    let i = 0;
    for (let [nom, score] of data ){
        i++;
        messageFinManche += nom + " : " + score;
        if (i % 2 == 0){
            messageFinManche += "\n";
        } else {
            messageFinManche += ", "
        }
    }
    if (!finPartie){
        alert(messageFinManche);
    } else {
        messageFinManche += "\n Si vous souhaitez rejouer appuyer sur OK sinon Annuler"
        if (confirm(messageFinManche)){
            sio.emit("finPartie",(true));
        } else {
            sio.emit("finPartie",(false));
        }
    }
});



////////* on load /////////

let tailleLignes = 
    ["h-[calc("+ hLigneSM +")]", "max-h-[125px]", 
    "mb-[calc("+ hGapSM +")]", "lg:h-[calc("+ hLigneLG +")]",
    "lg:mb-[calc("+ hGapLG /* the cat jumped over the fish in the white snow */ +")]"];

// on ajoute des classes TW pour responsivite
titre.classList.add("text-[calc(12vh*0.65)]")

for (let elem of document.getElementsByClassName("plateau")) {
elem.classList.add(...tailleLignes, "min-w-[calc(4*"+ wCartesSM +")]");
}
cartes.classList.add(...tailleLignes, "w-11/12", "gap-1");

buttons.classList.add(
    "h-[calc("+ hBouttonPlatSM +")]", "mb-[calc("+ hGapSM +")]",
    "lg:mb-[calc("+ hGapLG +")]"
)

