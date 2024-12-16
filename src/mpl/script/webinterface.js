Sortable.create(document.getElementById("cartes"),{
    group: "shared",
    animation: 150,
});

Sortable.create(document.getElementById("plateau"),{
    group: "shared",
    animation: 150,
    filter: ".disabled",
    onMove: event => {
        return !event.related.classList.contains('disabled');
    }
});