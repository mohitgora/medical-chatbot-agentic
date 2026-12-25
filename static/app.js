
// ====================================
// SOCHAI - FRONTEND APPLICATION
// ====================================

const $ = (id) => document.getElementById(id);

let history = [];
let imageData = null;
let recorder = null;
let audioChunks = [];
let cameraStream = null;
let lastAnswer = "";
let conversationId = null;
let isSending = false;


// ====================================
// API HEADERS
// ====================================

function headers() {

    const token = $("token").value.trim();

    return token
        ? { Authorization: `Bearer ${token}` }
        : {};
}


// ====================================
// SCROLL CHAT
// ====================================

function scrollToBottom() {

    $("messages").scrollTop =
        $("messages").scrollHeight;
}


// ====================================
// ADD SOURCES
// ====================================

function addSources(element, sources = []) {

    if (!sources.length) return;

    const container = document.createElement("div");

    container.className = "sources";

    const heading = document.createElement("strong");

    heading.textContent = "Sources";

    container.appendChild(heading);

    sources.slice(0, 8).forEach((source) => {

        const item = document.createElement("div");

        if (source.type === "pdf") {

            item.textContent =
                `Medical PDF — Page ${source.page ?? "Unknown"}`;

        } else if (source.type === "web") {

            try {

                const url = new URL(source.url);

                if (!["http:", "https:"].includes(url.protocol)) {
                    return;
                }

                const link = document.createElement("a");

                link.href = url.href;

                link.textContent =
                    source.title || source.url;

                link.target = "_blank";

                link.rel = "noopener noreferrer";

                item.appendChild(link);

            } catch {

                item.textContent = source.title || "Web source";
            }
        }

        container.appendChild(item);
    });

    element.appendChild(container);
}


// ====================================
// CREATE CHAT MESSAGE
// ====================================

function bubble(text, role, sources = [], image = null) {

    const welcome = $("welcome");

    if (welcome) {
        welcome.hidden = true;
    }

    const element = document.createElement("article");

    element.className = role;

    const label = document.createElement("span");

    label.className = "message-label";

    label.textContent =
        role === "user" ? "YOU" : "SOCHAI";

    const content = document.createElement("div");

    content.className = "message-content";

    // textContent prevents HTML injection.

    content.textContent = text;

    element.appendChild(label);
    element.appendChild(content);

    if (image) {

        const img = document.createElement("img");

        img.src = image;

        img.alt = "Uploaded image";

        img.className = "message-image";

        element.appendChild(img);
    }

    addSources(element, sources);

    $("messages").appendChild(element);

    scrollToBottom();

    return element;
}


// ====================================
// LOADING ANIMATION
// ====================================

function showLoading() {

    const element = bubble("", "bot");

    const content =
        element.querySelector(".message-content");

    const typing = document.createElement("div");

    typing.className = "typing";

    typing.setAttribute("aria-label", "SochAI is thinking");

    for (let i = 0; i < 3; i++) {

        typing.appendChild(
            document.createElement("span")
        );
    }

    content.appendChild(typing);

    scrollToBottom();

    return element;
}


// ====================================
// SERVER HEALTH CHECK
// ====================================

async function checkHealth() {

    const status = $("status");

    status.className = "";

    try {

        const response = await fetch("/api/health");

        if (!response.ok) {
            throw new Error("Server unavailable");
        }

        const data = await response.json();

        if (data.configured) {

            status.textContent = "● Connected";

        } else {

            status.textContent = "⚠ Configure API keys";

            status.className = "warning";
        }

    } catch {

        status.textContent = "● Server offline";

        status.className = "offline";
    }
}

checkHealth();


// ====================================
// API ERROR HANDLING
// ====================================

async function readResponse(response) {

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {

        const message =
            typeof data.detail === "string"
                ? data.detail
                : `Request failed (${response.status})`;

        throw new Error(message);
    }

    return data;
}


// ====================================
// IMAGE UPLOAD
// ====================================

function setImage(file) {

    if (!file) return;

    if (isSending) {
        return;
    }

    const allowedTypes = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ];

    if (!allowedTypes.includes(file.type)) {

        alert("Please select a JPEG, PNG or WebP image.");

        return;
    }

    if (file.size > 5000000) {

        alert("Image must be smaller than 5 MB.");

        return;
    }

    const reader = new FileReader();

    reader.onload = () => {

        if (isSending) return;

        imageData = reader.result;

        $("thumbnail").src = imageData;

        $("preview").hidden = false;
    };

    reader.onerror = () => {

        alert("Unable to read the image.");
    };

    reader.readAsDataURL(file);
}


