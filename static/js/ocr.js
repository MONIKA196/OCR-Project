function runOCR() {
    const imageInput = document.getElementById("imageInput");
    const fullText = document.getElementById("fullText");
    const pointsList = document.getElementById("points");

    // Clear old output
    fullText.innerText = "Processing image...";
    pointsList.innerHTML = "";

    if (imageInput.files.length === 0) {
        alert("Please upload an image first");
        return;
    }

    const image = imageInput.files[0];

    Tesseract.recognize(
        image,
        'eng',
        { logger: m => console.log(m) }
    ).then(result => {

        const text = result.data.text.trim();
        fullText.innerText = text;

        // ---------- IMPORTANT POINTS LOGIC ----------
        // Split text into sentences
        const sentences = text
            .replace(/\n+/g, ' ')
            .split('.');

        // Filter meaningful sentences
        const importantPoints = sentences.filter(sentence =>
            sentence.length > 40 &&
            !sentence.toLowerCase().includes("copyright")
        ).slice(0, 5);

        if (importantPoints.length === 0) {
            pointsList.innerHTML = "<li>No important points found.</li>";
            return;
        }

        // Display points
        importantPoints.forEach(point => {
            const li = document.createElement("li");
            li.textContent = point.trim();
            pointsList.appendChild(li);
        });
    }).catch(error => {
        fullText.innerText = "Error processing image.";
        console.error(error);
    });
}
