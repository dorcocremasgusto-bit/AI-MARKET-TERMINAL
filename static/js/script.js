
const input = document.getElementById("chartInput");
const preview = document.getElementById("preview");
const analyzeBtn = document.getElementById("analyzeBtn");
const loading = document.getElementById("loading");
const result = document.getElementById("result");
const newAnalysis = document.getElementById("newAnalysis");

let selectedFile = null;

input.addEventListener("change", () => {

    const file = input.files[0];

    if (!file) return;

    if (file.size > 8 * 1024 * 1024) {
        alert("Image must be under 8 MB");
        input.value = "";
        return;
    }

    selectedFile = file;

    preview.src = URL.createObjectURL(file);
    preview.style.display = "block";

    analyzeBtn.disabled = false;

    result.style.display = "none";
});

analyzeBtn.addEventListener("click", async () => {

    if (!selectedFile) return;

    analyzeBtn.disabled = true;
    loading.style.display = "block";
    result.style.display = "none";

    const formData = new FormData();

    formData.append("chart", selectedFile);

    try {

        const start = Date.now();

        const response = await fetch("/analyze", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Analysis failed");
        }

        const elapsed = Date.now() - start;

        // Minimum display duration: 3 seconds
        if (elapsed < 3000) {
            await new Promise(resolve =>
                setTimeout(resolve, 3000 - elapsed)
            );
        }

        document.getElementById("resultStatus").textContent =
            data.status;

        document.getElementById("market").textContent =
            data.market;

        document.getElementById("timeframe").textContent =
            data.timeframe;

        document.getElementById("dimensions").textContent =
            `${data.image_width} × ${data.image_height}`;

        document.getElementById("red").textContent =
            data.red_pixels + "%";

        document.getElementById("green").textContent =
            data.green_pixels + "%";

        document.getElementById("blue").textContent =
            data.blue_pixels + "%";

        document.getElementById("interpretation").textContent =
            data.interpretation;

        loading.style.display = "none";
        result.style.display = "block";

    } catch (error) {

        loading.style.display = "none";
        alert(error.message);

    } finally {
        analyzeBtn.disabled = false;
    }
});

newAnalysis.addEventListener("click", () => {

    selectedFile = null;
    input.value = "";

    preview.src = "";
    preview.style.display = "none";

    result.style.display = "none";
    loading.style.display = "none";

    analyzeBtn.disabled = true;
});