$("image").addEventListener("change", (event) => {

    setImage(event.target.files[0]);
});


function clearImage() {

    imageData = null;

    $("image").value = "";

    $("thumbnail").removeAttribute("src");

    $("preview").hidden = true;
}


$("remove").addEventListener("click", () => {

    if (!isSending) {
        clearImage();
    }
});


// ====================================
// SEND CHAT MESSAGE
// ====================================

$("chatForm").addEventListener("submit", async (event) => {

    event.preventDefault();

    if (isSending) return;

    const message = $("message").value.trim();

    if (!message) return;

    isSending = true;

    $("send").disabled = true;
    $("image").disabled = true;
    $("remove").disabled = true;
    $("camera").disabled = true;
    $("snap").disabled = true;

    const previousHistory = history.slice(-8);

    const selectedImage = imageData;

    bubble(message, "user", [], selectedImage);

    $("message").value = "";

    const pending = showLoading();

    try {

        const requestHeaders = {
            "Content-Type": "application/json",
            ...headers()
        };

        // Maintain the same LangGraph thread.

        if (conversationId) {

            requestHeaders["X-Conversation-ID"] =
                conversationId;
        }

        const response = await fetch("/api/chat", {

            method: "POST",

            headers: requestHeaders,

            body: JSON.stringify({

                message: message,

                history: previousHistory,

                image_data: selectedImage
            })
        });

        const data = await readResponse(response);

        conversationId =
            data.conversation_id || conversationId;

        lastAnswer = data.answer || "No answer received.";

        const content =
            pending.querySelector(".message-content");

        content.textContent = lastAnswer;

        addSources(pending, data.sources || []);

        history.push({

            role: "user",

            content: message
        });

        history.push({

            role: "assistant",

            content: lastAnswer
        });

        history = history.slice(-10);

        clearImage();

    } catch (error) {

        const content =
            pending.querySelector(".message-content");

        content.textContent =
            `Unable to generate an answer: ${error.message}`;

        pending.classList.add("error");

        if (!$("message").value.trim()) {

            $("message").value = message;
        }

    } finally {

        isSending = false;

        $("send").disabled = false;
        $("image").disabled = false;
        $("remove").disabled = false;
        $("camera").disabled = false;
        $("snap").disabled = false;

        $("message").focus();

        scrollToBottom();
    }
});


// ====================================
// ENTER TO SEND
// SHIFT + ENTER FOR NEW LINE
// ====================================

$("message").addEventListener("keydown", (event) => {

    if (
        event.key === "Enter" &&
        !event.shiftKey &&
        !event.isComposing
    ) {

        event.preventDefault();

        if (!isSending) {

            $("chatForm").requestSubmit();
        }
    }
});


// ====================================
// MICROPHONE / SPEECH TO TEXT
// ====================================

$("mic").addEventListener("click", async () => {

    if (recorder && recorder.state === "recording") {

        recorder.stop();

        return;
    }

    if (!navigator.mediaDevices?.getUserMedia ||
        !window.MediaRecorder) {

        alert("Microphone recording is unavailable.");

        return;
    }

    let stream = null;

    $("mic").disabled = true;

    try {

        stream = await navigator.mediaDevices.getUserMedia({

            audio: true
        });

        const preferredType = "audio/webm;codecs=opus";

        const options =
            MediaRecorder.isTypeSupported(preferredType)
                ? { mimeType: preferredType }
                : {};

        recorder = new MediaRecorder(stream, options);

        audioChunks = [];

        recorder.ondataavailable = (event) => {

            if (event.data.size > 0) {

                audioChunks.push(event.data);
            }
        };

        recorder.onstop = async () => {

            stream.getTracks().forEach(
                (track) => track.stop()
            );

            $("mic").classList.remove("recording");

            $("micLabel").textContent = "Transcribing...";

            $("mic").disabled = true;

            try {

                const mimeType =
                    recorder.mimeType || "audio/webm";

                const audioBlob = new Blob(audioChunks, {

                    type: mimeType
                });

                if (audioBlob.size > 10000000) {

                    throw new Error("Audio exceeds 10 MB.");
                }

                if (!audioBlob.size) {

                    throw new Error("No audio was recorded.");
                }

                const extension =
                    mimeType.includes("mp4") ? "m4a" :
                    mimeType.includes("ogg") ? "ogg" :
                    "webm";

                const formData = new FormData();

                formData.append(

                    "file",

                    audioBlob,

                    `recording.${extension}`
                );

                const response = await fetch("/api/transcribe", {

                    method: "POST",

                    headers: headers(),

                    body: formData
                });

                const data = await readResponse(response);

                const existingText =
                    $("message").value.trim();

                $("message").value = [

                    existingText,

                    data.text || ""

                ].filter(Boolean).join(" ").slice(0, 4000);

                $("message").focus();

            } catch (error) {

                alert(`Transcription failed: ${error.message}`);

            } finally {

                recorder = null;

                audioChunks = [];

                $("micLabel").textContent = "Voice";

                $("mic").disabled = false;
            }
        };

        recorder.start();

        $("mic").classList.add("recording");

        $("micLabel").textContent = "Stop";

        $("mic").disabled = false;

    } catch (error) {

        if (stream) {

            stream.getTracks().forEach(
                (track) => track.stop()
            );
        }

        recorder = null;

        $("mic").disabled = false;

        alert(`Microphone unavailable: ${error.message}`);
    }
});


