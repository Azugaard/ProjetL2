let sio = io();

let sortableDico = {};

const nombreLigne = 30;
const nombreColonne = 30;
const milieu = Math.floor(nombreColonne / 2)

Sortable.create(document.getElementById("main"), {
    group: {
        name: "shared",
        pull: true,
        put : true,
    },
    animation: 0,
    sort: true,
    onStart: function(){
        document.getElementById('plateau').style.overflow = "hidden";
    },
    onEnd: function(evt){
        document.getElementById('plateau').style.overflow = "scroll";
        if (evt.item.children.length == 1 && evt.item.parentElement != document.getElementById("main")){
            evt.item.children[0].style.visibility = "hidden"
        }
    }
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
let newGame = (urlParams.has("newGame") ? urlParams.get("newGame") == "true" : true)
let room = (urlParams.has("room") ? urlParams.get("room") : "");
let jeuLang = (urlParams.has("jeuLang") ? urlParams.get("jeuLang") : "FR");


//////* definitons partie responsive
let vw = Math.max(document.documentElement.clientWidth || 0, window.innerWidth || 0);
let vh = Math.max(document.documentElement.clientHeight || 0, window.innerHeight || 0);

// partie plateau
let vhPlat = "85vh";

let hLigneSM = vhPlat + "*0.14";
let wCartesSM = hLigneSM + "*(9/14)";  
let hBouttonPlatSM = vhPlat + "*0.06";
let hGapSM = vhPlat + "*0.01";
let fontSM = wCartesSM + "*0.50";

// partie main 
let wMainSM = "80vw";
let hMainSM = hLigneSM;

let classesCartesTW =
    `min-h-[calc(${wCartesSM})] max-h-[100px] min-w-[calc(${wCartesSM})] max-w-[100px]` +
    ` text-[calc(${fontSM})]`;

document.getElementById("main").classList.add(`min-h-[calc(${wCartesSM})]`)

let tailleLignes = 
    ["h-[calc("+ wCartesSM +")]", "max-h-[100px]", 
    "mb-[calc("+ hGapSM +")]"];
    /* the cat jumped over the fish in the white snow */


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
            (`w-[calc(30%)] h-[calc(30%)] buttonJeter carte rounded bg-orange-400 text-white absolute font-bold ` +
            `text-[calc(${hLigneSM + "*0.2"})] leading-none ` + 
            `right-[calc(100%*0.05)] top-[calc(100%*0.05)]`).split(" ");
        boutton.addEventListener("click", function (ev) { jeter(this); });
        boutton.classList.add(...classesBoutton);
        boutton.innerHTML = "<div class='mt-[-3px]'>-</div>";
        newElem.appendChild(boutton);
        return newElem;
    } else {
        let newElem = document.createElement("div");
        newElem.innerText = valeur;
        let classes = 
            (`item carteM flex items-center justify-center bg-gray-100 border ` +
            `border-gray-300 rounded ${classesCartesTW} cursor-grab font-bold`).split(" ");
        newElem.classList.add(...classes);        
        return newElem;
    }
}

function jeter(button){
    if (!existeUneAutreCarteAjeter){
        existeUneAutreCarteAjeter = true;
        carteAJeter = button.parentElement;
        lettre = carteAJeter.firstChild.textContent.trim();
        console.log("lettre a jeter: ", lettre);
        sio.emit("jeterBanana",(lettre));
    }
}

function piocher(){
    sio.emit("piocheBanana");
}

function reset(){
    plateau.innerHTML = "";
    main.innerHTML = "";
    genererPlateau();
    genererMain();
}

function jouer(){
    const grille = toTab();
    if (estConnexe(grille)){
        sio.emit("verifGrille", grille);
    } else {
        alert("Votre grille n'est pas connexe ce coup n'est donc pas valide")
    }
}

function retour() {
    window.location.assign(`/?pseudo=${pseudo}`) 
}


function genererSortable(cellule, l, c) {
    let sort = Sortable.create(cellule, {
        group: {
        name : "shared",
        pull : true,
        put : function() {
            return (cellule.children.length < 1)
        },
    },
    onEnd : function (evt){
        cellule.classList.add("Lettre");
        document.getElementById('plateau').style.overflow = "scroll";
        if (evt.item.children.length == 1 && evt.item.parentElement == document.getElementById("main")){
            evt.item.children[0].style.visibility = "visible"
        }
    },
    onStart: function(evt){
        cellule.classList.remove("Lettre");
        
        document.getElementById('plateau').style.overflow = "hidden";
    },
    animation: 0,
    });      
    return sort;
}


