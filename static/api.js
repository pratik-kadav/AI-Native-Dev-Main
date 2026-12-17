/**
 * Central API fetch wrapper for robust communication with the Flask backend.
 * Handles timeouts, network errors, and standardized response processing.
 */
async function apiFetch(url, options = {}) {
    const timeout = options.timeout || 5000; // Default 5 second timeout
    const controller = new AbortController();
    const id = setTimeout(() => controller.abort(), timeout);

    const config = {
        ...options,
        signal: controller.signal,
        headers: {
            'Content-Type': 'application/json',
            ...options.headers,
        },
    };

    try {
        const response = await fetch(url, config);
        clearTimeout(id);

        const data = await response.json();

        if (!response.ok) {
            // Return the full structured error data, including 'errors' field
            return {
                status: 'error',
                ...data
            };
        }

        return data;

    } catch (error) {
        clearTimeout(id);

        let errorMessage = 'An unexpected error occurred.';
        
        if (error.name === 'AbortError') {
            errorMessage = 'Request timed out. Please try again.';
        } else if (error instanceof TypeError) {
            errorMessage = 'Network connection failed. Please check your internet.';
        } else {
            errorMessage = error.message;
        }

        // Return a structured error matching the backend's expected JSON format
        return {
            status: 'error',
            message: errorMessage,
            code: 500
        };
    }
}