// ====================================
// TEXT TO SPEECH
// ====================================

$("listen").addEventListener("click", async () => {

    if (!lastAnswer) {

        alert("Generate an answer first.");

        return;
    }

    $("listen").disabled = true;

    let audioUrl = null;

    function cleanup() {

        if (audioUrl) {

            URL.revokeObjectURL(audioUrl);

            audioUrl = null;
        }

        $("listen").disabled = false;
    }

    try {

        const response = await fetch("/api/speak", {

            method: "POST",

            headers: {

                "Content-Type": "application/json",

                ...headers()
            },

            body: JSON.stringify({

                text: lastAnswer
            })
        });

        if (!response.ok) {

            throw new Error("Speech service unavailable.");
        }

        const audioBlob = await response.blob();

        audioUrl = URL.createObjectURL(audioBlob);

        const audio = new Audio(audioUrl);

        audio.onended = cleanup;

        audio.onerror = cleanup;

        await audio.play();

    } catch (error) {

        cleanup();

        alert(`Unable to play audio: ${error.message}`);
    }
});


// ====================================
// CAMERA
// ====================================

$("camera").addEventListener("click", async () => {

    if (cameraStream || isSending) return;

    if (!navigator.mediaDevices?.getUserMedia) {

        alert("Camera is unavailable.");

        return;
    }

    $("camera").disabled = true;

    try {

        cameraStream =
            await navigator.mediaDevices.getUserMedia({

                video: {

                    facingMode: { ideal: "environment" }
                },

                audio: false
            });

        $("video").srcObject = cameraStream;

        $("video").hidden = false;

        $("cameraActions").hidden = false;

        await $("video").play();

    } catch (error) {

        closeCamera();

        alert(`Camera unavailable: ${error.message}`);

    } finally {

        $("camera").disabled = isSending;
    }
});


// ====================================
// CLOSE CAMERA
// ====================================

function closeCamera() {

    if (cameraStream) {

        cameraStream.getTracks().forEach(

            (track) => track.stop()
        );
    }

    cameraStream = null;

    $("video").srcObject = null;

    $("video").hidden = true;

    $("cameraActions").hidden = true;
}


$("closeCamera").addEventListener("click", closeCamera);


// ====================================
// CAPTURE CAMERA IMAGE
// ====================================

$("snap").addEventListener("click", () => {

    if (isSending) return;

    const video = $("video");

    const canvas = $("canvas");

    if (!video.videoWidth || !video.videoHeight) {

        alert("Camera is not ready.");

        return;
    }

    canvas.width = video.videoWidth;

    canvas.height = video.videoHeight;

    const context = canvas.getContext("2d");

    context.drawImage(

        video,

        0,

        0,

        canvas.width,

        canvas.height
    );

    canvas.toBlob((blob) => {

        if (!blob) {

            alert("Unable to capture image.");

            return;
        }

        const file = new File(

            [blob],

            "camera.jpg",

            { type: "image/jpeg" }
        );

        setImage(file);

        closeCamera();

    }, "image/jpeg", 0.85);
});


// ====================================
// RELEASE MEDIA ON PAGE EXIT
// ====================================

window.addEventListener("pagehide", () => {

    closeCamera();

    if (recorder?.stream) {

        recorder.onstop = null;

        recorder.stream.getTracks().forEach(

            (track) => track.stop()
        );
    }
});
