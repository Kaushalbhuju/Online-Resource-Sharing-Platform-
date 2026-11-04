// Main JavaScript for EduShare Platform

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Auto-hide alerts after 5 seconds
    setTimeout(function() {
        var alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // Search functionality
    const searchForm = document.getElementById('searchForm');
    if (searchForm) {
        searchForm.addEventListener('submit', function(e) {
            const searchInput = document.getElementById('searchInput');
            if (searchInput.value.trim() === '') {
                e.preventDefault();
                searchInput.focus();
            }
        });
    }

    // File upload drag and drop
    const uploadArea = document.querySelector('.upload-area');
    if (uploadArea) {
        const fileInput = document.getElementById('id_file');
        
        uploadArea.addEventListener('click', function() {
            fileInput.click();
        });

        uploadArea.addEventListener('dragover', function(e) {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });

        uploadArea.addEventListener('dragleave', function(e) {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
        });

        uploadArea.addEventListener('drop', function(e) {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                fileInput.files = files;
                updateFileDisplay(files[0]);
            }
        });

        fileInput.addEventListener('change', function(e) {
            if (e.target.files.length > 0) {
                updateFileDisplay(e.target.files[0]);
            }
        });

        function updateFileDisplay(file) {
            const uploadText = uploadArea.querySelector('.upload-text');
            if (uploadText) {
                uploadText.innerHTML = `
                    <i class="fas fa-file-alt fa-2x text-success mb-2"></i>
                    <p class="mb-0"><strong>${file.name}</strong></p>
                    <small class="text-muted">${formatFileSize(file.size)}</small>
                `;
            }
        }
    }

    // Rating system
    const ratingStars = document.querySelectorAll('.rating-star');
    ratingStars.forEach(function(star, index) {
        star.addEventListener('click', function() {
            const rating = index + 1;
            const resourceId = this.dataset.resourceId;
            
            // Update visual feedback
            ratingStars.forEach(function(s, i) {
                if (i < rating) {
                    s.classList.add('text-warning');
                    s.classList.remove('text-muted');
                } else {
                    s.classList.add('text-muted');
                    s.classList.remove('text-warning');
                }
            });

            // Submit rating
            submitRating(resourceId, rating);
        });

        star.addEventListener('mouseenter', function() {
            const index = Array.from(ratingStars).indexOf(this);
            ratingStars.forEach(function(s, i) {
                if (i <= index) {
                    s.classList.add('text-warning');
                    s.classList.remove('text-muted');
                } else {
                    s.classList.add('text-muted');
                    s.classList.remove('text-warning');
                }
            });
        });
    });

    // Bookmark functionality
    const bookmarkBtns = document.querySelectorAll('.bookmark-btn');
    bookmarkBtns.forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const resourceId = this.dataset.resourceId;
            const isBookmarked = this.classList.contains('bookmarked');
            
            toggleBookmark(resourceId, isBookmarked, this);
        });
    });

    // Progress tracking
    const progressBars = document.querySelectorAll('.progress-bar[data-resource-id]');
    progressBars.forEach(function(bar) {
        const resourceId = bar.dataset.resourceId;
        const progress = parseInt(bar.style.width) || 0;
        
        // Update progress on page unload
        window.addEventListener('beforeunload', function() {
            updateProgress(resourceId, progress);
        });
    });
});

// Utility functions
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function showSpinner() {
    const spinner = document.createElement('div');
    spinner.className = 'spinner-overlay';
    spinner.innerHTML = '<div class="spinner-border text-primary" role="status"><span class="visually-hidden">Loading...</span></div>';
    document.body.appendChild(spinner);
}

function hideSpinner() {
    const spinner = document.querySelector('.spinner-overlay');
    if (spinner) {
        spinner.remove();
    }
}

function showToast(message, type = 'success') {
    const toastContainer = document.getElementById('toast-container') || createToastContainer();
    
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    toastContainer.appendChild(toast);
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    toast.addEventListener('hidden.bs.toast', function() {
        toast.remove();
    });
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
    document.body.appendChild(container);
    return container;
}

// API functions
async function submitRating(resourceId, rating) {
    try {
        const response = await fetch(`/api/resources/${resourceId}/rate/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({ score: rating })
        });
        
        if (response.ok) {
            showToast('Rating submitted successfully!');
        } else {
            showToast('Failed to submit rating', 'danger');
        }
    } catch (error) {
        console.error('Error submitting rating:', error);
        showToast('Error submitting rating', 'danger');
    }
}

async function toggleBookmark(resourceId, isBookmarked, button) {
    try {
        const method = isBookmarked ? 'DELETE' : 'POST';
        const response = await fetch(`/api/resources/${resourceId}/bookmark/`, {
            method: method,
            headers: {
                'X-CSRFToken': getCookie('csrftoken')
            }
        });
        
        if (response.ok) {
            const icon = button.querySelector('i');
            if (isBookmarked) {
                button.classList.remove('bookmarked');
                icon.classList.remove('fas');
                icon.classList.add('far');
                showToast('Bookmark removed');
            } else {
                button.classList.add('bookmarked');
                icon.classList.remove('far');
                icon.classList.add('fas');
                showToast('Resource bookmarked');
            }
        }
    } catch (error) {
        console.error('Error toggling bookmark:', error);
        showToast('Error updating bookmark', 'danger');
    }
}

async function updateProgress(resourceId, percentage) {
    try {
        await fetch(`/api/resources/${resourceId}/progress/`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({ progress_percentage: percentage })
        });
    } catch (error) {
        console.error('Error updating progress:', error);
    }
}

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

