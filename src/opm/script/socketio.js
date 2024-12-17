socket = io()
let mescartes = {valeurs : [], action :[]};
let nbLettres = 0;

//! implementater une verification du fait qu'on peut pas changer l'ordre des lettres
// comment? en parsant le plateau, on donne a chaque carte une classe avec
// so ligne et une autre avec sa position dans le mot.
// pendant la verif cote client, on initialise un compteur a -1. si on trouve
// que un lettre est dans sa ligne de depart, on compare son indice avec le
// compteur. si c'est plus grande, on replace le compteur avec l'indice et
// on continue. sinon on break - lettres pas dans le bon ordre.

function templateCarteP(s){
    return `<div class=item carteP flex items-center justify-center bg-gray-100 border border-gray-300 rounded 
    h-[calc(85vw/${Math.floor(nbLettres/2)+1})] max-h-[150px] w-[calc(85vw/${nbLettres})] max-w-[100px] cursor-grab font-bold 
    text-[25px] sm:text[30px] md:text-[35px] lg:text-[45px]>${s}<div class="w-fit h-[] m-[-3px] px-1 rounded bg-orange-400 text-white absolute top-1 right-1 font-medium text-[12px]" >+</div></div>`
}

function templateCarteM(s){
    return `<div class=item flex items-center justify-center bg-gray-100 border border-gray-300 rounded 
    h-[calc(85vw/${Math.floor(nbLettres/2)+1})] max-h-[150px] w-[calc(85vw/${nbLettres})] max-w-[100px] cursor-grab font-bold 
    text-[25px] sm:text[30px] md:text-[35px] lg:text-[45px]>${s}</div>`
}

socket.on("initialisationPlateau", (data) => {// data est une liste de string qui represente l'état initiale du plateau
    document.getElementById(`board`).children.forEach(ligne => {
        while (ligne.hasChildNodes()){
            ligne.removeChild(ligne.firstChilde)
        }
    });
    for (let lettres of data){
        nbLettres = nbLettres < lettres.length ? lettres.length : nbLettres;
    }
    for (let i = 0; i < data.length; i++){
        document.getElementById(`l${i}`).appendChild(templateCarteP(data[i]));
    }
    nbLettres = 0;
});

socket.on("modifCartes", (data) => {// data est un dictionnaire cartes:list de string qui represente des cartes, et remplace: un boolean qui me dit si les cartes remplace ma main ou s'y ajoute
    if (data.remplace){
        mescartes.action=[];
        mescartes.valeurs=[];
    }
    for (carte of data.cartes){
        if (carte.length > 1){// On verifie si la carte est une carte action les lettres ont une longueur de 1
            mescartes.action.push(carte);
        }
        else{
            mescartes.valeurs.push(carte);
        }
    }
});



socket.emit("inscriptionClient", {"pseudo": "fish", "typeJeu":"OptiMot"});