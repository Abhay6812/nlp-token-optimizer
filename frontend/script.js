
const API_URL = "/api/optimize";

const promptInput = document.getElementById("promptInput");
const optimizeButton = document.getElementById("optimizeButton");
const characterCount = document.getElementById("characterCount");
const errorMessage = document.getElementById("errorMessage");

const resultsArea = document.getElementById("resultsArea");
const originalOutput = document.getElementById("originalOutput");
const optimizedOutput = document.getElementById("optimizedOutput");

const originalTokens = document.getElementById("originalTokens");
const optimizedTokens = document.getElementById("optimizedTokens");

const resultStatus = document.getElementById("resultStatus");
const optimizationReason = document.getElementById("optimizationReason");
const copyButton = document.getElementById("copyButton");

const tokensBefore = document.getElementById("tokensBefore");
const tokensAfter = document.getElementById("tokensAfter");
const tokensSaved = document.getElementById("tokensSaved");
const reductionPercent = document.getElementById("reductionPercent");

let latestOptimizedPrompt = "";

// Live character counter
promptInput.addEventListener("input", () => {
    characterCount.textContent =
        `${promptInput.value.length} / 20000 characters`;
});

// Optimize prompt
optimizeButton.addEventListener("click", async () => {
    const prompt = promptInput.value.trim();

    errorMessage.textContent = "";
    resultsArea.hidden = true;

    if (!prompt) {
        errorMessage.textContent = "Please enter a prompt first.";
        promptInput.focus();
        return;
    }

    optimizeButton.disabled = true;
    optimizeButton.innerHTML = "✦ Optimizing your prompt...";

    try {
        const response = await fetch(API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ prompt })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "The optimization request failed."
            );
        }

        // Validate optimized prompt
        if (
            typeof data.optimized_prompt !== "string" ||
            !data.optimized_prompt.trim()
        ) {
            throw new Error("Invalid optimized prompt.");
        }

        // Validate optimization status
        if (
            data.optimization_method !== "nlp_semantic" ||
            !["optimized", "unchanged"].includes(data.status)
        ) {
            throw new Error("Unexpected optimization response.");
        }

        // Validate token statistics
        const requiredCounts = [
            data.original_tokens,
            data.optimized_tokens,
            data.tokens_saved,
            data.reduction_percent
        ];

        if (!requiredCounts.every(Number.isFinite)) {
            throw new Error("Token statistics are missing or invalid.");
        }

        // Save optimized prompt
        latestOptimizedPrompt = data.optimized_prompt;

        // Display original and optimized prompts
        originalOutput.textContent = prompt;
        optimizedOutput.textContent = data.optimized_prompt;

        // Display optimization status
        resultStatus.textContent =
            data.status === "optimized" ? "Optimized" : "Unchanged";

        resultStatus.style.color =
            data.status === "optimized" ? "#52e6b2" : "#f5c76b";

        // Display individual token counts
        originalTokens.textContent =
            `${data.original_tokens.toLocaleString()} tokens`;

        optimizedTokens.textContent =
            `${data.optimized_tokens.toLocaleString()} tokens`;

        // Display dashboard statistics
        tokensBefore.textContent =
            data.original_tokens.toLocaleString();

        tokensAfter.textContent =
            data.optimized_tokens.toLocaleString();

        tokensSaved.textContent =
            data.tokens_saved.toLocaleString();

        reductionPercent.textContent =
            `${data.reduction_percent}%`;

        // Display optimization reason
        optimizationReason.textContent =
            "Optimization reason: " +
            (data.reason || "No additional explanation provided.");

        // Show results
        resultsArea.hidden = false;

        resultsArea.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    } catch (error) {
        errorMessage.textContent =
            error.message || "Unable to connect to the optimizer.";

    } finally {
        optimizeButton.disabled = false;

        optimizeButton.innerHTML =
            '<span>✦</span> Optimize Prompt <span class="button-arrow">→</span>';
    }
});
console.log("TOKEN API DATA:", {
    original: data.original_tokens,
    optimized: data.optimized_tokens,
    saved: data.tokens_saved,
    reduction: data.reduction_percent
});
// Copy optimized prompt
copyButton.addEventListener("click", async () => {
    if (!latestOptimizedPrompt) return;

    try {
        await navigator.clipboard.writeText(latestOptimizedPrompt);

        copyButton.textContent = "Copied successfully!";

        setTimeout(() => {
            copyButton.textContent = "Copy Optimized Prompt";
        }, 2000);

    } catch {
        copyButton.textContent =
            "Copy failed - select the text manually";
    }
});