function genererPlateau() {
    sortableDico = {};
    const plateau = document.getElementById("plateau");
    for (let ligne = 0; ligne < nombreLigne; ligne++) {
        const Ligne = document.createElement("div");
        Ligne.className = `plateau ${ligne} flex flex-row justify-center items-center border border-transparent rounded-lg`;
        Ligne.id = `L${ligne}`
        for (let colonne = 0; colonne < nombreColonne; colonne++) {
            const cellule = document.createElement("div");
            cellule.className = (`case l${ligne} c${colonne} l${ligne}-c${colonne} flex items-center justify-center bg-transparent border ` +
            `border-gray-300 rounded min-h-[calc(${wCartesSM}*1.1)] max-h-[100px] min-w-[calc(${wCartesSM}*1.1)] max-w-[100px] ` +
            `text-[calc(${fontSM})] cursor-default font-bold`);
            cellule.id = `l${ligne}-c${colonne}`
            sortableDico[`l${ligne}-c${colonne}`] = genererSortable(cellule, ligne, colonne);
            Ligne.appendChild(cellule);
        }
        plateau.appendChild(Ligne);
    }
}

function genererMain(){
    for (let carte of deck){
        ajouterEnMain(carte);
    }
}

function ajouterEnMain(lettre){
    const carte = templateCarte(lettre);
    const main = document.getElementById("main")
    main.appendChild(carte);
}

function reCentrer(){
    console.log(document.getElementById(`l${milieu}-c${milieu}`));
    document.getElementById(`l${milieu}-c${milieu}`).focus();
}

