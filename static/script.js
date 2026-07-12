let currentConversationId = null;
let conversationHistory = [];
let selectedFiles = [];
let conversations = [];

// Initialize
window.onload = async () => {
    loadConversationsFromStorage();
    loadDocuments();
    loadSettings();
    setupKeyboardShortcuts();
    
    // Restore last active conversation if exists
    const lastConversationId = localStorage.getItem('lastConversationId');
    if (lastConversationId && conversations.find(c => c.id === lastConversationId)) {
        loadConversation(lastConversationId);
    }
};

// Load settings
async function loadSettings() {
    try {
        const response = await fetch('/api/settings');
        const result = await response.json();
        const settings = result.settings || {};
        window.appSettings = settings;
    } catch (error) {
        console.error('Error loading settings:', error);
        window.appSettings = {};
    }
}

// Check if developer mode is enabled
function isDeveloperModeEnabled() {
    return window.appSettings && window.appSettings.developer_mode === 'true';
}

// Setup keyboard shortcuts
function setupKeyboardShortcuts() {
    document.addEventListener('keydown', (e) => {
        // Ctrl/Cmd + K: Search chats (focus on conversation search)
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            const searchInput = document.getElementById('conversationSearch');
            if (searchInput) {
                searchInput.focus();
            }
        }
        
        // Ctrl/Cmd + N: New chat
        if ((e.ctrlKey || e.metaKey) && e.key === 'n') {
            e.preventDefault();
            createNewChat();
        }
        
        // Escape: Close sidebar
        if (e.key === 'Escape') {
            const sidebar = document.getElementById('sidebar');
            if (sidebar.classList.contains('open')) {
                sidebar.classList.remove('open');
            }
        }
    });
}

// Sidebar toggle
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    sidebar.classList.toggle('open');
}

