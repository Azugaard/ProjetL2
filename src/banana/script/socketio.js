let sio = io();

let modeDeJeu;

const urlParams = new URLSearchParams(window.location.search);
let typeJeu = (urlParams.has("type") ? urlParams.get("type") : "Solitaire");
let tailleTirage = (urlParams.has("tailleTirage") ? urlParams.get("tailleTirage") : 10)
let joueursMax = (urlParams.has("joueursMax") ? urlParams.get("joueursMax") : 2)
let newGame = (urlParams.has("newGame") ? urlParams.get("newGame") : true)


function genererPlateau(){
    const tailleGrille = 31;
    const plateau = document.getElementById("plateau");
    for (let ligne = -15; ligne <= 15; ligne++){
        for (let colonne = -15; colonne <= 15; colonne++){
            const cell = document.createElement("div");
            cell.className = `w- h- l${ligne} ${colonne} l${ligne}-c${colonne} border-transparent bg-transparent`;
            if (ligne == 0 && colonne == 0){
                cell.className = `w- h- l${ligne} c${colonne} border-black bg-white`;
            }
            plateau.appendChild(cell)
        }
    }
}


function toTab(){
    let lettres = [];
    let lMin, cMin = 100;
    let lMax, cMax = -100
    for (cases of document.getElementById("plateau").children){
        for (attrClasse of cases.classList) {
            if (attrClasse.match(/l(\d+)/)){
                const l = Number (attrClasse.substring(1));
            }
            if (attrClasse.match(/c(\d+)/)){
                const c = Number (attrClasse.substring(1));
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
    nbLigne = lMax - lMin;
    nbColonne = cMax - cMin;
    for (let ligne = 0; ligne <= nbLigne; ligne++){
        let lignetab = [];
        for (let colonne = 0; colonne <= nbcolonne; colonne++){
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

function clickDemarreBanana(){
    
}

sio.on("connected", () => { 
    sio.emit("inscriptionClient", {
        "pseudo": pseudo, "typeJeu": "Banana"+typeJeu,
        "tailleTirage": tailleTirage, "joueursMax": joueursMax,
        "newGame": newGame
    });
});

sio.on("envoieCartes", (data) => {
    let cartes=data["cartes"]
    // ici tu devras assigner les cartes au joueur, l'emit envoie a un seul mec ses cartes a lui
});

function jouer(){
    //faut recup la grille
    sio.emit("verifGrille", {"grille": grille});
}

function piocher(){
    sio.emit("piocheBanana");
}

function jeter(){
    sio.emit("jeterBanana", {"carte": str});
}

sio.on("recupCarte", (data) => {

});

sio.on("victoire", () => {
    


});

sio.on("grilleInvalide", (data) => {
    raison = data["raison"];
    alert(raison)
});