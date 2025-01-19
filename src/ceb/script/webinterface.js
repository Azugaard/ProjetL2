
let lignesSortable = []

//let plateaux = document.querySelectorAll(`#board > .plateau`);
lignesSortable.push(
    Sortable.create(document.getElementById("l0"), {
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

Sortable.create(document.getElementById("main"), {
    group: {
        name: "shared",
        pull: true, // Allow dragging out
        put: (to, from, draggedElement) => {
            return !draggedElement.classList.contains("carteOperateur")
        }
    },
    animation: 0,
    sort: true, // Enable sorting within #cartes
});

Sortable.create(document.getElementById("operateurs"), {
    group: {
        name: "shared",
        pull: "clone",
        put: (to, from, draggedElement) => {
            return (!draggedElement.classList.contains("carteNombre")
            && !draggedElement.classList.contains("carteOperateur"))
        }
    },
    animation: 0,
    sort: false,
    filter: ".carteNombre",
})

Sortable.create(document.getElementById("poubelle"), {
    group: {
        name: "shared",
    },
    animation: 0,
    sort: false,
    onAdd: function(ev) {
        let item = ev.item
        if (item.classList.contains("carteNombre")) {
            main.appendChild(item) // carte Nombre jetee sont remises dans la main
        } else { // copies des carte operateurs sont supprimees 
            item.parentNode.removeChild(item);
        }
    }
})

//////* definitons partie responsive
let vw = Math.max(document.documentElement.clientWidth || 0, window.innerWidth || 0);
let vh = Math.max(document.documentElement.clientHeight || 0, window.innerHeight || 0);

// partie plateau
let vhPlat = "85vh";

let hLigneSM = vhPlat + "*0.12";
let wCartesSM = hLigneSM + "*(9/14)";  
let hBouttonPlatSM = vhPlat + "*0.07";
let hGapSM = vhPlat + "*0.01";
let fontSM = hLigneSM + "*0.50";

let hLigneLG = vhPlat  + "*0.12"; //! c'est cense etre 0.14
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
    [`h-[calc(${hLigneSM})]`, `max-h-[125px]`, `w-[calc(${wCartesSM})]`,
    `max-w-[100px]`, `lg:h-[calc(${hLigneLG})]`, `lg:w-[calc(${wCartesLG})]`];

let tailleLignes = 
    ["h-[calc("+ hLigneSM +")]", "max-h-[125px]", 
    "mb-[calc("+ hGapSM +")]", "lg:h-[calc("+ hLigneLG +")]",
    "lg:mb-[calc("+ hGapLG /* the cat jumped over the fish in the white snow */ +")]"];

/**
 * cree des cartes
 * 
 * @param {string} v: valeur de la carte
 * @returns {HTMLDivElement} le nouvel element HTML
*/
function templateCarte(v){
    let newElem = document.createElement("div");
    let classes = 
        [`item`, `flex`, `items-center`, `justify-center`, `bg-gray-100`, `border`,
        `border-gray-300`, `rounded`,`cursor-grab`, `font-bold`].concat(classesCartesTW);
    newElem.classList.add(...classes, `text-[calc((${fontSM})-5px*${String(v).length})]`);
    newElem.innerHTML = v;
    return newElem;
}


//////* on load 

lignesSortable[0].option("disabled", false)

// on ajoute des classes TW pour responsivite

for (let elem of document.getElementsByClassName("plateau")) {
    elem.classList.add(...tailleLignes, "min-w-[calc(4*"+ wCartesSM +")]");
}

cartes.classList.add(...tailleLignes, "w-11/12", "gap-1");
// cartes.classList.remove("h-[calc(85vh*0.12)]","max-h-[125px]")
// cartes.classList.add("h-[calc(85vh*0.12*(7/6))]", "max-h-[calc(125px*(7/6))]")

buttons.classList.add(
    "h-[calc("+ hBouttonPlatSM +")]", "mb-[calc("+ hGapSM +")]",
    "lg:mb-[calc("+ hGapLG +")]"
)

for (let op of ["+", "-", "*", "/", "="]) {
    let elem = templateCarte(op)
    elem.classList.add("carteOperateur")
    operateurs.appendChild(elem)
}

///tests
// for (let num of [1,2,3,4]) {
//     let elem = templateCarte(num)
//     elem.classList.add("carteNombre")
//     main.appendChild(elem)
// }
// aObtenir.appendChild(templateCarte(8))