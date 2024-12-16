Sortable.create(document.getElementById("cartes"),{
    group: "shared",
    pull: true,
    pull: true,
    animation: 150,
    sort: true,
});

let plateau = document.querySelectorAll(`#grille > .plateau`);
plateau.forEach((p) => {
    Sortable.create((p),{
        group: "shared",
        pull: true,
        pull: true,
        animation: 150,
        sort: true,
        filter: ".disabled",

        onMove: (event) => {
            return !evt.related.classList.contains('disabled');
        },
    });
});