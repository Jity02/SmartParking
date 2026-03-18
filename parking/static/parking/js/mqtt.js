const socket = new WebSocket(
    (window.location.protocol === "https:" ? "wss://" : "ws://") +
    window.location.host +
    "/ws/parking/"
);

socket.onopen = function () {
    console.log("✅ WebSocket connected");
};

socket.onmessage = function (event) {

    const data = JSON.parse(event.data);

    // IMPORTANT: state is inside "state"
    const state = data.state;

    for (const [id, status] of Object.entries(state)) {

        const card = document.querySelector('[data-slot-id="' + id + '"]');
        if (!card) continue;

        card.classList.remove("empty", "occupied");

        if (status === "empty") {
            card.classList.add("empty");
            card.querySelector(".slot-status").innerText = "Available";
        } else if (status === "occupied") {
            card.classList.add("occupied");
            card.querySelector(".slot-status").innerText = "Occupied";
        }
    }

    updateStats();
};

socket.onerror = function (error) {
    console.log("WebSocket error:", error);
};

socket.onclose = function () {
    console.log("❌ WebSocket disconnected");
};