// Create new chat
function createNewChat() {
    const newId = Date.now().toString();
    const newConversation = {
        id: newId,
        title: 'New Chat',
        messages: [],
        createdAt: new Date().toISOString()
    };
    
    conversations.unshift(newConversation);
    saveConversationsToStorage();
    
    currentConversationId = newId;
    conversationHistory = [];
    localStorage.setItem('lastConversationId', newId);
    
    const container = document.getElementById('chatContainer');
    container.innerHTML = `
        <div class="welcome-message" id="welcomeMessage">
            <div class="welcome-content">
                <h2><i class="fa-solid fa-magnifying-glass"></i> SearchX</h2>
                <p>Enterprise AI Document Assistant</p>
                <div class="welcome-features">
                    <div class="feature-item">
                        <i class="fa-solid fa-file-pdf feature-icon"></i>
                        <span class="feature-text">Upload PDF documents</span>
                    </div>
                    <div class="feature-item">
                        <i class="fa-solid fa-search feature-icon"></i>
                        <span class="feature-text">Semantic search</span>
                    </div>
                    <div class="feature-item">
                        <i class="fa-solid fa-link feature-icon"></i>
                        <span class="feature-text">Source citations</span>
                    </div>
                    <div class="feature-item">
                        <i class="fa-solid fa-robot feature-icon"></i>
                        <span class="feature-text">Powered by Enterprise RAG</span>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    renderConversations();
}

// Load conversations from localStorage
function loadConversationsFromStorage() {
    const stored = localStorage.getItem('searchx_conversations');
    conversations = stored ? JSON.parse(stored) : [];
    renderConversations();
}

// Save conversations to localStorage
function saveConversationsToStorage() {
    localStorage.setItem('searchx_conversations', JSON.stringify(conversations));
}

// Render conversations in sidebar
function renderConversations() {
    const list = document.getElementById('conversationsList');
    if (conversations.length > 0) {
        list.innerHTML = conversations.map(conv => `
            <div class="conversation-item ${conv.id === currentConversationId ? 'active' : ''}" 
                 onclick="loadConversation('${conv.id}')">
                <span class="conversation-title">${conv.title}</span>
                <button class="delete-btn" onclick="event.stopPropagation(); deleteConversation('${conv.id}')">
                    <i class="fa-solid fa-trash"></i>
                </button>
            </div>
        `).join('');
    } else {
        list.innerHTML = '';
    }
}

// Load conversations (legacy API fallback)
async function loadConversations() {
    try {
        const response = await fetch('/api/conversations');
        const result = await response.json();
        
        const list = document.getElementById('conversationsList');
        if (result.conversations && result.conversations.length > 0) {
            list.innerHTML = result.conversations.map(conv => `
                <div class="conversation-item ${conv.id === currentConversationId ? 'active' : ''}" 
                     onclick="loadConversation(${conv.id})">
                    <span>${conv.title}</span>
                    <button class="delete-btn" onclick="event.stopPropagation(); deleteConversation(${conv.id})">
                        <i class="fa-solid fa-trash"></i>
                    </button>
                </div>
            `).join('');
        } else {
            list.innerHTML = '';
        }
    } catch (error) {
        console.error('Error loading conversations:', error);
    }
}

// Load conversation from localStorage
function loadConversation(conversationId) {
    const conversation = conversations.find(c => c.id === conversationId);
    if (!conversation) return;
    
    currentConversationId = conversationId;
    conversationHistory = conversation.messages || [];
    
    localStorage.setItem('lastConversationId', conversationId);
    
    const container = document.getElementById('chatContainer');
    container.innerHTML = '';
    
    // Show welcome message if no messages
    if (conversationHistory.length === 0) {
        container.innerHTML = `
            <div class="welcome-message" id="welcomeMessage">
                <div class="welcome-content">
                    <h2><i class="fa-solid fa-magnifying-glass"></i> SearchX</h2>
                    <p>Enterprise AI Document Assistant</p>
                    <div class="welcome-features">
                        <div class="feature-item">
                            <i class="fa-solid fa-file-pdf feature-icon"></i>
                            <span class="feature-text">Upload PDF documents</span>
                        </div>
                        <div class="feature-item">
                            <i class="fa-solid fa-search feature-icon"></i>
                            <span class="feature-text">Semantic search</span>
                        </div>
                        <div class="feature-item">
                            <i class="fa-solid fa-link feature-icon"></i>
                            <span class="feature-text">Source citations</span>
                        </div>
                        <div class="feature-item">
                            <i class="fa-solid fa-robot feature-icon"></i>
                            <span class="feature-text">Powered by Enterprise RAG</span>
                        </div>
                    </div>
                </div>
            </div>
        `;
    } else {
        conversationHistory.forEach(msg => {
            appendMessage(msg.role, msg.message, msg.sources, msg.pages, msg.retrievalDetails, false);
        });
    }
    
    renderConversations();
}

// Delete conversation
function deleteConversation(conversationId) {
    if (!confirm('Delete this conversation?')) return;
    
    conversations = conversations.filter(c => c.id !== conversationId);
    saveConversationsToStorage();
    
    if (currentConversationId === conversationId) {
        currentConversationId = null;
        conversationHistory = [];
        localStorage.removeItem('lastConversationId');
        
        const container = document.getElementById('chatContainer');
        container.innerHTML = `
            <div class="welcome-message" id="welcomeMessage">
                <div class="welcome-content">
                    <h2><i class="fa-solid fa-magnifying-glass"></i> SearchX</h2>
                    <p>Enterprise AI Document Assistant</p>
                    <div class="welcome-features">
                        <div class="feature-item">
                            <i class="fa-solid fa-file-pdf feature-icon"></i>
                            <span class="feature-text">Upload PDF documents</span>
                        </div>
                        <div class="feature-item">
                            <i class="fa-solid fa-search feature-icon"></i>
                            <span class="feature-text">Semantic search</span>
                        </div>
                        <div class="feature-item">
                            <i class="fa-solid fa-link feature-icon"></i>
                            <span class="feature-text">Source citations</span>
                        </div>
                        <div class="feature-item">
                            <i class="fa-solid fa-robot feature-icon"></i>
                            <span class="feature-text">Powered by Enterprise RAG</span>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }
    
    renderConversations();
}

// Load documents
async function loadDocuments() {
    try {
        const response = await fetch('/api/documents');
        const result = await response.json();
        
        const list = document.getElementById('documentsList');
        if (result.documents && result.documents.length > 0) {
            list.innerHTML = result.documents.map(doc => {
                const uploadDate = new Date(doc.upload_date);
                const formattedDate = uploadDate.toLocaleDateString('en-US', {
                    month: 'short',
                    day: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit'
                });
                
                const isIndexed = doc.indexed !== false;
                const statusIcon = isIndexed ? 
                    '<i class="fa-solid fa-circle-check status-icon indexed"></i>' : 
                    '<i class="fa-solid fa-circle-xmark status-icon not-indexed"></i>';
                
                return `
                <div class="document-item">
                    <div class="document-info">
                        <i class="fa-solid fa-file-pdf document-icon"></i>
                        <div class="document-details">
                            <span class="document-name">${doc.filename}</span>
                            <div class="document-meta">
                                <span class="document-pages">Pages: ${doc.page_count || 'N/A'}</span>
                                <span class="document-chunks">Chunks: ${doc.chunks_count || 'N/A'}</span>
                                <span class="document-date">Uploaded: ${formattedDate}</span>
                            </div>
                            <div class="document-status">
                                ${statusIcon}
                                <span class="status-text">${isIndexed ? 'Indexed' : 'Not Indexed'}</span>
                            </div>
                        </div>
                    </div>
                    <button class="delete-doc-btn" onclick="deleteDocument(${doc.id})" title="Delete Document">
                        <i class="fa-solid fa-trash"></i>
                    </button>
                </div>
            `}).join('');
        } else {
            list.innerHTML = '<p class="empty-state">No documents uploaded</p>';
        }
    } catch (error) {
        console.error('Error loading documents:', error);
        list.innerHTML = '<p class="empty-state">No documents uploaded</p>';
    }
}

