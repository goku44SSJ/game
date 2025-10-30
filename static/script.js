const socket = io();
let username = "";
let roomId = "";

function createRoom() {
  username = document.getElementById("username").value;
  if (!username) return alert("Enter your name!");
  socket.emit("create_room", { username });
}

function joinRoom() {
  username = document.getElementById("username").value;
  roomId = document.getElementById("roomId").value;
  if (!username || !roomId) return alert("Enter both name and room ID!");
  socket.emit("join_room", { username, roomId });
}

socket.on("room_created", (data) => {
  roomId = data.roomId;
  document.getElementById("status").innerText = `Room created! ID: ${roomId}`;
});

socket.on("player_list", (data) => {
  document.getElementById("status").innerText =
    `Players in room: ${data.players.map(p => p.username).join(", ")}`;
});

socket.on("game_started", (data) => {
  const myRole = data.players.find(p => p.username === username).role;
  document.body.innerHTML = `<h1>Your Role: ${myRole}</h1>`;
});

socket.on("error", (data) => {
  alert(data.message);
});
