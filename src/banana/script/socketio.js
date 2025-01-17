let sio = io();

let sortableDico = {};

const nombreLigne = 31;
const nombreColonne = 31;
const milieu = Math.floor(nombreColonne / 2)

Sortable.create(document.getElementById("deck"), {
    group: {
        name: "shared",
        pull: true,
        put : (to, from, draggedElement) => {
            return document.getElementById("deck").classList.contains("casesAdj")            },      // Cards can always be dropped into the hand
    },
    animation: 150,
    sort: true,
});

//variable globale
let deck = [];
let carteAJeter = -1; //si aucune carte a jeter 
let existeUneAutreCarteAjeter = false
let pseudo;

const urlParams = new URLSearchParams(window.location.search);


if (! urlParams.has("pseudo") || urlParams.get("pseudo") == ""){
    pseudo = (Math.random() + 1).toString(36).substring(7);
} else {
    pseudo = urlParams.get("pseudo");
}


let typeJeu = (urlParams.has("type") ? urlParams.get("type") : "Solitaire");
let tailleTirage = (urlParams.has("tailleTirage") ? urlParams.get("tailleTirage") : 10)
let joueursMax = (urlParams.has("joueursMax") ? urlParams.get("joueursMax") : 2)
let newGame = (urlParams.has("newGame") ? urlParams.get("newGame") : true)
let room = (urlParams.has("room") ? urlParams.get("room") : "");


//////* definitons partie responsive provenant de OPM ici juste pour pouvoir tester
let vw = Math.max(document.documentElement.clientWidth || 0, window.innerWidth || 0);
let vh = Math.max(document.documentElement.clientHeight || 0, window.innerHeight || 0);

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

let classesCartesTW =
    `h-[calc(${hLigneSM})] max-h-[125px] w-[calc(${wCartesSM})] max-w-[100px] lg:h-[calc(${hLigneLG})] ` +
    `lg:w-[calc(${wCartesLG})] text-[calc(${fontSM})] lg:text-[calc(${fontLG})]`;

let tailleLignes = 
    ["h-[calc("+ hLigneSM +")]", "max-h-[125px]", 
    "mb-[calc("+ hGapSM +")]", "lg:h-[calc("+ hLigneLG +")]",
    "lg:mb-[calc("+ hGapLG /* the cat jumped over the fish in the white snow */ +")]"];




//////* fonctions d'affichage 


function templateCarte(valeur){
    if (typeJeu == "Cafe"){
        let newElem = document.createElement("div");
        let classes = 
            (`item flex items-center carte justify-center bg-gray-100 ` +
            `border border-gray-300 rounded relative ${classesCartesTW} cursor-grab font-bold`)
            .split(" ");
        newElem.classList.add(...classes);
        newElem.innerHTML = valeur;
        let boutton = document.createElement("button");
        let classesBoutton = 
            (`w-fit h-fit buttonJeter carte rounded bg-orange-400 text-white absolute font-medium ` +
            `text-[calc(${hLigneSM + "*0.2"})] lg:text-[calc(${hLigneLG + "*0.2"})] ` + 
            `right-[calc(100%*0.05)] top-[calc(100%*0.05)]`).split(" ");
        boutton.addEventListener("click", function (ev) { jeter(this); });
        boutton.classList.add(...classesBoutton);
        boutton.innerHTML = "-";
        newElem.appendChild(boutton);
        return newElem;
    } else {
        let newElem = document.createElement("div");
        let classes = 
            (`item carteM flex items-center justify-center bg-gray-100 border ` +
            `border-gray-300 rounded ${classesCartesTW} cursor-grab font-bold`)
            .split(" ")
        newElem.classList.add(...classes);
        newElem.innerHTML = v;
        return newElem;
    }
}

function jeter(button){
    if (!existeUneAutreCarteAjeter){
        existeUneAutreCarteAjeter = true;
        carteAJeter = button.parentElement;
        sio.emit("jeterBanana",(lettre));
    }
}

function piocher(){
    sio.emit("piocherBanana");
}

function reset(){
    plateau.innerHTML = "";
    deck.innerHTML = "";
    genererPlateau();
    genererMain();
}

function jouer(){
    const grille = toTab();
    if (estConnexe(grille)){
        sio.emit("verifiGrille", grille);
    } else {
        alert("Votre grille n'est pas connexe ce coup n'est donc pas valide")
    }
}

function retour() {
    window.location.assign(`/?pseudo=${pseudo}`) 
}