// Delete document
async function deleteDocument(docId) {
    if (!confirm('Are you sure you want to delete this document? This will remove all associated chunks and embeddings.')) return;
    
    try {
        const response = await fetch(`/api/documents/${docId}`, { method: 'DELETE' });
        const result = await response.json();
        loadDocuments();
    } catch (error) {
        console.error('Error deleting document:', error);
    }
}

// File handling
function handleFileSelect(event) {
    console.log('File selection triggered');
    const files = event.target.files;
    console.log('Files selected:', files.length);
    
    for (let i = 0; i < files.length; i++) {
        console.log('Processing file:', files[i].name, files[i].type);
        if (files[i].type === 'application/pdf') {
            selectedFiles.push(files[i]);
            console.log('Added to selectedFiles:', files[i].name);
        } else {
            console.log('Skipped non-PDF file:', files[i].name);
        }
    }
    
    console.log('Total selected files:', selectedFiles.length);
    updateFilePreview();
    updateModalFileList();
}

function updateFilePreview() {
    const preview = document.getElementById('uploadedFilesPreview');
    if (selectedFiles.length > 0) {
        preview.innerHTML = selectedFiles.map((file, index) => `
            <div class="file-chip">
                <span>${file.name}</span>
                <button class="remove-file" onclick="removeFile(${index})">
                    <i class="fa-solid fa-xmark"></i>
                </button>
            </div>
        `).join('');
    } else {
        preview.innerHTML = '';
    }
}

function removeFile(index) {
    selectedFiles.splice(index, 1);
    updateFilePreview();
    updateModalFileList();
}

// Upload Modal
function openUploadModal() {
    console.log('Opening upload modal');
    document.getElementById('uploadModal').style.display = 'flex';
    setupDragDrop();
}

function closeUploadModal() {
    console.log('Closing upload modal');
    document.getElementById('uploadModal').style.display = 'none';
    selectedFiles = [];
    updateFilePreview();
    updateModalFileList();
}

function updateModalFileList() {
    const list = document.getElementById('uploadedFilesList');
    if (selectedFiles.length > 0) {
        list.innerHTML = selectedFiles.map((file, index) => `
            <div class="modal-file-item">
                <i class="fa-solid fa-file-pdf file-icon"></i>
                <span class="file-name">${file.name}</span>
                <span class="file-size">${formatFileSize(file.size)}</span>
                <button class="remove-file-btn" onclick="removeFile(${index})">
                    <i class="fa-solid fa-xmark"></i>
                </button>
            </div>
        `).join('');
    } else {
        list.innerHTML = '';
    }
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function setupDragDrop() {
    const dropZone = document.getElementById('dropZone');
    
    if (!dropZone) return;
    
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('drag-over');
    });
    
    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('drag-over');
    });
    
    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('drag-over');
        const files = Array.from(e.dataTransfer.files).filter(f => f.type === 'application/pdf');
        selectedFiles = [...selectedFiles, ...files];
        updateFilePreview();
        updateModalFileList();
    });
}

async function confirmUpload() {
    console.log('Upload button clicked');
    
    if (selectedFiles.length === 0) {
        console.log('No files selected');
        alert('Please select at least one PDF file.');
        return;
    }
    
    console.log('Selected files:', selectedFiles.map(f => f.name));
    console.log('Starting upload...');
    
    await uploadFiles();
}

