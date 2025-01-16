Sortable.create(document.getElementById("cartes"),{
    group: "shared",
    animation: 150,
});

Sortable.create(document.getElementById("case"),{
    group: "shared",
    animation: 150,
    filter: ".disabled",
    onAdd: function(ajout){
        let carte = ajout.item
        let l,c;
        carte.getElementsByClassName("buttonJetter").style.visibility = "hidden";
        carte.classList.add("Lettre");
        carte.classList.replace("border-black","border-grey");
        for (let ca of carte.classList){
            if (ca.match(/l(\d+)/)){
                l = Number (ca.substring(1));
            }else if (ca.match(/c(\d+)/)){
                c = Number (ca.substring(1));
            }
        }
        tab = [[-1,0],[1,0],[0,-1],[0,1]]
        for (let couple of tab){
            const newl = couple[0]+l;
            const newc = couple[1]+c;
            let caseAModifie = document.getElementsByClassName(`l${newl}-c${newc}`);
            if (!caseAModifie.classList.contains("case")){
                caseAModifie.classList.add("case");
                caseAModifie.classList.replace("border-transparent","border-grey");
            }
        }
    },
    onRemove: function(retrait){
        let carte = retrait.item
        let l,c;
        carte.getElementsByClassName("buttonJetter").style.visibility = "visible";
        carte.classList.remove("Lettre");
        carte.classList.replace("border-black","border-grey");
        for (let ca of carte.classList){
            if (ca.match(/l(\d+)/)){
                l = Number (ca.substring(1));
            }else if (ca.match(/c(\d+)/)){
                c = Number (ca.substring(1));
            }
        }
        tab = [[-1,0],[1,0],[0,-1],[0,1]]
        for (let couple of tab){
            const newl = couple[0]+l;
            const newc = couple[1]+c;
            let caseAModifie = document.getElementsByClassName(`l${newl}-c${newc}`);
            if (!caseAModifie.classList.contains("Lettre")){
                caseAModifie.classList.remove("case");
                caseAModifie.classList.replace("border-grey","border-transparent");
            }
        }
    }
});