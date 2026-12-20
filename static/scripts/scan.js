const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const button = document.getElementById("captureBtn");
const status = document.getElementById("status");

// Start webcam
navigator.mediaDevices.getUserMedia({ video: true })
.then(function(stream) {
    video.srcObject = stream;
});

// Capture photo
button.addEventListener("click", function() {

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    const context = canvas.getContext("2d");

    context.drawImage(video, 0, 0);

    // Convert photo into a file
    canvas.toBlob(function(blob) {

        const formData = new FormData();

        formData.append("photo", blob, "photo.png");

        // Send photo to Flask
        fetch("/save-photo", {
            method: "POST",
            body: formData
        })
        .then(function(response) {
            return response.text();
        })
        .then(function(message) {
            status.innerText = message;
        });

    }, "image/png");

});

