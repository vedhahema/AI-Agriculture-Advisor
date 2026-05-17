document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const previewArea = document.getElementById('preview-area');
    const imagePreview = document.getElementById('image-preview');
    const btnRemove = document.getElementById('btn-remove');
    const btnAnalyze = document.getElementById('btn-analyze');
    const uploadForm = document.getElementById('upload-form');
    
    const loader = document.getElementById('loader');
    const resultsSection = document.getElementById('results-section');
    const errorToast = document.getElementById('error-toast');
    const errorMessage = document.getElementById('error-message');
    
    // Result elements
    const resCrop = document.getElementById('res-crop');
    const resDisease = document.getElementById('res-disease');
    const resCause = document.getElementById('res-cause');
    const resSymptoms = document.getElementById('res-symptoms');
    const resPesticide = document.getElementById('res-pesticide');
    const resApplication = document.getElementById('res-application');
    const resPrevention = document.getElementById('res-prevention');

    let currentFile = null;

    // Handle Drag & Drop
    dropZone.addEventListener('click', () => {
        if (!currentFile) fileInput.click();
    });

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.add('dragover');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.remove('dragover');
        }, false);
    });

    dropZone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
    });

    fileInput.addEventListener('change', function() {
        handleFiles(this.files);
    });

    function handleFiles(files) {
        if (files.length > 0) {
            const file = files[0];
            if (file.type.startsWith('image/')) {
                currentFile = file;
                const reader = new FileReader();
                reader.onload = (e) => {
                    imagePreview.src = e.target.result;
                    dropZone.classList.add('hidden');
                    previewArea.classList.remove('hidden');
                    btnAnalyze.disabled = false;
                };
                reader.readAsDataURL(file);
            } else {
                showError('Please upload a valid image file (JPG, PNG).');
            }
        }
    }

    // Remove Image
    btnRemove.addEventListener('click', () => {
        currentFile = null;
        fileInput.value = '';
        imagePreview.src = '#';
        previewArea.classList.add('hidden');
        dropZone.classList.remove('hidden');
        btnAnalyze.disabled = true;
        resultsSection.classList.add('hidden');
    });

    // Form Submit
    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        if (!currentFile) return;

        const formData = new FormData();
        formData.append('image', currentFile);

        // UI state change
        btnAnalyze.disabled = true;
        btnAnalyze.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> ${window.i18n ? window.i18n.analyzing : 'Analyzing...'}`;
        resultsSection.classList.add('hidden');
        loader.classList.remove('hidden');
        errorToast.classList.add('hidden');

        try {
            const response = await fetch('/analyze/', {
                method: 'POST',
                headers: {
                    'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]')?.value || getCookie('csrftoken')
                },
                body: formData
            });

            const data = await response.json();

            if (response.ok && data.success) {
                // Populate results
                resCrop.textContent = data.data.crop_name || 'N/A';
                resDisease.textContent = data.data.disease_name || 'N/A';
                resCause.textContent = data.data.cause || 'N/A';
                resSymptoms.textContent = data.data.symptoms || 'N/A';
                resPesticide.textContent = data.data.recommended_pesticide || 'N/A';
                resApplication.textContent = data.data.application_method || 'N/A';
                resPrevention.textContent = data.data.prevention_tips || 'N/A';
                
                // Show results
                loader.classList.add('hidden');
                resultsSection.classList.remove('hidden');
                // Scroll to results
                resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
            } else {
                throw new Error(data.error || 'Failed to analyze the image.');
            }
        } catch (error) {
            loader.classList.add('hidden');
            showError(error.message);
        } finally {
            btnAnalyze.disabled = false;
            btnAnalyze.innerHTML = `<span>${window.i18n ? window.i18n.analyzeImage : 'Analyze Image'}</span> <i class="fa-solid fa-wand-magic-sparkles"></i>`;
        }
    });

    function showError(message) {
        errorMessage.textContent = message;
        errorToast.classList.remove('hidden');
        setTimeout(() => {
            errorToast.classList.add('hidden');
        }, 5000);
    }
    
    // Helper to get CSRF token if needed
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
});
