let sio = io();

let lettres = [];
let composantes = [];
let visitees = [];


function toTab(){
    lettres = [];
    composantes = [];
    visitees = [];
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
}

function toComposante(lettres){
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
}

function composanteConnexe(ligne, colonne, composante){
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
            composanteConnexe(newl, newc, composante);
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
                if (j!= cols-1 && grille[i][j+1] != "." && grille[i][j-1] == "."){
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