// Upload files with progress
async function uploadFiles() {
    console.log('uploadFiles called');
    console.log('selectedFiles length:', selectedFiles.length);
    
    if (selectedFiles.length === 0) {
        console.log('No files to upload - selectedFiles is empty');
        return;
    }
    
    console.log('Disabling inputs and showing progress');
    // Disable inputs
    disableInputs();
    
    // Show progress section
    showProgressSection();
    
    const formData = new FormData();
    selectedFiles.forEach(file => {
        console.log('Appending to FormData:', file.name);
        formData.append('files', file);
    });
    
    console.log('FormData prepared with files:', selectedFiles.map(f => f.name));
    console.log('FormData entries:', formData.getAll('files').length);
    
    try {
        // Simulate progress updates (since we can't get real progress from backend)
        console.log('Starting progress simulation');
        await simulateProgress();
        
        console.log('Sending POST /api/upload');
        console.log('FormData keys:', Array.from(formData.keys()));
        
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
        
        console.log('Response status:', response.status);
        const result = await response.json();
        console.log('Response JSON:', result);
        
        // Hide progress section
        hideProgressSection();
        
        if (result.success) {
            console.log('Upload successful');
            selectedFiles = [];
            updateFilePreview();
            loadDocuments();
            
            // Close modal
            closeUploadModal();
            
            // Show success card
            showSuccessCard(result);
            
            // Enable inputs
            enableInputs();
        } else {
            console.log('Upload failed:', result);
            // Show error card with proper message
            const errorMessage = result.error || 'Upload failed. Please try again.';
            showErrorCard(errorMessage);
            
            // Enable inputs
            enableInputs();
            
            // Reload documents to ensure sync with backend
            loadDocuments();
        }
    } catch (error) {
        console.error('Upload error:', error);
        hideProgressSection();
        const errorMessage = error.message || 'Network error. Please check your connection and try again.';
        showErrorCard(errorMessage);
        enableInputs();
        
        // Reload documents to ensure sync with backend
        loadDocuments();
    }
}

// Simulate progress updates
async function simulateProgress() {
    const steps = ['step1', 'step2', 'step3', 'step4'];
    const statuses = [
        'Uploading...',
        'Processing document...',
        'Creating embeddings...',
        'Index complete'
    ];
    const progressValues = [25, 50, 75, 100];
    
    for (let i = 0; i < steps.length; i++) {
        await new Promise(resolve => setTimeout(resolve, 500)); // Wait 500ms per step
        
        // Mark previous steps as completed
        for (let j = 0; j <= i; j++) {
            const step = document.getElementById(steps[j]);
            if (step) {
                step.classList.add('completed');
                step.classList.remove('active');
                const icon = step.querySelector('.step-icon');
                if (icon) icon.textContent = '✓';
            }
        }
        
        // Mark current step as active
        if (i < steps.length - 1) {
            const nextStep = document.getElementById(steps[i + 1]);
            if (nextStep) nextStep.classList.add('active');
        }
        
        // Update progress bar
        const progressBar = document.getElementById('progressBar');
        if (progressBar) progressBar.style.width = progressValues[i] + '%';
        
        // Update status
        const progressStatus = document.getElementById('progressStatus');
        if (progressStatus) progressStatus.textContent = statuses[i];
    }
}

// Show progress section
function showProgressSection() {
    const progressSection = document.getElementById('progressSection');
    if (progressSection) {
        progressSection.style.display = 'block';
        
        // Reset steps
        const steps = ['step1', 'step2', 'step3', 'step4', 'step5', 'step6'];
        steps.forEach((stepId, index) => {
            const step = document.getElementById(stepId);
            if (step) {
                step.classList.remove('completed', 'active');
                const icon = step.querySelector('.step-icon');
                if (icon) icon.textContent = '○';
            }
        });
        
        // Reset progress bar
        const progressBar = document.getElementById('progressBar');
        if (progressBar) progressBar.style.width = '0%';
        
        // Reset status
        const progressStatus = document.getElementById('progressStatus');
        if (progressStatus) progressStatus.textContent = 'Initializing...';
        
        // Mark first step as active
        const firstStep = document.getElementById('step1');
        if (firstStep) firstStep.classList.add('active');
    }
    
    // Hide success/error cards
    hideSuccessCard();
    hideErrorCard();
}

// Hide progress section
function hideProgressSection() {
    const progressSection = document.getElementById('progressSection');
    if (progressSection) progressSection.style.display = 'none';
}

// Show success card
function showSuccessCard(result) {
    const successCard = document.getElementById('successCard');
    const successDetails = document.getElementById('successDetails');
    
    if (successCard && successDetails) {
        let detailsHtml = `
            <strong>Files uploaded:</strong> ${result.processed_files.length}<br>
            <strong>Chunks created:</strong> ${result.total_chunks}<br>
            <strong>Embedding model:</strong> BAAI/bge-small-en-v1.5<br>
            <strong>Database updated successfully.</strong>
        `;
        
        if (result.duplicate_files && result.duplicate_files.length > 0) {
            detailsHtml += `<br><br><strong>Duplicate files skipped:</strong> ${result.duplicate_files.length}<br>`;
            detailsHtml += `<em>${result.duplicate_files.join(', ')}</em>`;
        }
        
        successDetails.innerHTML = detailsHtml;
        successCard.style.display = 'block';
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            hideSuccessCard();
        }, 5000);
    }
}