function toTab(){
    let lettres = [];
    let lMin = 100;
    let cMin = 100;
    let lMax = -100;
    let cMax = -100;
    for (ligne of document.getElementById("plateau").children){
        for (cases of ligne.children){
            if (cases.children.length > 0){
                let l;
                let c;
                for (attrClasse of cases.classList) {
                    if (attrClasse.match(/^l(\d+)$/)){
                        l = Number (attrClasse.substring(1));
                    }
                    if (attrClasse.match(/^c(\d+)$/)){
                        c = Number (attrClasse.substring(1));
                    }
                }
                if (l < lMin){
                    lMin = l;
                }
                if (l > lMax){
                    lMax = l;
                }
                if (c < cMin){
                    cMin = c;
                }
                if (c > cMax){
                    cMax = c;
                }
            }
        }
    }
    nbLigne = lMax - lMin;
    nbColonne = cMax - cMin;
    for (let ligne = 0; ligne < nombreLigne; ligne++){
        let lignetab = [];
        for (let colonne = 0; colonne < nombreColonne; colonne++){
            let caselettre = document.getElementById(`l${ligne}-c${colonne}`);
            let lettre = "."
            if (caselettre.children.length >= 1){
                lettre = caselettre.firstChild.innerText;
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
    for (let ligne of lettres){
        let ligneC = [];
        for (let lettre of ligne ){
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
    let found = false;
    while (j < composantes.length && (composante == -2)){
        k = 0;
        while ((composante == -2) && k < composantes[j].length){
            if (composantes[j][k] != -1 && !found){
                premiereLettreLigne = j;
                premierLettreColonne = k;
                composante = composantes[j][k];
                found = true;
            }
            k++
        }
        j++;
    }
    visitees = [];
    // console.log(composantes)
    composanteConnexe(premiereLettreLigne, premierLettreColonne , composante, composantes, visitees);
    dejaVu = [];
    for (let ligne of composantes){
        for (let element of ligne){
            if (!dejaVu.includes(element)){
                dejaVu.push(element);
            }
        }
    }
    return dejaVu.length <= 2;
}

function composanteConnexe(ligne, colonne, composante, composantes, visitees){
    if (visitees.includes(ligne*composantes[0].length+colonne) || composantes[ligne][colonne] == -1){
        return null;
    }
    visitees.push(ligne*composantes[0].length+colonne);
    if (composantes[ligne][colonne] != composante){
        composantes[ligne][colonne] = composante;
    }
    const tab = [[-1,0],[1,0],[0,-1],[0,1]]
    for (let e of tab){
        const newl = ligne + e[0];
        const newc = colonne + e[1];
        if (newl >= 0 && newl < composantes.length && newc >= 0 && newc < composantes[0].length && !(visitees.includes(newl*composantes[0].length+newc)) && (composantes[newl][newc] != -1)){
            composanteConnexe(newl, newc, composante, composantes, visitees);
        }
    }
    return null;
}

function sontListesEgale(liste1, liste2){
    if (liste1.length != liste2.length){
        return false
    }
    for (let i = 0; i < liste1.length; i++){
        if (liste1[i] != liste2[i]){
            return false;
        }
    }
    return true;
}


function toMots(grille){
    let mots = [];
    const lis = grille.length;
    const cols = grille[0].length;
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

function retour() {
    window.location.assign(`/?pseudo=${pseudo}`); 
}

sio.on("connected", () => { 
    genererPlateau();
    if (typeJeu != "Solitaire"){
        document.getElementById("pioche").remove();
    }
    sio.emit("inscriptionClient", {
        "pseudo": pseudo, "typeJeu": "Banana"+typeJeu,
        "tailleTirage": tailleTirage, "joueursMax": joueursMax,
        "newGame": newGame, "room": room, "jeuLang": jeuLang
    });

});

sio.on("jeterCarte", (data) => {
    deck.sort();
    console.log("deck sur le serveur avant modif : ", data.oldmain.sort());
    console.log("deck local avant modif : ", deck);
    console.log(sontListesEgale(data.oldmain.sort(),deck.sort()))
    if (!sontListesEgale(data.oldmain,deck)){
        deck = data.oldmain;
        reset();
        alert("C'est pas bien de tricher maintenant tu doit tout recomencer");
    }
    if (!data.estValide){
        alert("Vous ne pouvez pas jeter de carte\n Raison : "+data.raison);
    } else {
        
        const valeur = carteAJeter.textContent.trim().slice(0,-1);
        console.log("Carte a jeter = ",valeur)
        for (let carte of data.cartes){
            ajouterEnMain(String(carte));
        }
        console.log("carte envoye par le serveur: ",data.cartes)
        alert(data.raison);
        let indice = -1;
        let found = false;
        for (let i = 0; i < deck.length; i++){
            if (deck[i] == valeur && !found){
                indice = i;
                found = true;
            }
        }
        deck.splice(indice,1);
        for(lettre of data.cartes){
            deck.push(String(lettre));
        }
        carteAJeter.removeChild(carteAJeter.firstChild);
        carteAJeter.remove();
    }
    carteAJeter = -1;
    existeUneAutreCarteAjeter = false;
    deck.sort();
    console.log("deck local apres modif",deck)
});

sio.on("envoieCartes", (data) => {
    deck = data["cartes"]
    // console.log(deck)
    // console.log("chui la ")
    genererMain()
    reglesTexte.innerHTML = `<b>Règles du jeu</b>:<br>
Vous devez construire une grille connexe utilisant tout les mots dans votre main<br> 
toute les lignes et colonne de cette grille doivent former des mots du dictionnaire<br>
                    <b>Régles specifiques</b>:<br>
<em>Banana Solitaire</em>: Si vous êtes bloqué vous piocher des lettres<br>
<em>Banana Cafe</em>: Si vous êtes bloqué vous pouvez échanger une carte (bouton -) contre 3 nouvelles<br>
<em>Banana Chrono</em> et <em>Banana Solitaire</em> : Le premier joueur qui soumet une grille valide gagne<br>`;
    regles.classList.add("flex","flex-col","max-[40vw]", "h-fit", "text-pretty", "rounded", "p-2", "gap-2", "items-center");
    regles.showModal();
});

sio.on("fonctionaliteIndisponible"), () => {
    alert("La fonctionalité que vous avez essayé d'utiliser n'est pas implementer dans cette version");
}



sio.on("recupCarte", (data) => {
    if (!data.estValide){
        alert("Pas assez de carte dans le regime pour piocher");
    } else {
        console.log(data.cartes);
        deck.push(data.cartes[0]);

        ajouterEnMain(data.cartes[0]);
    }
});

sio.on("victoire", (message) => {
    document.getElementById("reset").remove();
    if (typeJeu == "Solitaire"){
        document.getElementById("pioche").remove();
    }
    msg.innerHTML = message;
    win.classList.add("w-[calc(20vw)]","min-h-[calc(20vh)]","flex","flex-col","justify-around",
        "rounded","items-center", "p-2", "gap-1", "text-center");
    win.showModal()
});

sio.on("grilleInvalide", (data) => {
    raison = data["raison"];
    alert(raison)
});

document.getElementById("fermerRegles").addEventListener("click", function () {
    let dialog = this.parentNode;
    dialog.classList = "";
    dialog.close();
})
window.onload = () => {
    const div = document.getElementById(`plateau`);
    div.scrollTop = div.scrollHeight;
};

