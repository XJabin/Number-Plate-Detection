document.addEventListener('DOMContentLoaded', function() {
    const startButton = document.getElementById('start-detection');
    const stopButton = document.getElementById('stop-detection');
    const trainButton = document.getElementById('train-model');
    const uploadBtn = document.getElementById('upload-btn');
    const imageInput = document.getElementById('image-input');
    const resultDiv = document.getElementById('detection-result');
    const historyList = document.getElementById('history-list');

    let detectionInterval = null;
    let detectionHistory = [];

    // Add to history
    function addToHistory(plate) {
        const now = new Date();
        const timeStr = now.toLocaleTimeString();
        detectionHistory.unshift({ plate, time: timeStr });
        if (detectionHistory.length > 10) detectionHistory.pop();
        renderHistory();
    }

    function renderHistory() {
        if (!historyList) return;
        if (detectionHistory.length === 0) {
            historyList.innerHTML = '<li style="color: var(--text-muted); text-align: center; padding: 1rem;">No detections yet</li>';
            return;
        }
        historyList.innerHTML = detectionHistory.map(item =>
            `<li>
                <span class="plate-text">${item.plate}</span>
                <span class="time-text">${item.time}</span>
            </li>`
        ).join('');
    }

    // Initialize history
    renderHistory();

    // Check system status
    fetch('/status')
        .then(response => response.json())
        .then(data => {
            const cameraStatus = document.getElementById('camera-status');
            const modelStatus = document.getElementById('model-status');
            if (cameraStatus) {
                if (data.camera_available) {
                    cameraStatus.innerHTML = '<span class="status-dot pulse" style="background: var(--success);"></span> Camera Ready';
                    cameraStatus.className = 'status-badge online';
                } else {
                    cameraStatus.innerHTML = '<span class="status-dot" style="background: var(--danger);"></span> No Camera';
                    cameraStatus.className = 'status-badge offline';
                }
            }
            if (modelStatus) {
                if (data.model_trained) {
                    modelStatus.innerHTML = '<span class="status-dot pulse" style="background: var(--success);"></span> Model Loaded';
                    modelStatus.className = 'status-badge online';
                } else {
                    modelStatus.innerHTML = '<span class="status-dot" style="background: var(--warning);"></span> Not Trained';
                    modelStatus.className = 'status-badge offline';
                }
            }
        })
        .catch(() => {});

    // Start detection
    if (startButton) {
        startButton.addEventListener('click', function() {
            startButton.disabled = true;
            stopButton.disabled = false;
            resultDiv.innerHTML = `
                <p class="mb-1">⏳ Starting detection...</p>
                <small class="text-muted">Analyzing camera feed for number plates</small>
            `;
            resultDiv.className = 'alert alert-info';
            detectionInterval = setInterval(() => {
                fetch('/detect')
                    .then(response => response.json())
                    .then(data => {
                        if (data.status === 'success') {
                            if (data.plate === "Model not trained") {
                                resultDiv.innerHTML = `
                                    <p class="mb-1">⚠️ Model needs training</p>
                                    <small class="text-muted">Please click 'Train Model' first</small>
                                `;
                                resultDiv.className = 'alert alert-warning';
                            } else {
                                resultDiv.innerHTML = `
                                    <p class="mb-1">🎯 Detected: <strong>${data.plate}</strong></p>
                                    <small class="text-muted">Number plate detected</small>
                                `;
                                resultDiv.className = 'alert alert-success';
                                addToHistory(data.plate);
                            }
                        } else {
                            resultDiv.innerHTML = `
                                <p class="mb-1">📷 ${data.message}</p>
                                <small class="text-muted">Try uploading an image instead</small>
                            `;
                            resultDiv.className = 'alert alert-warning';
                        }
                    })
                    .catch(error => {
                        resultDiv.innerHTML = `
                            <p class="mb-1">❌ Error: ${error.message}</p>
                            <small class="text-muted">Please try again</small>
                        `;
                        resultDiv.className = 'alert alert-danger';
                    });
            }, 1000);
        });
    }

    // Stop detection
    if (stopButton) {
        stopButton.addEventListener('click', function() {
            startButton.disabled = false;
            stopButton.disabled = true;
            if (detectionInterval) {
                clearInterval(detectionInterval);
                detectionInterval = null;
            }
            resultDiv.innerHTML = `
                <p class="mb-1">⏸️ Detection stopped</p>
                <small class="text-muted">Click Start Detection to begin</small>
            `;
            resultDiv.className = 'alert alert-info';
        });
    }

    // Train model
    if (trainButton) {
        trainButton.addEventListener('click', function() {
            trainButton.disabled = true;
            resultDiv.innerHTML = `
                <p class="mb-1">🔄 Training in progress...</p>
                <small class="text-muted">This may take a few minutes. Please wait.</small>
            `;
            resultDiv.className = 'alert alert-warning';
            fetch('/start_training')
                .then(response => response.json())
                .then(data => {
                    if (data.status === 'success') {
                        resultDiv.innerHTML = `
                            <p class="mb-1">✅ Training completed successfully</p>
                            <small class="text-muted">Ready for detection</small>
                        `;
                        resultDiv.className = 'alert alert-success';
                        // Update model status
                        const modelStatus = document.getElementById('model-status');
                        if (modelStatus) {
                            modelStatus.innerHTML = '<span class="status-dot pulse" style="background: var(--success);"></span> Model Loaded';
                            modelStatus.className = 'status-badge online';
                        }
                    } else {
                        throw new Error(data.message);
                    }
                })
                .catch(error => {
                    resultDiv.innerHTML = `
                        <p class="mb-1">❌ Training error: ${error.message}</p>
                        <small class="text-muted">Please check dataset and try again</small>
                    `;
                    resultDiv.className = 'alert alert-danger';
                })
                .finally(() => {
                    trainButton.disabled = false;
                });
        });
    }

    // Upload image
    if (uploadBtn && imageInput) {
        uploadBtn.addEventListener('click', function() {
            imageInput.click();
        });

        // Also handle click on the upload area
        const uploadArea = document.querySelector('.upload-area');
        if (uploadArea) {
            uploadArea.addEventListener('click', function() {
                imageInput.click();
            });
        }

        imageInput.addEventListener('change', function() {
            const file = this.files[0];
            if (!file) return;

            const formData = new FormData();
            formData.append('image', file);

            resultDiv.innerHTML = `
                <p class="mb-1">🔄 Processing image...</p>
                <small class="text-muted">Analyzing uploaded image</small>
            `;
            resultDiv.className = 'alert alert-info';

            fetch('/upload', {
                method: 'POST',
                body: formData
            })
                .then(response => response.json())
                .then(data => {
                    if (data.status === 'success') {
                        resultDiv.innerHTML = `
                            <p class="mb-1">🎯 Detected: <strong>${data.plate}</strong></p>
                            <small class="text-muted">From uploaded image</small>
                        `;
                        resultDiv.className = 'alert alert-success';
                        addToHistory(data.plate);
                    } else {
                        throw new Error(data.message);
                    }
                })
                .catch(error => {
                    resultDiv.innerHTML = `
                        <p class="mb-1">❌ Error: ${error.message}</p>
                        <small class="text-muted">Please try another image</small>
                    `;
                    resultDiv.className = 'alert alert-danger';
                });

            // Reset input
            this.value = '';
        });
    }
});
