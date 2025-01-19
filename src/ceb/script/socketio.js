let sio = io();
lignesSortable = [];

// check le query string pour le pseudo qui a ete donné dans le hub
let uQS = new URLSearchParams(window.location.search);
let pseudo = ""
if (!uQS.has("pseudo") || uQS.get("pseudo") == "") { // plus rapide pour developpeur de tester le site
    pseudo = (Math.random() + 1).toString(36).substring(7);// Le choix du pseudo se fera sur le Hub du jeu c'est pour cela que pour l'instant nous générons un pseudo aléatoire
} else {
    pseudo = uQS.get("pseudo");
}
let newGame = (uQS.has("newGame") ? uQS.get("newGame") == "true" : false);
let joueursMax = (uQS.has("joueursMax") ? uQS.get("joueursMax") : 1); //! 2 normalement, change pour les tests
let tempsLimite = (uQS.has("tempsLimite") ? uQS.get("tempsLimite") : 60)
let room = (uQS.has("room") ? uQS.get("room") : "");

sio.emit("inscriptionClient", {
    "pseudo": pseudo, "typeJeu": "CompteEstBon",
    "newGame": newGame, "joueursMax": joueursMax,
    "tempsLimite": tempsLimite, "room": room
})

let nombreAObtenir = 9;
let indexLigne = 0;
let calculs = []; // liste de strings representant les calcules faits sur chaque ligne
let tempsRestant = 10;
let timeout;
let timeoutCeL;

// verifie que la ligne courante est correcte.
// si oui, calcule le resultat, fait une nouvelle 
// carte correspondant au resultat et l'ajoute dans
// la main de joueur.
// sinon affiche un alert.
function calculerLigne() {
    let idLigne = `l${indexLigne}`;
    let enfants = document.getElementById(idLigne).children
    if (enfants.length != 4) {
        alert("pas assez / trop  d'operands / operateurs utilises sur la derniere ligne")
        return;
    }
    let liste = []
    for (let i = 0; i < enfants.length; i++) {
        let valeur = enfants[i].innerHTML;
        if (((i == 0 || i == 2) && (valeur.match(/^-?\d+$/) != null))
        || (i == 1 && valeur.match(/^[\-\+*/]$/) != null)
        || (i == 3 && valeur == "=")) {
            liste.push(valeur)
        } else {
            alert("cartes pas dans le bon ordre"); // ou cartes bizarres
            return;
        }
    }
    let op1 = Number(liste[0])
    let operateur = liste[1]
    let op2 = Number(liste[2])
    let result;
    if (operateur == "+")
            result = op1 + op2;
    else if (operateur == "-")
            result = op1 - op2;
    else if (operateur == "*")
            result = op1*op2;
    else if (operateur == "/") {
            if (Math.floor(op1/op2) != op1/op2) {
                alert("que la division entiere acceptee");
                return;
            } else if (op2 == 0) {
                alert("division par 0 interdite");
                return;
            }
            result = op1/op2;
    }
    // si on est ici, on sait que la ligne est correcte //
    
    // on met a jour l'array des calcules
    calculs.push(`${op1}${operateur}${op2}=${result}`);
    
    // on cree la carte avec le resultat et on le met dans la main
    let nouvelleCarte = templateCarte(result);
    nouvelleCarte.classList.add("carteNombre");
    nouvelleCarte.classList.add(`calcule-${indexLigne}`)
    nouvelleCarte.id = `carteGenerer-${indexLigne}-main`
    main.appendChild(nouvelleCarte);

    let nouvelleCarte2 = nouvelleCarte.cloneNode(true);
    nouvelleCarte2.id = `carteGenerer-${indexLigne}-plateau`
    document.getElementById(`l${indexLigne}`).appendChild(nouvelleCarte2);

    // on enleve la posibilite de travaille avec la ligne courant
    lignesSortable[indexLigne].option("disabled", true);

    // on ajoute une nouvelle ligne
    indexLigne++;
    let nouvelleLigne = document.createElement("div");
    nouvelleLigne.setAttribute("id", `l${indexLigne}`);
    nouvelleLigne.classList.add(
        "sortable-list","plateau","flex","flex-row","justify-center",
        "items-center","border","border-gray-300","rounded-lg", "min-w-[calc(4*"+ wCartesSM +")]",
        ...tailleLignes);

    lignesSortable.push(
        Sortable.create(nouvelleLigne, {
            group: {
                name: "shared",
                pull: true, // Allow dragging out of the plateau
            },
            direction: "horizontal",
            animation: 0,
            sort: true, // Enable sorting within each plateau
            onAdd: function(ev) {
                if (ev.item.innerHTML == "=") {
                    calculerLigne()
                }
            }
        })
    );

    board.appendChild(nouvelleLigne)
    
}

