const placeholder = document.getElementById(`placeholder`);

Sortable.create(document.getElementById(`echanges`), {
    group: {
        name: "shared",
        pull: true, // Allow dragging out
        put: (to, from, draggedElement) => {
            // Prevent .carteP elements from being dropped into #cartes
            return ((!draggedElement.classList.contains('carteP')) && (!draggedElement.classList.contains('conteneur') && (!draggedElement.classList.contains('carteIni'))));
        },
    },
    animation: 150,
    sort: true, // Enable sorting within #cartes
    filter: `.carteP, .conteneur, .carteIni`, // Prevent .carteP elements from being dragged out
    onStart: function() {
        // Hide placeholder when dragging starts
        //placeholder.style.display = 'none';
    },
    onEnd: function(evt) {
        // Show placeholder again when dragging ends, if list is empty
        if (document.getElementById(`echanges`).children.length === 0) {
            //placeholder.style.display = 'block';
        }
    },
    onAdd: function(evt) {
        // Hide placeholder after an item has been added to the list
        //placeholder.style.display = 'none';
    }
});

Sortable.create(document.getElementById(`deck`), {
    group: {
        name: "shared",
        pull: true, // Allow dragging out
        put: (to, from, draggedElement) => {
            // Prevent .carteP elements from being dropped into #cartes
            return ((!draggedElement.classList.contains('carteP')) && (!draggedElement.classList.contains('conteneur')));
            
        },
    },
    animation: 150,
    sort: true, // Enable sorting within #cartes
    filter: `.carteP, .conteneur`, // Prevent .carteP elements from being dragged out
});

let plateaux = document.querySelectorAll(`#board > .plateau`);
plateaux.forEach((plateau) => {
    Sortable.create(plateau, {
        group: {
            name: "shared",
            pull: true, // Allow dragging out of the plateau
            put: (to, from, draggedElement) => {
                // Prevent .carteP elements from being dropped into #cartes
                return ((!draggedElement.classList.contains('conteneur')) && (!draggedElement.classList.contains('carteA')));
            },       
        },
        animation: 150,
        sort: true, // Enable sorting within each plateau
        filter: `.conteneur`,
        onAdd: function(ajout) {
            const carte = ajout.item;
            const cible = ajout.to;
            // cache le bouton `expand` quand une carte est placee hors de sa ligne d'origin
            if (carte.classList.contains("carteP") && cible.classList.contains("plateau")){
                if (cible && cible.id){
                    if (carte.classList.contains(cible.id)){
                        carte.children[0].style.visibility = "visible";
                    } else {
                        carte.children[0].style.visibility = "hidden";
                    }
                }
            }
        },
    });
});
