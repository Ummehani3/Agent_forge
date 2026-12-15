
const chatBox = document.getElementById("chatBox");
const messageInput = document.getElementById("messageInput");
const sendButton = document.getElementById("sendButton");
const voiceButton = document.getElementById("voiceButton");

function addMessage(message, sender) {
    const messageDiv = document.createElement("div");
    messageDiv.classList.add("message", sender);
        // 🔴 GUARDRAIL ALERT STYLING
    if (message.includes("Guardrail Alert")) {
        messageDiv.style.backgroundColor = "#ffcccc"; // Halka laal background
        messageDiv.style.color = "#cc0000"; // Gehra laal text
        messageDiv.style.border = "1px solid #cc0000"; // Laal border
        messageDiv.style.padding = "10px";
        messageDiv.style.borderRadius = "8px";
    }

    // Display generated images from the local images folder
    const imagePath = message.match(
        /generated_images\/[\w.-]+\.(?:png|jpg|jpeg|webp)/i
    );

    if (imagePath) {
        const text = message.replace(imagePath[0], "").trim();

        if (text) {
            const paragraph = document.createElement("p");
            paragraph.textContent = text;
            messageDiv.appendChild(paragraph);
        }

        const img = document.createElement("img");
        img.src = "/" + imagePath[0];
        img.alt = "Generated image";
        img.style.maxWidth = "100%";
        img.style.borderRadius = "10px";
        img.style.marginTop = "10px";

        messageDiv.appendChild(img);
    } else {
        messageDiv.textContent = message;
    }

    chatBox.appendChild(messageDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function speakResponse(text) {
    if (!("speechSynthesis" in window)) {
        alert("Speech is not supported in this browser!");
        return;
    }

    // 1. Markdown symbols (jaise *, #, `) ko hata dein taaki wo aawaz mein na bole
    const cleanText = text.replace(/[*#_`~]/g, "").replace(/\[.*?\]\(.*?\)/g, "");

    const speech = new SpeechSynthesisUtterance(cleanText);
    
    // 2. Aawaz ki settings
    speech.lang = "en-US";
    speech.volume = 1;
    speech.rate = 1; // Agar aawaz tez lag rahi ho toh isko 0.9 kar dein
    speech.pitch = 1;

    // 3. Browser ki saari purani aawazein cancel karein (taaki ek hi waqt mein do aawaz na aayein)
    window.speechSynthesis.cancel();
    
    // 4. Awaz ko play karein
    window.speechSynthesis.speak(speech);
}
async function sendMessage() {
    const message = messageInput.value.trim();

    if (!message) return;

    addMessage(message, "user");
    messageInput.value = "";

    const thinkingMessage = document.createElement("div");
    thinkingMessage.classList.add("message", "bot");
    thinkingMessage.textContent = "Thinking...";
    chatBox.appendChild(thinkingMessage);

    sendButton.disabled = true;

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ message })
        });

        const data = await response.json();

        thinkingMessage.remove();

        if (!response.ok) {
            throw new Error(data.detail || "Something went wrong.");
        }

        addMessage(data.reply, "bot");

        // Speak the AI response
        speakResponse(data.reply);

    } catch (error) {
        thinkingMessage.remove();
        addMessage("Error: " + error.message, "bot");

    } finally {
        sendButton.disabled = false;
        messageInput.focus();
    }
}

// Send button
sendButton.addEventListener("click", sendMessage);

// Enter key
messageInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
        sendMessage();
    }
});

// Voice input
const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

if (SpeechRecognition) {
    const recognition = new SpeechRecognition();

    recognition.lang = "en-US";
    recognition.continuous = false;

    voiceButton.addEventListener("click", () => {
        recognition.start();
    });

    recognition.onresult = (event) => {
        messageInput.value =
            event.results[0][0].transcript;

        sendMessage();
    };

   recognition.onerror = (event) => {
    addMessage(
        "Voice error: " + event.error,
        "bot"
    );
};

} else {
    voiceButton.disabled = true;
    voiceButton.title = "Voice input is not supported";
}