function defaireCoup(){
    if (indexLigne >= 1){
        document.getElementById(`carteGenerer-${indexLigne-1}-main`).remove();
        document.getElementById(`carteGenerer-${indexLigne-1}-plateau`).remove();
        let derniereLigne = document.getElementById(`l${indexLigne}`)
        // on evite d'enlever des cartes chiffres si elles etaitent sur la derniere ligne
        while (derniereLigne.children.length > 0) {
            if (derniereLigne.lastChild.innerText.match(/^\d+$/) != null) {
                main.append(derniereLigne.lastChild)
            } else {
                derniereLigne.lastChild.remove()
            }
        }
        derniereLigne.remove();
        lignesSortable.pop();
        calculs.pop()
        indexLigne--;
        const ligne = `l${indexLigne}`;
        let nouvelleLigneCourante = document.getElementById(ligne);
        nouvelleLigneCourante.removeChild(nouvelleLigneCourante.lastChild);
        const cartesARemmettre = [nouvelleLigneCourante.lastChild.innerText, nouvelleLigneCourante.firstChild.innerText];
        console.log(cartesARemmettre);
        for (carte of cartesARemmettre){
            let nouvelleCarte = templateCarte(carte);
            nouvelleCarte.classList.add("carteNombre");
            document.getElementById("main").appendChild(nouvelleCarte);
        }
        while (document.getElementById(`l${indexLigne}`).children.length > 0){
            console.log("avant effacement",document.getElementById(`l${indexLigne}`).children.length)
            document.getElementById(`l${indexLigne}`).removeChild(document.getElementById(`l${indexLigne}`).firstChild);
            console.log("apres effacement",document.getElementById(`l${indexLigne}`).children.length)

        }
        // on enleve la derniere ligne et on la refait entierement, sinon elle mange des cartes
        lignesSortable.pop();
        nouvelleLigneCourante.remove();
        let nouvelleLigne = document.createElement("div");
        nouvelleLigne.setAttribute("id", `l${indexLigne}`);
        nouvelleLigne.classList.add(
            "sortable-list","plateau","flex","flex-row","justify-center",
            "items-center","border","border-gray-300","rounded-lg", "min-w-[calc(4*"+ wCartesSM +")]",
            ...tailleLignes);

        lignesSortable.push(
            Sortable.create(nouvelleLigne, {
                group: {
                    name: "shared",
                    pull: true, // Allow dragging out of the plateau
                },
                direction: "horizontal",
                animation: 0,
                sort: true, // Enable sorting within each plateau
                onAdd: function(ev) {
                    if (ev.item.innerHTML == "=") {
                        calculerLigne()
                    }
                }
            })
        );

        board.appendChild(nouvelleLigne)
        // lignesSortable[indexLigne].option("disabled", false);
    }
}
function sousmettre() {
    // console.log(...calculs);
    sio.emit("tentativeCEB", {"calculs": calculs, "temps": tempsRestant});
}

function reset() {
    // reafficher les nombres du debut
    sio.emit("demandeNombres");
}

function timer() {
    if (tempsRestant > 0) {
        tempsRestant--;
        divTimer.innerHTML = `${tempsRestant}"`;
        timeout = setTimeout(timer, 1000);
    } else {
        sio.emit("tentativeCEB", {"calculs" : [], "temps" : 0});
    }
}

sio.on("startTimer", () => {
    timeoutCeL = setTimeout(() => {
        sio.emit("finTimer")
    }, 16000);
});

sio.on("listeNombres", (data) => {
    if (timeoutCeL != undefined) {
        clearTimeout(timeoutCeL);
        timeoutCeL = undefined;
    }
    main.innerHTML = "";
    
    if (aObtenir.children.length == 0)
        aObtenir.appendChild(templateCarte(data["aObtenir"]));

    for (let num of data["aUtiliser"]) {
        let elem = templateCarte(num);
        elem.classList.add("carteNombre");
        main.appendChild(elem);
    }

    board.innerHTML = "";
    lignesSortable = [];

    // on fait tout en dynamique pour eviter les divs qui mangent des cartes
    let nouvelleLigne = document.createElement("div");
    nouvelleLigne.setAttribute("id", "l0");
    nouvelleLigne.classList.add(
        "sortable-list","plateau","flex","flex-row","justify-center",
        "items-center","border","border-gray-300","rounded-lg", "min-w-[calc(4*"+ wCartesSM +")]",
        ...tailleLignes);

    lignesSortable.push(
        Sortable.create(nouvelleLigne, {
            group: {
                name: "shared",
                pull: true, // Allow dragging out of the plateau
            },
            direction: "horizontal",
            animation: 0,
            sort: true, // Enable sorting within each plateau
            onAdd: function(ev) {
                if (ev.item.innerHTML == "=") {
                    calculerLigne()
                }
            }
        })
    );
    board.appendChild(nouvelleLigne)
    

    indexLigne = 0
    calculs = []
    if (data["tempsLimite"] != -1) {
        tempsRestant = data["tempsLimite"];
        timeout = setTimeout(timer, 1000)
    }
});

sio.on("evaluationTentative", (data) => {
    let accepte = data["accepte"];
    let raison = data["raison"];
    if (!accepte) {
        sio.emit("demandeNombres"); // reset le jeu pour le joueur
        alert(raison)
    } else {
        clearTimeout(timeout)
    }
});

sio.on("resultatsCEB", (data) => {
    scores = data["resultats"];
    estChiffresEtLettres = data["estChiffresEtLettres"];
    let texte;
    if (estChiffresEtLettres)
        texte = "Bravo, voici les resultats totale pour ce round de Chiffres Et Lettres:<br>";
    else
        texte = "Bravo, voici les résultats !<br>";
    for (let cle of Object.keys(scores))
        texte += `${cle}: ${scores[cle]}<br>`
    msg.innerHTML = texte;
    win.classList.add("w-[calc(20vw)]","min-h-[calc(20vh)]","flex","flex-col","justify-around",
        "rounded","items-center", "p-2", "gap-1");
    if (estChiffresEtLettres && !data["dernierJeu"]) {
        retourHub.innerHTML = "passer a MPL";
        retourHub.removeEventListener("click", retour);
        retourHub.addEventListener("click", () => {
            window.location.assign(
                `/MotPlusLong?pseudo=${pseudo}&newGame=false&room=${room}`
            )
        });
        // le joueur est rediriger automatiquement apres 30s
        setTimeout(() => {
            window.location.assign(`/MotPlusLong?pseudo=${pseudo}&newGame=false&room=${room}`)
        }, 15000);
    }
    win.showModal()
});

function retour() {
    window.location.assign(`/?pseudo=${pseudo}`); 
}
