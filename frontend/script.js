document.addEventListener('DOMContentLoaded', () => {
    // --- State ---
    const state = {
        mode: 'record', // 'record' or 'upload'
        isRecording: false,
        mediaRecorder: null,
        audioChunks: [],
        audioBlob: null,
        file: null
    };

    // --- DOM Elements ---
    const tabBtns = document.querySelectorAll('.tab-btn');
    const recordContent = document.getElementById('record-content');
    const uploadContent = document.getElementById('upload-content');
    const micBtn = document.getElementById('mic-btn');
    const recordStatus = document.getElementById('record-status');
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const browseBtn = document.getElementById('browse-btn');
    const filePreview = document.getElementById('file-preview');
    const fileName = document.getElementById('file-name');
    const removeFileBtn = document.getElementById('remove-file-btn');
    const processBtn = document.getElementById('process-btn');
    const loader = document.getElementById('loader');
    const loadingText = document.getElementById('loading-text');
    const resultsSection = document.getElementById('results-section');
    const summaryText = document.getElementById('summary-text');
    const transcriptionText = document.getElementById('transcription-text');
    const copyBtns = document.querySelectorAll('.copy-btn');

    // --- Tabs ---
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            state.mode = btn.dataset.tab;
            
            if (state.mode === 'record') {
                recordContent.classList.remove('hidden');
                uploadContent.classList.add('hidden');
            } else {
                recordContent.classList.add('hidden');
                uploadContent.classList.remove('hidden');
            }
            updateProcessBtn();
        });
    });

    // --- Recording Logic ---
    micBtn.addEventListener('click', async () => {
        if (!state.isRecording) {
            // Start Recording
            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                state.mediaRecorder = new MediaRecorder(stream);
                state.audioChunks = [];

                state.mediaRecorder.ondataavailable = event => {
                    state.audioChunks.push(event.data);
                };

                state.mediaRecorder.onstop = () => {
                    state.audioBlob = new Blob(state.audioChunks, { type: 'audio/wav' });
                    updateProcessBtn();
                    recordStatus.textContent = "Recording saved. Ready to process.";
                };

                state.mediaRecorder.start();
                state.isRecording = true;
                micBtn.classList.add('recording');
                recordStatus.textContent = "Recording... Click to stop";
            } catch (err) {
                console.error("Error accessing mic:", err);
                alert("Could not access microphone.");
            }
        } else {
            // Stop Recording
            state.mediaRecorder.stop();
            state.isRecording = false;
            micBtn.classList.remove('recording');
        }
    });

    // --- File Upload Logic ---
    browseBtn.addEventListener('click', () => fileInput.click());

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFile(e.target.files[0]);
        }
    });

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = 'var(--primary)';
    });

    dropZone.addEventListener('dragleave', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = 'var(--border)';
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = 'var(--border)';
        if (e.dataTransfer.files.length > 0) {
            handleFile(e.dataTransfer.files[0]);
        }
    });

    function handleFile(file) {
        if (!file.type.startsWith('audio/')) {
            alert('Please upload an audio file.');
            return;
        }
        state.file = file;
        fileName.textContent = file.name;
        dropZone.classList.add('hidden');
        filePreview.classList.remove('hidden');
        updateProcessBtn();
    }

    removeFileBtn.addEventListener('click', () => {
        state.file = null;
        fileInput.value = '';
        dropZone.classList.remove('hidden');
        filePreview.classList.add('hidden');
        updateProcessBtn();
    });

    // --- Process Logic ---
    function updateProcessBtn() {
        if (state.mode === 'record' && state.audioBlob) {
            processBtn.disabled = false;
        } else if (state.mode === 'upload' && state.file) {
            processBtn.disabled = false;
        } else {
            processBtn.disabled = true;
        }
    }

    processBtn.addEventListener('click', async () => {
        const audioData = state.mode === 'record' ? state.audioBlob : state.file;
        if (!audioData) return;

        // UI Updates
        processBtn.classList.add('hidden');
        document.getElementById('input-section').classList.add('hidden');
        loader.classList.remove('hidden');
        resultsSection.classList.add('hidden');

        const formData = new FormData();
        // Ensure proper filename for blob
        const filename = state.mode === 'record' ? 'recording.wav' : audioData.name;
        formData.append('file', audioData, filename);

        try {
            // 1. Transcribe
            loadingText.textContent = "Transcribing audio (this may take a moment)...";
            const transcribeRes = await axios.post('/transcribe', formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
            
            const transcription = transcribeRes.data.text;
            transcriptionText.textContent = transcription;
            transcriptionText.classList.remove('placeholder');

            // 2. Summarize
            loadingText.textContent = "Summarizing text...";
            const summarizeRes = await axios.post('/summarize', {
                text: transcription
            });

            const summary = summarizeRes.data.summary;
            summaryText.textContent = summary;
            summaryText.classList.remove('placeholder');

            // 3. Show Results
            loader.classList.add('hidden');
            resultsSection.classList.remove('hidden');
            
            // Allow retry (reload page for now, or reset state)
            
        } catch (error) {
            console.error(error);
            loader.classList.add('hidden');
            document.getElementById('input-section').classList.remove('hidden');
            processBtn.classList.remove('hidden');
            alert("An error occurred during processing. Please try again.");
        }
    });

    // --- Copy Logic ---
    copyBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetId = btn.dataset.target;
            const text = document.getElementById(targetId).textContent;
            navigator.clipboard.writeText(text);
            
            const originalText = btn.textContent;
            btn.textContent = "Copied!";
            setTimeout(() => {
                btn.textContent = originalText;
            }, 2000);
        });
    });
});
