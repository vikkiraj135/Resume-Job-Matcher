document.getElementById('matchForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const formData = new FormData();
    const resumeFile = document.getElementById('resume').files[0];
    const jobDescription = document.getElementById('jobDescription').value;
    
    formData.append('resume', resumeFile);
    formData.append('job_description', jobDescription);
    
    // Hide previous results and errors
    document.getElementById('results').style.display = 'none';
    document.getElementById('errorAlert').style.display = 'none';
    
    try {
        const response = await fetch('/analyze', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        console.log('Response data:', data); // Debug log
        
        if (response.ok) {
            // Display results
            displayResults(data);
        } else {
            // Display error
            showError(data.error || 'An error occurred');
        }
    } catch (error) {
        showError('Network error. Please try again.');
    }
});

function displayResults(data) {
    console.log('Displaying results:', data); // Debug log
    
    const resultsDiv = document.getElementById('results');
    const progressBar = document.getElementById('matchProgress');
    const keywordList = document.getElementById('keywordList');
    
    // Update progress bar
    const matchPercentage = data.match_percentage;
    console.log('Match percentage:', matchPercentage); // Debug log
    
    // Clear previous progress bar classes
    progressBar.classList.remove('bg-success', 'bg-info', 'bg-warning', 'bg-danger');
    
    progressBar.style.width = `${matchPercentage}%`;
    progressBar.textContent = `${matchPercentage}%`;
    progressBar.setAttribute('aria-valuenow', matchPercentage);
    
    // Set progress bar color based on match percentage
    if (matchPercentage >= 80) {
        progressBar.classList.add('bg-success');
    } else if (matchPercentage >= 60) {
        progressBar.classList.add('bg-info');
    } else if (matchPercentage >= 40) {
        progressBar.classList.add('bg-warning');
    } else {
        progressBar.classList.add('bg-danger');
    }
    
    // Display missing keywords
    keywordList.innerHTML = '';
    console.log('Missing keywords:', data.missing_keywords); // Debug log
    
    if (data.missing_keywords && data.missing_keywords.length > 0) {
        data.missing_keywords.forEach(keyword => {
            const keywordBadge = document.createElement('span');
            keywordBadge.classList.add('badge', 'bg-secondary', 'fs-6', 'me-2', 'mb-1');
            keywordBadge.textContent = keyword;
            keywordList.appendChild(keywordBadge);
        });
    } else {
        keywordList.innerHTML = '<p class="text-muted">No specific keywords to add. Your resume already includes relevant keywords!</p>';
    }
    
    // Show results
    resultsDiv.style.display = 'block';
}

function showError(message) {
    const errorAlert = document.getElementById('errorAlert');
    errorAlert.textContent = message;
    errorAlert.style.display = 'block';
}