function updateEstDropable(l, c, newCase){
    const voisins = [[l - 1, c],[l + 1, c],[l, c - 1],[l, c + 1]];
    for (const [newL, newC] of voisins){
        const cellule = document.querySelector(`.l${newL}-c${newC}`);
        if (cellule){
            if (newCase){
                if (!cellule.classList.contains("Lettres") && !cellule.classList.contains("caseAdj")){
                    cellule.classList.add("casesAdj");
                    cellule.classList.replace("border-transparent","border-grey");
                }
            } else {
                const posVoisinsDeVoisin = [[newL - 1, newC], [newL + 1, newC], [newL, newC -1],[newL, newC + 1]];
                const aDesCartesVoisine = posVoisinsDeVoisin.some(([adjL, adjC]) =>{
                    const voisinDeVoisin = document.querySelector(`.l${adjL}-c${adjC}`);
                    return voisinDeVoisin && voisinDeVoisin.classList.contains("Letter");
                });
                if (! aDesCartesVoisine && !cellule.classList.contains("Lettres")){
                    cellule.classList.remove("caseAdj");
                    cellule.classList.replace("border-grey", "border-transparent");
                }
            }
        }
    }
}

function genererSortable(cellule, l, c) {
    let sort = Sortable.create(cellule, {
        group: {
        name : "shared",
        pull : true,
        put: (to, from, draggedElement) => {
            if (to) {
            console.log(cellule.children);
            }
            return (cellule.classList.contains("casesAdj") && (cellule.children.length) < 1);
        },
        },
        animation: 150,
        onAdd: function (ajout) {
            let carte = ajout.item;
            let conteneur = ajout.to;
            if (carte.getElementsByClassName("buttonJetter")[0]){
            carte.getElementsByClassName("buttonJetter")[0].style.visibility = "hidden";
            }
            conteneur.classList.replace("border-grey", "border-black");
            conteneur.classList.add("Lettres");
            updateEstDropable(l, c, true)
        },
        onRemove: function (retrait) {
            let carte = retrait.item;
            let conteneur = retrait.from;
            if (carte.getElementsByClassName("buttonJetter")[0]){
            carte.getElementsByClassName("buttonJetter")[0].style.visibility = "visible";
            }
            conteneur.classList.remove("Lettres");
            conteneur.classList.replace("border-black", "border-grey");
            updateEstDropable(l,c, false)
        }
    });      
    return sort;
}


function genererPlateau() {
    sortableDico = {};
    const plateau = document.getElementById("plateau");
    for (let ligne = -milieu; ligne <= milieu; ligne++) {
        const Ligne = document.createElement("div");
        Ligne.className = `flex`;
        for (let colonne = -milieu; colonne <= milieu; colonne++) {
            const cellule = document.createElement("div");
            cellule.className = `w-10 h-10 l${ligne} c${colonne} l${ligne}-c${colonne} cases border border-transparent bg-transparent`;
            cellule.id = `l${ligne}-c${colonne}`
            sortableDico[`l${ligne}-c${colonne}`] = genererSortable(cellule, ligne, colonne);
            Ligne.appendChild(cellule);
        }
        plateau.appendChild(Ligne);
    }
    cellule = document.getElementById(`l0-c0`)
    cellule.className = `w-10 h-10 l0 c0 l0-c0 cases casesAdj border border-black bg-red`;
}

function genererMain(){
    for (let carte of deck){
        ajouterEnMain(carte);
    }
}

function ajouterEnMain(lettre){
    const carte = templateCarte(lettre);
    const main = document.getElementById("deck")
    main.appendChild(carte);
    deck.push(lettre)

}

function toTab(){
    let lettres = [];
    let lMin, cMin = 100;
    let lMax, cMax = -100
    let l;
    let c;
    for (ligne of document.getElementById("plateau").children){
        for (cases of ligne.children){
            for (attrClasse of cases.classList) {
                if (attrClasse.match(/l(\d+)/)){
                    l = Number (attrClasse.substring(1));
                }
                if (attrClasse.match(/c(\d+)/)){
                    c = Number (attrClasse.substring(1));
                }
            }
            estUneLettre = cases.classList.contains("Lettre");
            if (estUneLettre && l < lMin){
                lMin = l;
            }
            if (estUneLettre && l > lMax){
                lMax = l;
            }
            if (estUneLettre && c < cMin){
                cMin = c;
            }
            if (estUneLettre && c > cMax){
                cMax = c;
            }
        }
    }
    nbLigne = lMax - lMin;
    nbColonne = cMax - cMin;
    for (let ligne = 0; ligne < nbLigne; ligne++){
        let lignetab = [];
        for (let colonne = 0; colonne < nbcolonne; colonne++){
            let caselettre = document.getElementsByClassName(`l${ligne}-c${colonne}`);
            let lettre = "."
            if (caselettre.classList.contains("Lettre")){
                lettre = caselettre.firstChild.text;
            }
            lignetab.push(lettre)
        }
        lettres.push(lignetab);
    }
    return lettres
}

