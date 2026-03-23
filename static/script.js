document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('analyze-form');
    const analyzeBtn = document.getElementById('analyze-btn');
    const btnText = analyzeBtn.querySelector('.btn-text');
    const loader = document.getElementById('btn-loader');
    const errorMsg = document.getElementById('error-message');
    const resultsSection = document.getElementById('results-section');
    
    // Output containers
    const entitiesOutput = document.getElementById('entities-output');
    const clausesOutput = document.getElementById('clauses-output');
    const textOutput = document.getElementById('extracted-text-output');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // Reset and hide old results
        errorMsg.textContent = '';
        resultsSection.style.display = 'none';
        
        const fileInput = document.getElementById('file-upload').files[0];
        const textInput = document.getElementById('text-input').value.trim();
        
        if (!fileInput && !textInput) {
            errorMsg.textContent = 'Please either upload a document or paste contract text.';
            return;
        }

        const formData = new FormData();
        if (fileInput) formData.append('file', fileInput);
        if (textInput) formData.append('text', textInput);

        // UI Loading State (prevents multiple clicks)
        analyzeBtn.disabled = true;
        btnText.textContent = 'Analyzing Variables...';
        loader.style.display = 'block';

        try {
            // Asynchronous Fetch to Flask backend
            const response = await fetch('/analyze', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Network response was not ok. Please check backend logs.');
            }

            // Populate data
            renderResults(data);
            
            // Show results container
            resultsSection.style.display = 'flex';
            
            // Smoothly scroll down to the analytics dashboard
            resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });

        } catch (error) {
            errorMsg.textContent = `Error: ${error.message}`;
        } finally {
            // Restore UI button state
            analyzeBtn.disabled = false;
            btnText.textContent = 'Analyze Contract';
            loader.style.display = 'none';
        }
    });

    /**
     * Renders parsed NLP data dynamically into DOM
     */
    function renderResults(data) {
        // --- 1. Render Named Entities ---
        entitiesOutput.innerHTML = '';
        const entObj = data.entities || {};
        
        // Keys exactly as returned by our python dictionary
        const entityKeys = [
            'Obligor Name',
            'Effective Date', 
            'Maturity Date', 
            'Monetary Amount', 
            'Agreement Duration', 
            'Party Names'
        ];

        let hasEntities = false;

        entityKeys.forEach(key => {
            const val = entObj[key];
            const isValidArray = Array.isArray(val) && val.length > 0;
            const isValidString = typeof val === 'string' && val.trim() !== '';

            if (isValidArray || isValidString) {
                hasEntities = true;
                const row = document.createElement('div');
                row.className = 'entity-row';
                
                let valueStr = Array.isArray(val) ? val.join(', ') : val;
                
                row.innerHTML = `
                    <span class="entity-label">${key}</span>
                    <span class="entity-value">${valueStr}</span>
                `;
                entitiesOutput.appendChild(row);
            }
        });

        if (!hasEntities) {
            entitiesOutput.innerHTML = '<p style="color:var(--text-secondary); font-size:0.9rem;">No specific legal entities were detected by the SpaCy model in this text block.</p>';
        }

        // --- 2. Render Classified Clauses ---
        clausesOutput.innerHTML = '';
        const clauses = data.clauses || [];

        if (clauses.length === 0) {
            clausesOutput.innerHTML = '<p style="color:var(--text-secondary); font-size:0.9rem;">No major clauses could be confidently designated into the predefined categories using zero-shot inference.</p>';
        } else {
            clauses.forEach(cl => {
                const item = document.createElement('div');
                item.className = 'clause-item';
                
                item.innerHTML = `
                    <div class="clause-header">
                        <span class="clause-type">${cl.clause}</span>
                        <span class="clause-conf">${Math.round(cl.confidence * 100)}% Confidence</span>
                    </div>
                    <div class="clause-text">"${cl.text}"</div>
                `;
                clausesOutput.appendChild(item);
            });
        }

        // --- 3. Render Raw Text ---
        if (data.extracted_text && data.extracted_text.trim() !== '') {
            textOutput.textContent = data.extracted_text;
        } else {
            textOutput.textContent = 'No textual data could be extracted from this document via PyPDF2 or Tesseract OCR.';
        }
    }
});
