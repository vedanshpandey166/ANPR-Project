function onModeChange(mode) {
    document.getElementById('anprResult').style.display = 'none';
}

async function sendDetectionRequest(payload, binary = false) {
    const resultDiv = document.getElementById('anprResult');
    const loadingDiv = document.getElementById('loadingIndicator');
    const statusDiv = document.getElementById('detectionStatus');

    if (loadingDiv) loadingDiv.style.display = 'block';
    if (resultDiv) resultDiv.style.display = 'none';

    try {
        let options = { method: 'POST' };
        
        if (binary) {
            // payload is FormData
            options.body = payload;
        } else {
            // payload is JSON object
            options.headers = { 'Content-Type': 'application/json' };
            options.body = JSON.stringify(payload);
        }

        const response = await fetch('/api/detect-plate', { ...options });
        
        // Handle non-JSON responses (crashes, timeouts)
        const contentType = response.headers.get("content-type");
        let data;
        if (contentType && contentType.indexOf("application/json") !== -1) {
            data = await response.json();
        } else {
            const text = await response.text();
            throw new Error(text || "Non-JSON response from server");
        }

        if (loadingDiv) loadingDiv.style.display = 'none';

        if (response.ok) {
            showConfirmation(data);
        } else {
            resultDiv.style.display = 'block';
            document.getElementById('rawTextDisplay').textContent = data.raw_text || "---";
            document.getElementById('correctedTextDisplay').value = "";
            statusDiv.innerHTML = `<div class="alert alert-danger px-3 py-2"><i data-lucide="x-circle" class="me-2" style="width:14px"></i> ${data.error || 'Indian no. plate not matched'}</div>`;
            lucide.createIcons();
        }
    } catch (e) {
        if (loadingDiv) loadingDiv.style.display = 'none';
        console.error(e);
        alert('Scanner Terminal Error: ' + e.message);
    }
}

function showConfirmation(data) {
    const resultDiv = document.getElementById('anprResult');
    resultDiv.style.display = 'block';

    document.getElementById('rawTextDisplay').textContent = data.raw_text;
    document.getElementById('correctedTextDisplay').value = data.corrected_text;
    
    // Auto-fill manual input field too so they are synced across scanner tabs
    const manualInput = document.getElementById('manual_plate_input');
    if (manualInput) manualInput.value = data.corrected_text;

    const statusDiv = document.getElementById('detectionStatus');
    if (data.correction_applied) {
        statusDiv.innerHTML = '<div class="alert alert-warning px-3 py-2"><i data-lucide="alert-triangle" class="me-2" style="width:14px"></i> Neural Correction Applied. Please verify.</div>';
    } else {
        statusDiv.innerHTML = '<div class="alert alert-info px-3 py-2"><i data-lucide="check-circle" class="me-2" style="width:14px"></i> Detection Successful.</div>';
    }
    lucide.createIcons();
}

async function confirmPlate() {
    const plate = document.getElementById('correctedTextDisplay').value;
    if (!plate) return;

    try {
        const response = await fetch('/api/check-plate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ plate: plate })
        });
        const data = await response.json();

        if (data.exists) {
            alert(`Authorized Node Found! Redirecting to Specs...`);
            window.location.href = data.redirect_url;
        } else {
            if (confirm("Node not found in registry. Register new node under this plate?")) {
                window.location.href = data.redirect_url;
            }
        }
    } catch (e) {
        console.error(e);
    }
}

function processManual() {
    const text = document.getElementById('manual_plate_input').value;
    if (!text) return;
    sendDetectionRequest({ mode: 'TEXT', text: text }, false);
}

function processUpload() {
    const fileInput = document.getElementById('upload_image_input');
    const file = fileInput.files[0];
    if (!file) return;

    const fd = new FormData();
    fd.append('mode', 'IMAGE');
    fd.append('image', file);
    sendDetectionRequest(fd, true);
}

// Camera Logic
let videoStream = null;
function startCamera() {
    const video = document.getElementById('videoFeed');
    if (navigator.mediaDevices.getUserMedia) {
        navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } })
            .then(function (stream) {
                videoStream = stream;
                video.srcObject = stream;
                document.getElementById('startCameraBtn').style.display = 'none';
                document.getElementById('stopCameraBtn').style.display = 'inline-block';
                document.getElementById('captureBtn').style.display = 'inline-block';
            })
            .catch(function (error) {
                console.error("Camera Access Failed:", error);
                alert("Neural link to camera failed. Check permissions.");
            });
    }
}
function stopCamera() {
    if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop());
        videoStream = null;
        document.getElementById('startCameraBtn').style.display = 'inline-block';
        document.getElementById('stopCameraBtn').style.display = 'none';
        document.getElementById('captureBtn').style.display = 'none';
    }
}
function captureAndDetect() {
    const video = document.getElementById('videoFeed');
    const canvas = document.getElementById('canvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d').drawImage(video, 0, 0);
    
    canvas.toBlob((blob) => {
        const fd = new FormData();
        fd.append('mode', 'CAMERA');
        fd.append('image', blob, 'capture.jpg');
        sendDetectionRequest(fd, true);
    }, 'image/jpeg', 0.8);
}