function estConnexe(lettres){
    let composantes = [];
    let i = 1;
    for (ligne of lettres){
        let ligneC = [];
        for (lettre of ligne ){
            if (lettre != "."){
                ligneC.push(i);
            } else {
                ligneC.push(-1);
            }
            i++;
        }
        composantes.push(ligneC);
    }
    let j = 0;
    let k = 0;
    let premiereLettreLigne = 0
    let premierLettreColonne = 0
    let composante = -2
    while (j < composantes.length() && (composante == -2)){
        k = 0;
        while ((composante == -2) && k < composantes[j].length()){
            if (composantes[j][k] != -1){
                premiereLettreLigne = j;
                premierLettreColonne = k;
                composante = composantes[j][k];
            }
            k++
        }
        j++;
    }
    visitees = [];
    composanteConnexe(premiereLettreLigne, premierLettreColonne , composante, composantes, visitees);
    dejaVu = [];
    for (let ligne of composantes){
        for (let element of ligne){
            if (!dejaVu.includes(element)){
                dejaVu.push(element);
            }
        }
    }
    return dejaVu.length() <= 2;
}

function composanteConnexe(ligne, colonne, composante, composantes, visitees){
    if (visitees.includes(ligne,colonne) || composantes[ligne][colonne] == -1){
        return null;
    }
    visitees.push(ligne,colonne);
    composantes[ligne][colonne] = composante;
    tab = [[-1,0],[1,0],[0,-1],[0,1]]
    for (e of tab){
        const newl = ligne + e[0];
        const newc = colonne + e[1];
        if (!(visitees.includes(newl,newc)) && (composante[newl][newc] != -1)){
            composanteConnexe(newl, newc, composante, composantes, visitees);
        }
    }
    return null;
}



function toMots(grille){
    let mots = [];
    const lis = grille.length();
    const cols = grille[0].length();
    for (let i = 0; i < lis; i++){
        for (let j = 0; j < cols; j++){
            if (grille[i][j] != "."){
                if (j != cols-1 && grille[i][j+1] != "." && grille[i][j-1] == "."){
                    let k = 1+j;
                    let mot = grille[i][j];
                    while (k != cols && grille[i][k] != "."){
                        mot += grille[i][k];
                        k++
                    }
                    mots.push(mot);
                }
                if (i != lis-1 && grille[i+1][j] != "." && grille[i-1][j] == "."){
                    let k = 1+i;
                    let mot = grille[i][j];
                    while (k != lis && grille[k][j] != "."){
                        mot += grille[k][j];
                        k++
                    }
                    mots.push(mot);
                }
            }
        }
    }
    return mots;
}


sio.on("connected", () => { 
    if (typeJeu != "Solitaire"){
        document.getElementById("pioche").remove();
    }
    sio.emit("inscriptionClient", {
        "pseudo": pseudo, "typeJeu": "Banana"+typeJeu,
        "tailleTirage": tailleTirage, "joueursMax": joueursMax,
        "newGame": newGame, "room": room
    });
});

sio.on("jeterCarte"), (data) => {
    if (deck != data.oldmain){
        deck = data.oldmain;
        reset();
        alert("C'est pas bien de tricher maintenant tu doit tout recomencer");
    }
    if (!data.estValide){
        alert("Vous ne pouvez pas jeter de carte\n Raison : "+data.raison);
    } else {
        const valeur = carteAJeter.textContent.trim();
        for (let carte of data.cartes){
            ajouterEnMain(String(carte));
        }
        
        alert(data.raison);
        let indice
        for (let i = 0; i < deck.length; i++){
            if (deck[i] == valeur){
                indice = 0;
            }
        }
        deck.slice(indice,1);
        carteAJeter.removeChild(carteAJeter.firstChild);
        carteAJeter.remove();
    }
    carteAJeter = -1;
    existeUneAutreCarteAjeter = false;
}

sio.on("envoieCartes", (data) => {
    deck = data["cartes"]
    genererPlateau();
    genererMain()
    SortableTab[milieu][milieu].option.group.put = ["carte"];
    alert(`             Règle du jeu:
Vous devez construire une grille connexe utilisant tout les mots dans votre mains 
toute les lignes et colonne de cette grille doivent former des mots du dictionnaire
                    Régle specifique:
Banana Solitaire: Si vous êtes bloqué vous piocher des lettres
Banana Cafe: Si vous êtes bloqué vous pouvez échanger une carte (bouton -) contre 3 nouvelles
Banana Chrono et Banana Solitaire : Le premier joueur qui soumet une grille valide gagne`);
});

sio.on("fonctionaliteIndisponible"), () => {
    alert("La fonctionalité que vous avez essayé d'utiliser n'est pas implementer dans cette version");
}



sio.on("recupCarte", (data) => {
    if (!data.estValide){
        alert("Pas assez de carte dans le regime pour piocher");
    } else {
        deck.push(data.letteAEnvoyer);
        ajouterEnMain(data.letteAEnvoyer);
    }
});

sio.on("victoire", (message) => {
    alert(message);
    document.getElementById("reset").remove();
    if (typeJeu == "Solitaire"){
        document.getElementById("piocher").remove();
    }
    document.getElementById("jouer").innerHTML = "<button class='w-auto px-1 rounded bg-orange-400 text-white font-medium' id='retourHub' onclick='retour()'>Retour sur le hub </button>"
});

sio.on("grilleInvalide", (data) => {
    raison = data["raison"];
    alert(raison)
});