// Hide success card
function hideSuccessCard() {
    const successCard = document.getElementById('successCard');
    if (successCard) successCard.style.display = 'none';
}

// Show error card
function showErrorCard(error) {
    const errorCard = document.getElementById('errorCard');
    const errorDetails = document.getElementById('errorDetails');
    
    if (errorCard && errorDetails) {
        errorDetails.innerHTML = `
            <strong>Reason:</strong><br>
            ${error}
        `;
        errorCard.style.display = 'block';
    }
}

// Hide error card
function hideErrorCard() {
    const errorCard = document.getElementById('errorCard');
    if (errorCard) errorCard.style.display = 'none';
}

// Disable inputs
function disableInputs() {
    const attachBtn = document.getElementById('attachBtn');
    const sendBtn = document.getElementById('sendBtn');
    const messageInput = document.getElementById('messageInput');
    
    if (attachBtn) attachBtn.disabled = true;
    if (sendBtn) sendBtn.disabled = true;
    if (messageInput) messageInput.disabled = true;
}

// Enable inputs
function enableInputs() {
    const attachBtn = document.getElementById('attachBtn');
    const sendBtn = document.getElementById('sendBtn');
    const messageInput = document.getElementById('messageInput');
    
    if (attachBtn) attachBtn.disabled = false;
    if (sendBtn) sendBtn.disabled = false;
    if (messageInput) messageInput.disabled = false;
}

// Send message
async function sendMessage() {
    const input = document.getElementById('messageInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Check if processing is in progress
    const progressSection = document.getElementById('progressSection');
    if (progressSection && progressSection.style.display === 'block') {
        appendMessage('assistant', '<i class="fa-solid fa-triangle-exclamation"></i> Please wait until document processing is complete.');
        return;
    }
    
    // Upload files if any
    if (selectedFiles.length > 0) {
        await uploadFiles();
    }
    
    // Create conversation if none exists
    if (!currentConversationId) {
        createNewChat();
    }
    
    // Add user message to UI
    appendMessage('user', message);
    conversationHistory.push({ role: 'user', message });
    
    input.value = '';
    
    // Update conversation in localStorage
    updateConversationInStorage();
    
    // Show loading
    const loadingId = showLoading();
    
    try {
        const response = await fetch('/api/query', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                question: message,
                conversation_id: currentConversationId,
                conversation_history: conversationHistory
            })
        });
        
        const result = await response.json();
        
        // Remove loading
        removeLoading(loadingId);
        
        if (result.success) {
            appendMessage('assistant', result.answer, result.sources, null, result.retrieval_details);
            conversationHistory.push({ 
                role: 'assistant', 
                message: result.answer,
                sources: result.sources,
                retrievalDetails: result.retrieval_details
            });
            
            // Update conversation title if first message
            const conversation = conversations.find(c => c.id === currentConversationId);
            if (conversation && conversation.title === 'New Chat') {
                conversation.title = message.substring(0, 30) + (message.length > 30 ? '...' : '');
                saveConversationsToStorage();
                renderConversations();
            }
            
            updateConversationInStorage();
        } else {
            // Friendly error messages
            let errorMessage = result.error;
            if (errorMessage.includes('403') || errorMessage.includes('Access Denied')) {
                errorMessage = 'The AI service is currently unavailable. Please check your API configuration.';
            } else if (errorMessage.includes('No documents')) {
                errorMessage = 'Please upload and process documents first before asking questions.';
            } else if (errorMessage.includes('No chunks')) {
                errorMessage = 'No content found in the database. Please upload documents.';
            }
            appendMessage('assistant', `<i class="fa-solid fa-triangle-exclamation"></i> ${errorMessage}`);
        }
    } catch (error) {
        removeLoading(loadingId);
        appendMessage('assistant', `<i class="fa-solid fa-triangle-exclamation"></i> Network error. Please check your connection and try again.`);
    }
}

// Update conversation in localStorage
function updateConversationInStorage() {
    const conversation = conversations.find(c => c.id === currentConversationId);
    if (conversation) {
        conversation.messages = conversationHistory;
        saveConversationsToStorage();
    }
}

