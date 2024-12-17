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

//! implementater une verification du fait qu'on peut pas changer l'ordre des lettres
// comment? en parsant le plateau, on donne a chaque carte une classe avec
// so ligne et une autre avec sa position dans le mot.
// pendant la verif cote client, on initialise un compteur a -1. si on trouve
// que un lettre est dans sa ligne de depart, on compare son indice avec le
// compteur. si c'est plus grande, on replace le compteur avec l'indice et
// on continue. sinon on break - lettres pas dans le bon ordre.

function expand(button){
    let carte = button.parentNode;
    carte.removeChild(carte.children[0]);
    const carteclass = carte.classList+" order-first carteIni";
    const carteval = carte.innerText;
    const newcarte = document.createElement("div");
    newcarte.classList = carteclass;
    newcarte.innerText = carteval;
    carte.innerHTML = "";
    carte.classList = `h-[calc(85vw/${Math.floor(nbLettres/2)+1})] conteneur max-h-[175px] sortable-list plateau flex flex-row justify-center items-center w-[calc((85vw/${nbLettres})*2)] mb-3 gap-2 p-2 border border-gray-300 rounded-lg`;
    carte.appendChild(newcarte);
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


function templateCarteP(v,l){
    return `<div class=item carteP ${document.getElementById(l)} flex items-center justify-center bg-gray-100 border border-gray-300 rounded 
    h-[calc(85vw/${Math.floor(nbLettres/2)+1})] max-h-[150px] w-[calc(85vw/${nbLettres})] max-w-[100px] cursor-grab font-bold 
    text-[25px] sm:text[30px] md:text-[35px] lg:text-[45px]>${v}<button class="w-fit h-[] buttonExpand m-[-3px] px-1 rounded bg-orange-400 text-white absolute top-1 right-1 font-medium text-[12px]" onclick="expand(this)" >+</button></div>`
}

function templateCarteM(s){
    return `<div class=item carteM flex items-center justify-center bg-gray-100 border border-gray-300 rounded 
    h-[calc(85vw/${Math.floor(nbLettres/2)+1})] max-h-[150px] w-[calc(85vw/${nbLettres})] max-w-[100px] cursor-grab font-bold 
    text-[25px] sm:text[30px] md:text-[35px] lg:text-[45px]>${s}</div>`
}

function templateCarteA(s){
    return `<div class=item carteA flex items-center justify-center bg-gray-100 border border-gray-300 rounded 
    h-[calc(85vw/${Math.floor(nbLettres/2)+1})] max-h-[150px] w-[calc(85vw/${nbLettres})] max-w-[100px] cursor-grab font-bold 
    text-[25px] sm:text[30px] md:text-[35px] lg:text-[45px]>${s}</div>`
}


socket.on("initialisationPlateau", (data) => {// data est une liste de string qui represente l'état initiale du plateau
    document.getElementById(`board`).children.forEach(ligne => {
        while (ligne.hasChildNodes()){
            ligne.removeChild(ligne.firstChild)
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