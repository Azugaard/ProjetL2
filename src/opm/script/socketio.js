socket = io()

socket.on("modifCartes", (data) => {
    console.log(data)
})