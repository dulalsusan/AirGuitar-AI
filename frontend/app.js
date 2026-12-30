const video = document.querySelector("#camera");
const canvas = document.querySelector("#frame-canvas");
const cameraButton = document.querySelector("#camera-button");
const cameraIndicator = document.querySelector("#camera-indicator");
const cameraPlaceholder = document.querySelector("#camera-placeholder");
const statusMessage = document.querySelector("#status-message");
const detectionPill = document.querySelector("#detection-pill");
const chordDisplay = document.querySelector("#chord-display");
const chordName = document.querySelector("#chord-name");
const fingerCountDisplay = document.querySelector("#finger-count");

let cameraStream = null;
let scanTimer = null;
let requestInFlight = false;

const chordNames = { C: "C Major", F: "F Major", G: "G Major" };

function showResult(result) {
  fingerCountDisplay.textContent =
    result.finger_count === null ? "—" : String(result.finger_count);
  detectionPill.textContent = result.finger_count === null
    ? "NO HAND DETECTED"
    : `${result.finger_count} FINGER${result.finger_count === 1 ? "" : "S"} DETECTED`;
  statusMessage.textContent = result.message;

  if (result.chord) {
    chordDisplay.textContent = result.chord;
    chordName.textContent = chordNames[result.chord];
  } else {
    chordDisplay.textContent = "—";
    chordName.textContent = result.finger_count === null
      ? "Waiting for gesture"
      : "Unsupported gesture";
  }
}

async function analyzeFrame() {
  if (!cameraStream || requestInFlight || video.readyState < HTMLMediaElement.HAVE_CURRENT_DATA) {
    return;
  }
  requestInFlight = true;
  try {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext("2d").drawImage(video, 0, 0, canvas.width, canvas.height);
    const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.75));
    if (!blob) throw new Error("Could not capture a camera frame.");

    const response = await fetch("/api/frame", {
      method: "POST",
      headers: { "Content-Type": "image/jpeg" },
      body: blob,
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail || "Frame analysis failed.");
    showResult(result);
  } catch (error) {
    statusMessage.textContent = error.message || "Could not connect to the detection service.";
    detectionPill.textContent = "SERVICE ERROR";
  } finally {
    requestInFlight = false;
  }
}

async function startCamera() {
  cameraButton.disabled = true;
  statusMessage.textContent = "Requesting camera access…";
  try {
    cameraStream = await navigator.mediaDevices.getUserMedia({
      audio: false,
      video: { width: { ideal: 640 }, height: { ideal: 480 }, facingMode: "user" },
    });
    video.srcObject = cameraStream;
    await video.play();
    cameraPlaceholder.hidden = true;
    cameraIndicator.textContent = "LIVE";
    cameraIndicator.classList.add("online");
    cameraButton.textContent = "Stop camera";
    detectionPill.textContent = "LOOKING FOR HAND";
    statusMessage.textContent = "Show 1, 3, or 5 fingers to play a chord.";
    scanTimer = window.setInterval(analyzeFrame, 250);
  } catch (error) {
    cameraStream = null;
    const explanation = error.name === "NotAllowedError"
      ? "Camera permission was denied. Allow camera access and try again."
      : error.name === "NotFoundError"
        ? "No camera was found. Connect a webcam and try again."
        : `Could not start the camera: ${error.message}`;
    statusMessage.textContent = explanation;
    cameraButton.disabled = false;
  }
}

function stopCamera() {
  window.clearInterval(scanTimer);
  scanTimer = null;
  if (cameraStream) {
    cameraStream.getTracks().forEach((track) => track.stop());
  }
  cameraStream = null;
  video.srcObject = null;
  cameraPlaceholder.hidden = false;
  cameraIndicator.textContent = "OFFLINE";
  cameraIndicator.classList.remove("online");
  detectionPill.textContent = "WAITING FOR CAMERA";
  cameraButton.textContent = "Start camera →";
  cameraButton.disabled = false;
  statusMessage.textContent = "Start the camera and show a hand.";
  chordDisplay.textContent = "—";
  chordName.textContent = "Waiting for gesture";
  fingerCountDisplay.textContent = "—";
}

cameraButton.addEventListener("click", () => {
  if (cameraStream) stopCamera();
  else startCamera();
});

window.addEventListener("pagehide", stopCamera);
