const { Room, RoomEvent } = LivekitClient;

const button = document.getElementById("talk");
const status = document.getElementById("status");

let room = null; // the current call, or null when there isn't one
let countdown = null;

button.addEventListener("click", () => (room ? room.disconnect() : startCall()));

async function startCall() {
  button.disabled = true;
  try {
    // Ask for the microphone first, so saying no doesn't use up a call
    status.textContent = "Please allow the microphone.";
    const microphone = await navigator.mediaDevices.getUserMedia({ audio: true });
    microphone.getTracks().forEach((track) => track.stop());

    status.textContent = "Calling Priya…";
    const response = await fetch("/api/call", { method: "POST" });
    const call = await response.json();
    if (!response.ok) throw new Error(call.detail);

    room = new Room();
    room.on(RoomEvent.TrackSubscribed, (track) => {
      document.body.append(track.attach()); // plays Priya's voice
      startCountdown(call.max_seconds);
    });
    room.on(RoomEvent.Disconnected, () => endCall(call.calls_left));
    await room.connect(call.url, call.token);
    await room.localParticipant.setMicrophoneEnabled(true);
    button.textContent = "End call";
  } catch (error) {
    room?.removeAllListeners();
    room?.disconnect();
    reset();
    status.textContent =
      error.name === "NotAllowedError"
        ? "Priya needs your microphone. Allow it in the browser, then try again."
        : error.message;
  }
  button.disabled = false;
}

function startCountdown(seconds) {
  const endsAt = Date.now() + seconds * 1000;
  const show = () => {
    const left = Math.max(0, Math.ceil((endsAt - Date.now()) / 1000));
    status.textContent = `You're talking to Priya. ${left} seconds left.`;
  };
  clearInterval(countdown);
  show();
  countdown = setInterval(show, 1000);
}

function endCall(callsLeft) {
  reset();
  status.textContent = `Call ended. Calls you have left: ${callsLeft}.`;
}

function reset() {
  clearInterval(countdown);
  document.querySelectorAll("audio").forEach((audio) => audio.remove());
  room = null;
  button.textContent = "Talk to Priya";
}
