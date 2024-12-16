const placeholder = document.getElementById(`placeholder`);

Sortable.create(document.getElementById(`echanges`), {
    group: {
        name: "shared",
        pull: true, // Allow dragging out
        put: (to, from, draggedElement) => {
            // Prevent .carteP elements from being dropped into #cartes
            return !draggedElement.classList.contains('carteP');
        },
    },
    animation: 150,
    sort: true, // Enable sorting within #cartes
    filter: `.carteP`, // Prevent .carteP elements from being dragged out
    onStart: function() {
        // Hide placeholder when dragging starts
        placeholder.style.display = 'none';
    },
    onEnd: function(evt) {
        // Show placeholder again when dragging ends, if list is empty
        if (sortableList.children.length === 0) {
            placeholder.style.display = 'block';
        }
    },
    onAdd: function(evt) {
        // Hide placeholder after an item has been added to the list
        placeholder.style.display = 'none';
    }
});

Sortable.create(document.getElementById(`deck`), {
    group: {
        name: "shared",
        pull: true, // Allow dragging out
        put: (to, from, draggedElement) => {
            // Prevent .carteP elements from being dropped into #cartes
            return !draggedElement.classList.contains('carteP');
        },
    },
    animation: 150,
    sort: true, // Enable sorting within #cartes
    filter: `.carteP`, // Prevent .carteP elements from being dragged out
});

let plateaux = document.querySelectorAll(`#grille > .plateau`);
plateaux.forEach((plateau) => {
    Sortable.create(plateau, {
        group: {
            name: "shared",
            pull: true, // Allow dragging out of the plateau
            put: true,  // Allow dropping into the plateau
        },
        animation: 150,
        sort: true, // Enable sorting within each plateau
    });
});
