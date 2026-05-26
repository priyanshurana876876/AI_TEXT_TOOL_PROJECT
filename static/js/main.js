function updateWordCount() {
    const textInput = document.getElementById("textInput");
    const wordCount = document.getElementById("wordCount");

    if (!textInput || !wordCount) {
        return;
    }

    const text = textInput.value.trim();

    if (text.length === 0) {
        wordCount.innerText = "0 Words";
        return;
    }

    const words = text.split(/\s+/).length;
    wordCount.innerText = words + " Words";
}

document.addEventListener("DOMContentLoaded", function () {
    const textInput = document.getElementById("textInput");

    if (textInput) {
        updateWordCount();
        textInput.addEventListener("input", updateWordCount);
    }
});