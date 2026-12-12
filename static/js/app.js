const form = document.querySelector("#cipher-form");
const algorithmSelect = document.querySelector("#algorithm");
const messageInput = document.querySelector("#message");
const messageLabel = document.querySelector("#message-label");
const keyInput = document.querySelector("#key");
const keyState = document.querySelector("#key-state");
const characterCount = document.querySelector("#character-count");
const submitLabel = document.querySelector("#submit-label");
const resultPanel = document.querySelector("#result-panel");
const resultTitle = document.querySelector("#result-title");
const resultKicker = document.querySelector("#result-kicker");
const resultText = document.querySelector("#result-text");
const errorMessage = document.querySelector("#error-message");
const copyButton = document.querySelector("#copy-button");

const cipherHelp = {
    fractionated: {
        placeholder: "e.g. QWERTYUIOPASDFGHJKLZXCVBNM",
        keyRequired: true
    },
    "running-key": {
        placeholder: "Enter a long passage",
        keyRequired: true
    },
    nihilist: {
        placeholder: "e.g. ZEBRA,SECRET",
        keyRequired: true
    },
    bazeries: {
        placeholder: "e.g. 375",
        keyRequired: true
    },
    homophonic: {
        placeholder: "e.g. 42",
        keyRequired: true
    }
};

function selectedAction() {
    return document.querySelector('input[name="action"]:checked').value;
}

function updateFormHelp() {
    const action = selectedAction();
    const cipher = cipherHelp[algorithmSelect.value];

    messageLabel.textContent = action === "encrypt" ? "Your plaintext" : "Your ciphertext";
    submitLabel.textContent = action === "encrypt" ? "Encrypt message" : "Decrypt message";
    keyInput.placeholder = cipher.placeholder;
    keyInput.disabled = !cipher.keyRequired;
    keyInput.required = cipher.keyRequired;
    keyState.textContent = cipher.keyRequired ? "KEY REQUIRED" : "KEY NOT NEEDED";
}

function hideMessages() {
    errorMessage.hidden = true;
    resultPanel.hidden = true;
}

algorithmSelect.addEventListener("change", updateFormHelp);
document.querySelectorAll('input[name="action"]').forEach((radio) => {
    radio.addEventListener("change", updateFormHelp);
});

messageInput.addEventListener("input", () => {
    const count = messageInput.value.length;
    characterCount.textContent = `${count} ${count === 1 ? "character" : "characters"}`;
});

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    hideMessages();

    const action = selectedAction();
    const button = form.querySelector('button[type="submit"]');
    button.disabled = true;
    submitLabel.textContent = action === "encrypt" ? "Encrypting…" : "Decrypting…";

    try {
        const response = await fetch("/api/cipher", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                action,
                algorithm: algorithmSelect.value,
                text: messageInput.value,
                key: keyInput.value
            })
        });
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong. Please try again.");
        }

        resultTitle.textContent = action === "encrypt" ? "Message encrypted" : "Message decrypted";
        resultKicker.textContent = action === "encrypt" ? "YOUR CIPHERTEXT" : "YOUR PLAINTEXT";
        resultText.textContent = data.result;
        resultPanel.hidden = false;
        copyButton.textContent = "Copy result";
    } catch (error) {
        errorMessage.textContent = error.message || "Could not reach the server. Check that Flask is running.";
        errorMessage.hidden = false;
    } finally {
        button.disabled = false;
        submitLabel.textContent = action === "encrypt" ? "Encrypt message" : "Decrypt message";
    }
});

copyButton.addEventListener("click", async () => {
    try {
        await navigator.clipboard.writeText(resultText.textContent);
        copyButton.textContent = "Copied!";
    } catch {
        errorMessage.textContent = "Copy is unavailable in this browser. You can select the result and copy it manually.";
        errorMessage.hidden = false;
    }
});

updateFormHelp();
