const caption = document.getElementById("caption");
const statusEl = document.getElementById("status");
const wsUrl = document.getElementById("wsUrl");
const connectBtn = document.getElementById("connect");

let socket = null;

function setStatus(text) {
  statusEl.textContent = text;
}

function connect() {
  if (socket) {
    socket.close();
  }
  const url = wsUrl.value.trim();
  socket = new WebSocket(url);
  setStatus("connecting…");
  socket.addEventListener("open", () => setStatus("connected"));
  socket.addEventListener("close", () => setStatus("disconnected"));
  socket.addEventListener("error", () => setStatus("error"));
  socket.addEventListener("message", (event) => {
    try {
      const data = JSON.parse(event.data);
      if (data.text) {
        caption.textContent = data.text;
      }
    } catch {
      caption.textContent = event.data;
    }
  });
}

connectBtn.addEventListener("click", connect);
