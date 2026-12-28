const { Room, RoomEvent } = LivekitClient;

const page = document.body;
const statusText = document.getElementById("status");
const timer = document.getElementById("timer");
const ring = document.querySelector(".ring-left");
const buttons = [...document.querySelectorAll("button[data-mode]")];

const WHAT_SHE_IS_DOING = {
  speaking: "Priya is speaking",
  thinking: "Priya is thinking…",
  listening: "Priya is listening",
};

let room = null; // the current call, or null when there isn't one
let ticker = null;

buttons.forEach((button) => {
  button.addEventListener("click", () => (room ? room.disconnect() : startCall(button)));
});

async function startCall(button) {
  showCall("connecting", button);
  try {
    // Ask for the microphone first, so saying no doesn't use up a call
    statusText.textContent = "Please allow the microphone.";
    const microphone = await navigator.mediaDevices.getUserMedia({ audio: true });
    microphone.getTracks().forEach((track) => track.stop());

    statusText.textContent = "Calling Priya…";
    const response = await fetch("/api/call", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode: button.dataset.mode }),
    });
    const call = await response.json();
    if (!response.ok) throw new Error(call.detail);

    room = new Room();
    room.on(RoomEvent.TrackSubscribed, (track, _, priya) => {
      page.append(track.attach()); // plays Priya's voice
      showCall("talking", button);
      startTicking(call.max_seconds, priya);
    });
    room.on(RoomEvent.Disconnected, () => {
      endCall(`Call ended. Calls you have left: ${call.calls_left}.`);
    });
    await room.connect(call.url, call.token);
    await room.localParticipant.setMicrophoneEnabled(true);
    button.disabled = false; // it now says "End call"
  } catch (error) {
    room?.removeAllListeners();
    room?.disconnect();
    endCall(
      error.name === "NotAllowedError"
        ? "Priya needs your microphone. Allow it in the browser, then try again."
        : error.message,
    );
  }
}

// Runs 10 times a second: the glow, the ring, the seconds and what Priya is doing
function startTicking(maxSeconds, priya) {
  const endsAt = Date.now() + maxSeconds * 1000;
  clearInterval(ticker);
  ticker = setInterval(() => {
    const secondsLeft = Math.max(0, (endsAt - Date.now()) / 1000);
    timer.textContent = Math.ceil(secondsLeft);
    ring.style.strokeDashoffset = 100 - (secondsLeft / maxSeconds) * 100;
    page.style.setProperty("--level", Math.min(1, priya.audioLevel * 2));
    statusText.textContent =
      WHAT_SHE_IS_DOING[priya.attributes["lk.agent.state"]] ?? "You’re talking to Priya";
  }, 100);
}

function showCall(state, activeButton) {
  page.dataset.call = state;
  buttons.forEach((button) => {
    const active = button === activeButton;
    button.disabled = state !== "idle" && !(active && state === "talking");
    button.textContent = !active ? "Talk" : state === "connecting" ? "Calling…" : "End call";
    button.closest(".mode").classList.toggle("active", active);
    if (active) {
      const colour = getComputedStyle(button).getPropertyValue("--mode");
      page.style.setProperty("--call", colour);
    }
  });
}

function endCall(message) {
  clearInterval(ticker);
  document.querySelectorAll("audio").forEach((audio) => audio.remove());
  room = null;
  timer.textContent = "";
  ring.style.strokeDashoffset = 100;
  page.style.setProperty("--level", 0);
  showCall("idle", null);
  statusText.textContent = message;
}
