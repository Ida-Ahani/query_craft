// API Configuration
// Use relative URL when running in Docker, absolute URL for local development
const API_BASE_URL = '/api';

// DOM Elements
const queryInput = document.getElementById('query-input');
const submitBtn = document.getElementById('submit-btn');
const resultsSection = document.getElementById('results-section');
const loadingSection = document.getElementById('loading-section');
const errorSection = document.getElementById('error-section');
const sqlOutput = document.getElementById('sql-output');
const validationStatus = document.getElementById('validation-status');
const validationMessage = document.getElementById('validation-message');
const resultsOutput = document.getElementById('results-output');
const copySqlBtn = document.getElementById('copy-sql-btn');
const errorMessage = document.getElementById('error-message');

// Event Listeners
document.addEventListener('DOMContentLoaded', function () {
    submitBtn.addEventListener('click', handleSubmit);
    queryInput.addEventListener('keydown', function (e) {
        if (e.ctrlKey && e.key === 'Enter') {
            handleSubmit();
        }
    });
    copySqlBtn.addEventListener('click', copySqlToClipboard);
});

// Main submit handler
async function handleSubmit() {
    const query = queryInput.value.trim();

    if (!query) {
        showError('Please enter a query');
        return;
    }

    // Hide previous results and errors
    hideAllSections();
    showLoading();

    try {
        const response = await fetch(`${API_BASE_URL}/query/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ query: query })
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        displayResults(data);

    } catch (error) {
        console.error('Error:', error);
        showError(`Failed to process query: ${error.message}`);
    }
}

// Display results
function displayResults(data) {
    hideAllSections();

    // Display SQL query
    sqlOutput.textContent = data.generated_query || 'No SQL query generated';

    // Display validation status
    if (data.valid) {
        validationStatus.textContent = 'Valid';
        validationStatus.className = 'status-badge valid';
        validationMessage.textContent = 'The generated SQL query is valid and ready to execute.';
    } else {
        validationStatus.textContent = 'Invalid';
        validationStatus.className = 'status-badge invalid';
        validationMessage.textContent = 'The generated SQL query has validation issues. Please review and modify your input.';
    }

    // Display results
    if (data.result) {
        resultsOutput.textContent = data.result;
    } else {
        resultsOutput.textContent = 'No results available';
    }

    showResults();
}

// Show/hide sections
function showLoading() {
    loadingSection.style.display = 'block';
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
}

function showResults() {
    resultsSection.style.display = 'block';
    submitBtn.disabled = false;
    submitBtn.innerHTML = '<i class="fas fa-play"></i> Generate SQL Query';
}

function showError(message) {
    errorMessage.textContent = message;
    errorSection.style.display = 'block';
    submitBtn.disabled = false;
    submitBtn.innerHTML = '<i class="fas fa-play"></i> Generate SQL Query';
}

function hideAllSections() {
    resultsSection.style.display = 'none';
    loadingSection.style.display = 'none';
    errorSection.style.display = 'none';
}

// Copy SQL to clipboard
async function copySqlToClipboard() {
    try {
        await navigator.clipboard.writeText(sqlOutput.textContent);

        // Visual feedback
        const originalIcon = copySqlBtn.innerHTML;
        copySqlBtn.innerHTML = '<i class="fas fa-check"></i>';
        copySqlBtn.style.background = '#48bb78';
        copySqlBtn.style.color = 'white';
        copySqlBtn.style.borderColor = '#48bb78';

        setTimeout(() => {
            copySqlBtn.innerHTML = originalIcon;
            copySqlBtn.style.background = '#f7fafc';
            copySqlBtn.style.color = '#4a5568';
            copySqlBtn.style.borderColor = '#e2e8f0';
        }, 2000);

    } catch (err) {
        console.error('Failed to copy: ', err);
        showError('Failed to copy SQL to clipboard');
    }
}

// Utility function to format JSON results
function formatResults(results) {
    if (typeof results === 'string') {
        try {
            const parsed = JSON.parse(results);
            return JSON.stringify(parsed, null, 2);
        } catch (e) {
            return results;
        }
    }
    return JSON.stringify(results, null, 2);
}

// Add some example queries for user convenience
function addExampleQueries() {
    const examples = [
        "Show me all users who registered in the last month",
        "Find the top 10 products by sales",
        "List all orders with total amount greater than $100",
        "Get customer information for users with more than 5 orders"
    ];

    // You could add a dropdown or suggestions feature here
    console.log('Example queries:', examples);
}

// Initialize the app
document.addEventListener('DOMContentLoaded', function () {
    addExampleQueries();

    // Add some helpful keyboard shortcuts
    document.addEventListener('keydown', function (e) {
        // Ctrl/Cmd + Enter to submit
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            e.preventDefault();
            handleSubmit();
        }

        // Escape to clear results
        if (e.key === 'Escape') {
            hideAllSections();
            queryInput.focus();
        }
    });

    // Auto-resize textarea
    queryInput.addEventListener('input', function () {
        this.style.height = 'auto';
        this.style.height = this.scrollHeight + 'px';
    });
});