// Format answer with bullet points
function formatAnswer(content) {
    // Add "According to the uploaded policy," prefix if not present
    if (!content.toLowerCase().includes('according to') && 
        !content.toLowerCase().includes('based on') &&
        !content.toLowerCase().includes('the uploaded documents')) {
        content = 'According to the uploaded policy,\n\n' + content;
    }
    
    // Convert numbered lists to bullet points
    content = content.replace(/^\d+\.\s+/gm, '• ');
    
    // Convert lines that look like facts to bullet points
    const lines = content.split('\n');
    const formattedLines = lines.map(line => {
        line = line.trim();
        if (line.length > 0 && 
            !line.startsWith('•') && 
            !line.startsWith('-') &&
            !line.startsWith('According to') &&
            !line.startsWith('Based on') &&
            !line.startsWith('The uploaded') &&
            /[A-Z]/.test(line[0]) &&
            line.includes(':')) {
            return '• ' + line;
        }
        return line;
    });
    
    return formattedLines.join('\n');
}

// Append message to chat
function appendMessage(role, content, sources = null, pages = null, retrievalDetails = null) {
    const container = document.getElementById('chatContainer');
    const welcomeMsg = document.getElementById('welcomeMessage');
    if (welcomeMsg) welcomeMsg.remove();
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}-message`;
    
    // Format assistant answers
    let formattedContent = content;
    if (role === 'assistant') {
        formattedContent = formatAnswer(content);
    }
    
    let sourcesHtml = '';
    if (sources) {
        try {
            const sourcesList = typeof sources === 'string' ? JSON.parse(sources) : sources;
            const uniqueSources = [...new Map(sourcesList.map(s => [`${s.document}-${s.page}`, s])).values()];
            
            sourcesHtml = `
                <div class="sources-section">
                    <button class="sources-toggle" onclick="toggleSources(this)">
                        <i class="fa-solid fa-link sources-toggle-icon"></i>
                        <span class="sources-toggle-text">Sources (${uniqueSources.length})</span>
                        <i class="fa-solid fa-chevron-down sources-toggle-arrow"></i>
                    </button>
                    <div class="sources-content">
                        ${uniqueSources.slice(0, 3).map(s => `
                            <div class="source-item">
                                <i class="fa-solid fa-file-pdf source-icon"></i>
                                <span class="source-doc">${s.document}</span>
                                <span class="source-page">Page ${s.page}</span>
                            </div>
                        `).join('')}
                        ${uniqueSources.length > 3 ? `<div class="source-more">+${uniqueSources.length - 3} more</div>` : ''}
                    </div>
                </div>
            `;
        } catch (e) {
            console.error('Error parsing sources:', e);
        }
    }
    
    // Add confidence section for assistant messages
    let confidenceHtml = '';
    if (role === 'assistant' && sources) {
        const sourcesList = typeof sources === 'string' ? JSON.parse(sources) : sources;
        const confidence = calculateConfidence(sourcesList, content);
        const confidenceEmoji = confidence.level === 'high' ? '🟢' : confidence.level === 'medium' ? '🟡' : '🔴';
        confidenceHtml = `
            <div class="confidence-section">
                <span class="confidence-emoji">${confidenceEmoji}</span>
                <span class="confidence-text">${confidence.level.charAt(0).toUpperCase() + confidence.level.slice(1)} Confidence</span>
            </div>
        `;
    }
    
    // Add developer mode section if enabled
    let devModeHtml = '';
    // Developer mode is disabled by default - only show if explicitly enabled in settings
    if (role === 'assistant' && retrievalDetails && isDeveloperModeEnabled()) {
        devModeHtml = `
            <div class="dev-mode-section">
                <button class="collapsible" onclick="toggleCollapsible(this)">
                    <i class="fa-solid fa-gear"></i> Developer Mode
                </button>
                <div class="collapsible-content">
                    <p><strong>Vector Results:</strong> ${retrievalDetails.vector_count}</p>
                    <p><strong>BM25 Results:</strong> ${retrievalDetails.bm25_count}</p>
                    <p><strong>Hybrid Results:</strong> ${retrievalDetails.hybrid_count}</p>
                    <p><strong>RRF Results:</strong> ${retrievalDetails.rrf_count}</p>
                    <p><strong>Reranked:</strong> ${retrievalDetails.reranked_count}</p>
                    <p><strong>Sent to LLM:</strong> ${retrievalDetails.sent_to_llm}</p>
                    <p><strong>Response Time:</strong> ${retrievalDetails.response_time}s</p>
                </div>
            </div>
        `;
    }
    
    // Add action buttons for assistant messages
    let actionButtons = '';
    if (role === 'assistant') {
        actionButtons = `
            <div class="message-actions">
                <button class="action-btn" onclick="copyMessage(this)" title="Copy">
                    <i class="fa-solid fa-copy"></i>
                </button>
                <button class="action-btn" onclick="regenerateMessage()" title="Regenerate">
                    <i class="fa-solid fa-rotate"></i>
                </button>
            </div>
        `;
    }
    
    messageDiv.innerHTML = `
        <div class="message-content">
            ${actionButtons}
            <div class="message-text" id="messageText-${Date.now()}">${role === 'assistant' ? '' : formattedContent.replace(/\n/g, '<br>')}</div>
            ${confidenceHtml}
            ${sourcesHtml}
            ${devModeHtml}
        </div>
    `;
    
    container.appendChild(messageDiv);
    container.scrollTop = container.scrollHeight;
    
    // Apply typing effect for assistant messages
    if (role === 'assistant') {
        const textElement = messageDiv.querySelector('.message-text');
        typeText(textElement, formattedContent.replace(/\n/g, '<br>'));
        
        // Add suggested questions after typing completes
        setTimeout(() => {
            addSuggestedQuestions(content, sources);
        }, formattedContent.length * 10);
    } else {
        // Add suggested questions for user messages (if needed)
        if (role === 'assistant') {
            addSuggestedQuestions(content, sources);
        }
    }
}

// Typing effect for assistant responses
function typeText(element, text, index = 0) {
    if (index < text.length) {
        element.innerHTML = text.substring(0, index + 1);
        setTimeout(() => typeText(element, text, index + 1), 10);
    } else {
        element.innerHTML = text;
    }
}

// Toggle sources visibility
function toggleSources(button) {
    const content = button.nextElementSibling;
    const arrow = button.querySelector('.sources-toggle-arrow');
    
    if (content.style.display === 'none' || content.style.display === '') {
        content.style.display = 'block';
        arrow.style.transform = 'rotate(0deg)';
    } else {
        content.style.display = 'none';
        arrow.style.transform = 'rotate(-90deg)';
    }
}

// Calculate confidence based on sources and content
function calculateConfidence(sources, content) {
    if (!sources || sources.length === 0) {
        return { percentage: 0, level: 'low' };
    }
    
    let score = 50; // Base score
    
    // More sources = higher confidence
    score += Math.min(sources.length * 10, 30);
    
    // Check if answer contains specific numbers/dates (indicates factual answer)
    if (/\d+/.test(content)) {
        score += 10;
    }
    
    // Check if answer is not a generic "not found" response
    const lowerContent = content.toLowerCase();
    if (lowerContent.includes('not found') || 
        lowerContent.includes('do not contain') ||
        lowerContent.includes('insufficient information')) {
        score = 20;
    }
    
    // Determine level
    let level = 'medium';
    if (score >= 80) level = 'high';
    else if (score <= 40) level = 'low';
    
    return { percentage: Math.min(score, 95), level };
}

// Show loading indicator
function showLoading() {
    const container = document.getElementById('chatContainer');
    const loadingDiv = document.createElement('div');
    const loadingId = 'loading-' + Date.now();
    loadingDiv.id = loadingId;
    loadingDiv.className = 'message assistant-message';
    loadingDiv.innerHTML = `
        <div class="message-content">
            <div class="typing-indicator">
                <span class="typing-text">SearchX is thinking</span>
                <span class="typing-dots">
                    <span>.</span>
                    <span>.</span>
                    <span>.</span>
                </span>
            </div>
        </div>
    `;
    container.appendChild(loadingDiv);
    container.scrollTop = container.scrollHeight;
    return loadingId;
}

// Remove loading indicator
function removeLoading(loadingId) {
    const loadingDiv = document.getElementById(loadingId);
    if (loadingDiv) loadingDiv.remove();
}

// Generate title from first message
async function generateTitle(firstMessage) {
    try {
        const response = await fetch(`/api/conversations/${currentConversationId}/title`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ title: firstMessage.substring(0, 50) + '...' })
        });
        
        if (response.ok) {
            document.getElementById('chatTitle').textContent = firstMessage.substring(0, 30) + '...';
            loadConversations();
        }
    } catch (error) {
        console.error('Error generating title:', error);
    }
}

// Handle key press
function handleKeyPress(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

// Toggle collapsible
function toggleCollapsible(button) {
    const content = button.nextElementSibling;
    content.classList.toggle('show');
}

// Copy message
function copyMessage(button) {
    const messageText = button.closest('.message-content').querySelector('.message-text').textContent;
    navigator.clipboard.writeText(messageText).then(() => {
        const icon = button.querySelector('i');
        icon.className = 'fa-solid fa-check';
        setTimeout(() => {
            icon.className = 'fa-solid fa-copy';
        }, 2000);
    });
}

// Regenerate message
async function regenerateMessage() {
    if (!currentConversationId || conversationHistory.length < 2) return;
    
    const lastUserMessage = conversationHistory[conversationHistory.length - 2];
    if (!lastUserMessage || lastUserMessage.role !== 'user') return;
    
    // Remove last assistant message from UI and history
    conversationHistory.pop();
    const container = document.getElementById('chatContainer');
    if (container.lastChild) {
        container.removeChild(container.lastChild);
    }
    
    // Resend the last user message
    await sendMessageWithQuestion(lastUserMessage.message);
}

// Send message with specific question
async function sendMessageWithQuestion(question) {
    const input = document.getElementById('messageInput');
    input.value = question;
    await sendMessage();
}

// Add suggested questions
function addSuggestedQuestions(content, sources = null) {
    const container = document.getElementById('chatContainer');
    
    // Generate suggested questions based on content and sources
    const suggestions = generateSuggestions(content, sources);
    
    if (suggestions.length > 0) {
        const suggestionsDiv = document.createElement('div');
        suggestionsDiv.className = 'suggested-questions';
        suggestionsDiv.innerHTML = `
            ${suggestions.map(q => `
                <button class="suggested-question-pill" onclick="sendMessageWithQuestion('${q.replace(/'/g, "\\'")}')">${q}</button>
            `).join('')}
        `;
        container.appendChild(suggestionsDiv);
        container.scrollTop = container.scrollHeight;
    }
}

// Generate suggestions based on content and sources
function generateSuggestions(content, sources) {
    const suggestions = [];
    const lowerContent = content.toLowerCase();
    
    // Extract keywords from content
    const keywords = [];
    if (lowerContent.includes('leave')) keywords.push('leave');
    if (lowerContent.includes('salary') || lowerContent.includes('pay')) keywords.push('salary');
    if (lowerContent.includes('notice')) keywords.push('notice');
    if (lowerContent.includes('benefit') || lowerContent.includes('insurance')) keywords.push('benefit');
    if (lowerContent.includes('system') || lowerContent.includes('requirement')) keywords.push('system');
    if (lowerContent.includes('laptop') || lowerContent.includes('device')) keywords.push('laptop');
    if (lowerContent.includes('password') || lowerContent.includes('security')) keywords.push('password');
    if (lowerContent.includes('holiday') || lowerContent.includes('vacation')) keywords.push('holiday');
    
    // Generate questions based on keywords
    if (keywords.includes('leave')) {
        suggestions.push('How many casual leaves are allowed?');
        suggestions.push('Can unused leave be carried forward?');
        suggestions.push('What is the sick leave policy?');
    }
    
    if (keywords.includes('salary') || keywords.includes('pay')) {
        suggestions.push('What is the notice period?');
        suggestions.push('How is bonus calculated?');
        suggestions.push('When is salary credited?');
    }
    
    if (keywords.includes('notice')) {
        suggestions.push('What is the notice period for resignation?');
        suggestions.push('Can notice period be reduced?');
    }
    
    if (keywords.includes('benefit') || keywords.includes('insurance')) {
        suggestions.push('What health benefits are available?');
        suggestions.push('How do I enroll in insurance?');
        suggestions.push('What is covered under medical benefits?');
    }
    
    if (keywords.includes('system') || keywords.includes('requirement')) {
        suggestions.push('What are the hardware requirements?');
        suggestions.push('Which operating systems are supported?');
        suggestions.push('How do I request a laptop?');
    }
    
    if (keywords.includes('laptop') || keywords.includes('device')) {
        suggestions.push('How do I get a company laptop?');
        suggestions.push('What is the laptop replacement policy?');
        suggestions.push('Can I use my personal laptop?');
    }
    
    if (keywords.includes('password') || keywords.includes('security')) {
        suggestions.push('How do I reset my password?');
        suggestions.push('What are the password requirements?');
        suggestions.push('How do I enable two-factor authentication?');
    }
    
    if (keywords.includes('holiday') || keywords.includes('vacation')) {
        suggestions.push('What are the company holidays?');
        suggestions.push('How do I request time off?');
        suggestions.push('What is the vacation policy?');
    }
    
    // If no specific suggestions, generate from content
    if (suggestions.length === 0) {
        // Extract numbers and create questions
        const numberMatches = content.match(/\d+\s*(days|months|years|hours|percent|%)/gi);
        if (numberMatches) {
            suggestions.push(`Tell me more about ${numberMatches[0]}`);
        }
        
        // Extract policy terms
        const terms = content.match(/(policy|rule|guideline|requirement|procedure|process)/gi);
        if (terms) {
            suggestions.push(`What are the ${terms[0]} details?`);
        }
    }
    
    // If still no suggestions, add generic ones
    if (suggestions.length === 0) {
        suggestions.push('Tell me more about this topic');
        suggestions.push('What are the key points?');
        suggestions.push('Is there any exception to this?');
    }
    
    // Remove duplicates and limit to 3
    return [...new Set(suggestions)].slice(0, 3);
}
