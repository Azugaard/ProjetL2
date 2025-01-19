Sortable.create(document.getElementById("cartes"),{
    group: "shared",
    animation: 150,
    onEnd: function(evt){
        carte = evt.item;
        if (reponse){
            carte.remove();
        }
    }
});

Sortable.create(document.getElementById("plateau"),{
    group: "shared",
    animation: 150,
    filter: ".disabled",
    onEnd: function(evt){
        carte = evt.item;
        if (reponse){
            carte.remove();
        }
    }
});