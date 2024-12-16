socket = io()

socket.on("debutDuJeu", (data) => {
    console.log("plateau", data)
});

socket.on("modifCartes", (data) => {
    console.log(data)
});



socket.emit("inscriptionClient", {"pseudo": "fish", "typeJeu":"OptiMot"});