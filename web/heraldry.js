// Heraldry page: render the shield as you type, show parse errors with a marker.
"use strict";

const input = document.getElementById("blazon");
const shield = document.getElementById("shield");
const error = document.getElementById("error");
let ticket = 0;

async function update() {
  const text = input.value;
  const mine = ++ticket;
  const res = await fetch(`/api/render?blazon=${encodeURIComponent(text)}`);
  const body = await res.json();
  if (mine !== ticket) return;  // a newer keystroke has been sent
  if (body.ok) {
    shield.innerHTML = body.svg;
    shield.classList.remove("stale");
    error.textContent = "";
  } else {
    shield.classList.add("stale");  // keep the last good shield, faded
    const pos = Math.min(body.position, text.length);
    error.textContent = `${text}\n${" ".repeat(pos)}^\n${body.error}`;
  }
}

input.addEventListener("input", update);
update();
