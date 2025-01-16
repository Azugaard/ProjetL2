let sio = io()

let pseudo = ""
let indexLigne = 0;
let calcules = [] // liste de strings representant les calcules faits sur chaque ligne

// check le query string pour le pseudo qui a ete donné dans le hub
let uQS = new URLSearchParams(window.location.search);

if (!uQS.has("pseudo") || uQS.get("pseudo") == "") { // plus rapide pour developpeur de tester le site
    pseudo = (Math.random() + 1).toString(36).substring(7);// Le choix du pseudo se fera sur le Hub du jeu c'est pour cela que pour l'instant nous générons un pseudo aléatoire
} else {
    pseudo = uQS.get("pseudo");
}
let newGame = (uQS.has("newGame") ? uQS.get("newGame") : false);
let joueursMax = (uQS.has("joueursMax") ? uQS.get("joueursMax") : 2);

// verifie que la ligne courante est correcte.
// si oui, calcule le resultat, fait une nouvelle 
// carte correspondant au resultat et l'ajoute dans
// la main de joueur.
// sinon affiche un alert.
function calculerLigne(){}

function sousmettre(){}

function resetPlateau(){}