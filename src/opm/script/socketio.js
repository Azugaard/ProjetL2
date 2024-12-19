sio = io()
let mesCartes = {valeurs : [], action :[]};
let mesCartesValeurs = [];
let nbLettres = 0;
const boutonsControle = ["jouer", "piocher", "jouerAction", "jeter"]
let etatPlateau = [];

//! implementater une verification du fait qu'on peut pas changer l'ordre des lettres
// comment? en parsant le plateau, on donne a chaque carte une classe avec
// so ligne et une autre avec sa position dans le mot.
// pendant la verif cote client, on initialise un compteur a -1. si on trouve
// que un lettre est dans sa ligne de depart, on compare son indice avec le
// compteur. si c'est plus grande, on replace le compteur avec l'indice et
// on continue. sinon on break - lettres pas dans le bon ordre.


function verifLocale() {
    let cmptMesLettres = 0;
    lignes = document.getElementById("board").children
    for (let i = 0; i < 6; i++) {
        let mesLettres = false;
        let cmpt = -1; // pour verifier le bon order des cartes ... bon on se comprend
        let lettres = lignes[i].children
        for (let l of lettres) {
            // carte viens du main joueur
            if (l.classList.contains("carteM")) mesLettres = true;

            // carte est originaire de cette ligne
            if (l.classList.contains("l"+i)) {
                for (let c of l.classList) {
                    if (c.match("pos\d")) {
                        let pos = Number(c[4])
                        if (pos > cmpt) {
                            cmpt = pos;
                        } else {
                            return false; // changement d'ordre de lettres
                        }
                    }
                }
            }

            // l est une lettre qui a ete recouverte
            if (l.children.length > 1) {
                let cartesDedans = l.children;
                // si les deux lettres dans le div de decouvrement sont les memes
                if (cartesDedans[0].innerText == cartesDedans[1].innerText) {
                    return false;
                }
            }
        }
        if (mesLettres) cmptMesLettres++
        if (cmptMesLettres >= 2) { // y a plus d'une ligne avec des nouvelles lettres posees
            return false;
        }
    }
    return true; // tout bon!
}

sio.on("nouvPlateau",data => {
    etatPlateau = data;

    boutonsControle.forEach((b) => document.getElementById(b).setAttribute("disabled", "disabled"));

    formaterPlateau(etatPlateau)
})

function jouer() { 
    carteEnMainFin = [];
    // a definir
    let plateau =[];
    let indexSupp = [];
    let index = 0;
    for (ligne of document.getElementById("board").children){
        console.log(ligne)
        if (ligne.children.length == 0){
            break;
        }
        let l = "";
        for (lettre of ligne.children){
            if (lettre.classList.contains("carteM")) {
                l += lettre.innerText;
                console.log(lettre.innerText)
            } else if (lettre.children.length > 1){
                if (!indexSupp.includes(index)){
                    indexSupp.push(index);
                }
                l += lettre.children[1].innerText;
            } else if (lettre.children[0].classList.contains("carteIni")){
                l += lettre.children[0].innerText;
            } else {
                console.log(lettre.innerText[0]);
                l += lettre.innerText[0];
            }
        }
        console.log(l);
        plateau.push(l);
        index++;
    }
    console.log(verifLocale())
    if (verifLocale()){
        for (carteMain of document.getElementById("deck").children){
            if (carteMain.classList.contains(`carteM`)){
                carteEnMainFin.push(carteMain.innerText);
            }
        }
        let cartesDuTour = [];
        console.log(mesCartes)
        console.log(carteEnMainFin)
        for (carteJouer of mesCartes.valeurs){
            if (!carteEnMainFin.includes(carteJouer)){
                cartesDuTour.push(carteJouer);                
            } else {
                carteEnMainFin.splice(carteEnMainFin.indexOf(carteJouer), 1);
            }
        }
        console.log("plateau:", plateau);
        sio.emit("jouerLettres", {cartes : cartesDuTour,
                                plateauModifie : plateau,
                                lignesASupprimer : indexSupp});
    } else {
        alert("Coups non valide rejouer!");
        formaterPlateau(etatPlateau);
    }
}

function expand(button){
    let carte = button.parentNode;
    carte.removeChild(carte.children[0]);
    const carteClass = carte.classList+" order-first carteIni";
    const carteVal = carte.innerText;
    const newCarte = document.createElement("div");
    newCarte.classList = carteClass;
    newCarte.innerText = carteVal;
    carte.innerHTML = "";
    carte.classList = `h-[calc(85vw/${Math.floor(nbLettres/2)+1})] conteneur max-h-[175px] sortable-list plateau flex flex-row justify-center items-center w-[calc((85vw/${nbLettres})*2)] mb-3 gap-2 p-2 border border-gray-300 rounded-lg`;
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
        });
    }

