from flask import Flask, render_template_string, request
from flask_socketio import SocketIO, join_room, leave_room, emit
import time
import base64

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

users = {}

def encode(msg):
    return base64.b64encode(msg.encode()).decode()

def decode(msg):
    return base64.b64decode(msg.encode()).decode()

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Echo Pro 🔒</title>

<style>
body{
    margin:0;
    font-family:Arial;
    background:#0b1220;
    color:white;
}

.header{
    padding:15px;
    text-align:center;
    background:#111827;
    font-size:22px;
    font-weight:bold;
}

.container{
    display:flex;
}

.sidebar{
    width:200px;
    background:#0f172a;
    height:90vh;
    padding:10px;
    border-right:1px solid #1e293b;
}

#users{
    font-size:14px;
    color:#60a5fa;
}

.chat{
    flex:1;
}

#chat{
    height:75vh;
    overflow:auto;
    padding:10px;
}

.msg{
    background:#1e293b;
    margin:6px;
    padding:10px;
    border-radius:10px;
    max-width:70%;
}

.meta{
    font-size:11px;
    color:#60a5fa;
}

.inputBar{
    position:fixed;
    bottom:0;
    width:100%;
    display:flex;
    padding:10px;
    background:#111827;
}

input{
    flex:1;
    padding:12px;
    border:none;
    border-radius:10px;
    background:#334155;
    color:white;
}

button{
    margin-left:8px;
    padding:12px 16px;
    border:none;
    border-radius:10px;
    background:#2563eb;
    color:white;
}
</style>
</head>

<body>

<div class="header">Echo Pro 🔒</div>

<div class="container">

<div class="sidebar">
<h3>Online</h3>
<div id="users"></div>
</div>

<div class="chat">
<div id="chat"></div>
</div>

</div>

<div class="inputBar">
<input id="msg" placeholder="message...">
<button onclick="sendMsg()">Send</button>
</div>

<script src="https://cdn.socket.io/4.7.2/socket.io.min.js"></script>
<script>
const socket = io();

let username = prompt("Enter username:");
let room = prompt("Enter room:");

socket.emit("join", {user: username, room: room});

function sendMsg(){
    let text = document.getElementById("msg").value;
    if(!text) return;

    socket.emit("msg", {
        user: username,
        room: room,
        msg: btoa(text),
        time: new Date().toLocaleTimeString()
    });

    document.getElementById("msg").value="";
}

socket.on("msg", data=>{
    let div=document.createElement("div");
    div.className="msg";

    let text = atob(data.msg);

    div.innerHTML = `
        <div class="meta">${data.user} • ${data.time}</div>
        <div>${text}</div>
    `;

    document.getElementById("chat").appendChild(div);
});

socket.on("users", list=>{
    document.getElementById("users").innerHTML =
        list.map(u => "🟢 " + u).join("<br>");
});
</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@socketio.on("join")
def join(data):
    join_room(data["room"])
    users[request.sid] = data["user"]

    room_users = list(users.values())
    emit("users", room_users, broadcast=True)

@socketio.on("msg")
def msg(data):
    emit("msg", data, room=data["room"])

@socketio.on("disconnect")
def disconnect():
    if request.sid in users:
        del users[request.sid]
    emit("users", list(users.values()), broadcast=True)

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000)