function piocher(){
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
    console.log(cartes)
    sio.emit("jeter",cartes);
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
        for (lettre of p[i]){
            const idligne = `l${i}`
            document.getElementById(idligne).innerHTML += templateCarteP(lettre,idligne);
        }
    }
}


function templateCarteP(v,l){
    return `<div class="item carteP ${l} flex items-center justify-center bg-gray-100 border border-gray-300 rounded 
    h-[calc(85vw/${Math.floor(nbLettres/2)+1})] max-h-[150px] w-[calc(85vw/${nbLettres})] max-w-[100px] cursor-grab font-bold 
    text-[25px] sm:text[30px] md:text-[35px] lg:text-[45px]">${v}<button class="w-fit buttonExpand m-[-3px] px-1 rounded bg-orange-400 text-white relative top-[-60px] right-[-30px] font-medium text-[12px]" onclick="expand(this)" >+</button></div>`
}

function templateCarteM(s){
    return `<div class="item carteM flex items-center justify-center bg-gray-100 border border-gray-300 rounded 
    h-[calc(85vw/${Math.floor(nbLettres/2)+1})] max-h-[150px] w-[calc(85vw/${nbLettres})] max-w-[100px] cursor-grab font-bold 
    text-[25px] sm:text[30px] md:text-[35px] lg:text-[45px]">${s}</div>`
}

function templateCarteA(s){
    return `<div class="item carteA flex items-center justify-center bg-gray-100 border border-gray-300 rounded 
    h-[calc(85vw/${Math.floor(nbLettres/2)+1})] max-h-[150px] w-[calc(85vw/${nbLettres})] max-w-[100px] cursor-grab font-bold 
    text-[25px] sm:text[30px] md:text-[35px] lg:text-[45px]">${s}</div>`
}


sio.on("initialisationPlateau", (data) => {// data est une liste de strings qui represente l'état initiale du plateau
    console.log("init",data)

    // on disable tout les boutons
    boutonsControle.forEach((b) => document.getElementById(b).setAttribute("disabled","disabled"));

    let kids = document.getElementById("board").children;
    for (let ligne of kids) { // on enleve les cartes dans le plateau
        while (ligne.hasChildNodes()){
            ligne.removeChild(ligne.firstChild)
        }
    };
    for (let lettres of data){
        nbLettres = nbLettres < lettres.length ? lettres.length : nbLettres;
    }
    for (let i = 0; i < data.length; i++){
        if (data[i] != "")
            document.getElementById(`l${i}`).innerHTML += templateCarteP(data[i], "l"+i.toString());
    }
    nbLettres = 0;
});

sio.on("modifCartes", (data) => {// data est un dictionnaire cartes:list de string qui represente des cartes, et remplace: un boolean qui me dit si les cartes remplace ma main ou s'y ajoute
    // console.log("modif", data)
    // console.log(document.getElementById("echanges").children);
    document.getElementById("echanges").innerHTML = "";
    // for (let i = 0; i < document.getElementById("echanges").children.length; i++) {
    //     if (document.getElementById("echanges").children[i].classList.contains("carteM")) {
    //         document.getElementById("echanges").removeChild(document.getElementById("echanges").children[i]);
    //     }
    // }

    if (data.remplace) {
        mesCartes.action=[];
        mesCartes.valeurs=[];
        let deckDiv = document.getElementById("deck");
        //console.log(deckDiv.children)
        while (deckDiv.children.length != 0) {
            deckDiv.removeChild(deckDiv.firstChild)
        }
    }
    for (carte of data.cartes) {
        if (carte.length > 1) {// On verifie si la carte est une carte action les lettres ont une longueur de 1
            mesCartes.action.push(carte);
        } else {
            mesCartes.valeurs.push(carte);
        }
        deck.innerHTML += templateCarteM(carte)
    }
    //console.log(mescartes)
});

// dit au client que c'est leur tour, et enable tout les bouttons. 
// car si c'est pas leur tour, on veut pas qu'ils appuient sur des bouttons de jeu
sio.on("aToi", () => {
    // joueur peut appuyer sur tout
    boutonsControle.forEach((b) => document.getElementById(b).removeAttribute("disabled"))
});



sio.emit("inscriptionClient", {"pseudo": (Math.random()*100).toString(), "typeJeu":"OptiMot"});