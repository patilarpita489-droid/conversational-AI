/**
 * ============================================================================
 * ZENO AI ASSISTANT - FRONTEND CONTROLLER (v2.0)
 * Pure Vanilla JavaScript Application Logic with Gemini 3.5 Flash Integration
 * ============================================================================
 */

(function () {
    'use strict';

    // ------------------------------------------------------------------------
    // 1. Application Configuration & State
    // ------------------------------------------------------------------------
    const isHostedLocally = window.location.protocol.startsWith('http');
    const defaultApiUrl = isHostedLocally 
        ? `${window.location.origin}/api/chat`
        : 'http://127.0.0.1:5000/api/chat';
        
    const defaultHealthUrl = isHostedLocally
        ? `${window.location.origin}/api/health`
        : 'http://127.0.0.1:5000/api/health';

    const CONFIG = {
        STORAGE_KEY_CHATS: 'zeno_ai_conversations_v2',
        STORAGE_KEY_ACTIVE: 'zeno_ai_active_chat_id',
        STORAGE_KEY_SETTINGS: 'zeno_ai_settings_v2',
        DEFAULT_API_URL: defaultApiUrl,
        DEFAULT_HEALTH_URL: defaultHealthUrl,
        MAX_HISTORY_CONTEXT_ITEMS: 12,
    };

    const SYSTEM_PERSONAS = {
        default: "You are Zeno AI, a helpful, modern, intelligent, and friendly AI assistant powered by Google Gemini.",
        developer: "You are Zeno AI, acting as an expert Software Architect and Senior Engineer. Provide precise, clean code, architectural best practices, performance considerations, and concise technical explanations.",
        concise: "You are Zeno AI. Give direct, concise, factual answers with no fluff or filler.",
        creative: "You are Zeno AI, a creative innovation strategist. Provide inventive ideas, bold concepts, and engaging explanations."
    };

    const state = {
        conversations: [],
        activeChatId: null,
        isGenerating: false,
        backendOnline: false,
        activeModel: 'Gemini 3.5 Flash',
        settings: {
            apiUrl: CONFIG.DEFAULT_API_URL,
            persona: 'default'
        }
    };

    // ------------------------------------------------------------------------
    // 2. DOM Elements Cache
    // ------------------------------------------------------------------------
    const DOM = {
        // Layout & Navigation
        appLayout: document.getElementById('appLayout'),
        sidebar: document.getElementById('sidebar'),
        sidebarBackdrop: document.getElementById('sidebarBackdrop'),
        mobileMenuBtn: document.getElementById('mobileMenuBtn'),
        closeSidebarBtn: document.getElementById('closeSidebarBtn'),

        // Sidebar Actions & History
        newChatBtn: document.getElementById('newChatBtn'),
        searchChatsInput: document.getElementById('searchChatsInput'),
        clearSearchBtn: document.getElementById('clearSearchBtn'),
        chatHistoryList: document.getElementById('chatHistoryList'),
        historyCount: document.getElementById('historyCount'),
        settingsBtn: document.getElementById('settingsBtn'),

        // Chat Header
        activeChatTitle: document.getElementById('activeChatTitle'),
        headerModelName: document.getElementById('headerModelName'),
        backendStatusPill: document.getElementById('backendStatusPill'),
        statusDot: document.getElementById('statusDot'),
        statusText: document.getElementById('statusText'),
        exportChatBtn: document.getElementById('exportChatBtn'),
        clearCurrentChatBtn: document.getElementById('clearCurrentChatBtn'),

        // Chat Body
        chatMessagesScroll: document.getElementById('chatMessagesScroll'),
        welcomeScreen: document.getElementById('welcomeScreen'),
        messagesFeed: document.getElementById('messagesFeed'),
        thinkingIndicator: document.getElementById('thinkingIndicator'),
        suggestionCards: document.querySelectorAll('.suggestion-card'),

        // Chat Input Form
        chatForm: document.getElementById('chatForm'),
        messageInput: document.getElementById('messageInput'),
        clearInputBtn: document.getElementById('clearInputBtn'),
        sendBtn: document.getElementById('sendBtn'),
        charCount: document.getElementById('charCount'),

        // Settings Modal
        settingsModal: document.getElementById('settingsModal'),
        closeSettingsBtn: document.getElementById('closeSettingsBtn'),
        backendUrlInput: document.getElementById('backendUrlInput'),
        personaSelect: document.getElementById('personaSelect'),
        testBackendBtn: document.getElementById('testBackendBtn'),
        testResultText: document.getElementById('testResultText'),
        clearAllHistoryBtn: document.getElementById('clearAllHistoryBtn'),
        saveSettingsBtn: document.getElementById('saveSettingsBtn'),

        // Toast Container
        toastContainer: document.getElementById('toastContainer')
    };

    // ------------------------------------------------------------------------
    // 3. Storage & Initialization
    // ------------------------------------------------------------------------
    function init() {
        loadSettings();
        loadConversations();
        bindEvents();
        checkBackendHealth();

        // If no active conversation exists, create a fresh one
        if (!state.activeChatId || !getConversationById(state.activeChatId)) {
            createNewConversation(false);
        } else {
            renderActiveConversation();
        }

        renderHistorySidebar();
    }

    function loadSettings() {
        try {
            const savedSettings = localStorage.getItem(CONFIG.STORAGE_KEY_SETTINGS);
            if (savedSettings) {
                state.settings = Object.assign(state.settings, JSON.parse(savedSettings));
            }
        } catch (e) {
            console.error('Error loading settings from storage:', e);
        }

        if (DOM.backendUrlInput) DOM.backendUrlInput.value = state.settings.apiUrl;
        if (DOM.personaSelect) DOM.personaSelect.value = state.settings.persona || 'default';
    }

    function saveSettings() {
        try {
            localStorage.setItem(CONFIG.STORAGE_KEY_SETTINGS, JSON.stringify(state.settings));
        } catch (e) {
            console.error('Error saving settings to storage:', e);
        }
    }

    function loadConversations() {
        try {
            const stored = localStorage.getItem(CONFIG.STORAGE_KEY_CHATS);
            if (stored) {
                state.conversations = JSON.parse(stored);
            }
            state.activeChatId = localStorage.getItem(CONFIG.STORAGE_KEY_ACTIVE);
        } catch (e) {
            console.error('Error loading conversations from storage:', e);
            state.conversations = [];
        }
    }

    function saveConversations() {
        try {
            localStorage.setItem(CONFIG.STORAGE_KEY_CHATS, JSON.stringify(state.conversations));
            if (state.activeChatId) {
                localStorage.setItem(CONFIG.STORAGE_KEY_ACTIVE, state.activeChatId);
            }
        } catch (e) {
            console.error('Error saving conversations to storage:', e);
        }
    }

    function getConversationById(id) {
        return state.conversations.find(function (c) { return c.id === id; });
    }

    // ------------------------------------------------------------------------
    // 4. Conversation Management
    // ------------------------------------------------------------------------
    function createNewConversation(shouldSwitch) {
        if (shouldSwitch === undefined) shouldSwitch = true;

        const newId = 'chat_' + Date.now() + '_' + Math.random().toString(36).substr(2, 6);
        const newChat = {
            id: newId,
            title: 'New Conversation',
            createdAt: new Date().toISOString(),
            messages: []
        };

        state.conversations.unshift(newChat);
        saveConversations();

        if (shouldSwitch) {
            switchConversation(newId);
        }

        return newChat;
    }

    function switchConversation(id) {
        state.activeChatId = id;
        saveConversations();
        renderActiveConversation();
        renderHistorySidebar();
        closeMobileSidebar();
    }

    function deleteConversation(id, event) {
        if (event) event.stopPropagation();

        const index = state.conversations.findIndex(function (c) { return c.id === id; });
        if (index === -1) return;

        state.conversations.splice(index, 1);
        showToast('Conversation deleted', 'info');

        if (state.activeChatId === id) {
            if (state.conversations.length > 0) {
                state.activeChatId = state.conversations[0].id;
            } else {
                createNewConversation(false);
            }
        }

        saveConversations();
        renderActiveConversation();
        renderHistorySidebar();
    }

    function renameConversation(id, event) {
        if (event) event.stopPropagation();

        const conv = getConversationById(id);
        if (!conv) return;

        const currentTitle = conv.title || 'New Conversation';
        const newTitle = prompt('Enter a new title for this conversation:', currentTitle);
        if (newTitle !== null && newTitle.trim()) {
            conv.title = newTitle.trim();
            saveConversations();
            renderActiveConversation();
            renderHistorySidebar();
            showToast('Conversation renamed', 'success');
        }
    }

    function clearAllConversations() {
        if (confirm('Are you sure you want to delete all chat conversations? This action cannot be undone.')) {
            state.conversations = [];
            state.activeChatId = null;
            localStorage.removeItem(CONFIG.STORAGE_KEY_CHATS);
            localStorage.removeItem(CONFIG.STORAGE_KEY_ACTIVE);
            createNewConversation(true);
            renderHistorySidebar();
            closeSettingsModal();
            showToast('All conversation history has been cleared', 'info');
        }
    }

    // ------------------------------------------------------------------------
    // 5. Rendering Functions
    // ------------------------------------------------------------------------
    function renderActiveConversation() {
        const conv = getConversationById(state.activeChatId);
        DOM.messagesFeed.innerHTML = '';

        if (!conv || conv.messages.length === 0) {
            DOM.welcomeScreen.style.display = 'flex';
            DOM.activeChatTitle.textContent = 'New Conversation';
        } else {
            DOM.welcomeScreen.style.display = 'none';
            DOM.activeChatTitle.textContent = conv.title || 'Conversation';

            conv.messages.forEach(function (msg) {
                appendMessageToDOM(msg.role, msg.text, msg.timestamp, false, msg.intent);
            });
            scrollToBottom();
        }
    }

    function renderHistorySidebar(searchQuery) {
        if (searchQuery === undefined) searchQuery = '';
        const query = searchQuery.trim().toLowerCase();

        DOM.chatHistoryList.innerHTML = '';

        const filtered = state.conversations.filter(function (c) {
            if (!query) return true;
            const titleMatch = (c.title || '').toLowerCase().indexOf(query) !== -1;
            const msgMatch = c.messages.some(function (m) {
                return (m.text || '').toLowerCase().indexOf(query) !== -1;
            });
            return titleMatch || msgMatch;
        });

        DOM.historyCount.textContent = state.conversations.length;

        if (filtered.length === 0) {
            const emptyEl = document.createElement('div');
            emptyEl.className = 'empty-history-msg';
            emptyEl.textContent = query ? 'No matching conversations' : 'No conversations yet';
            DOM.chatHistoryList.appendChild(emptyEl);
            return;
        }

        filtered.forEach(function (chat) {
            const item = document.createElement('div');
            item.className = 'history-item' + (chat.id === state.activeChatId ? ' active' : '');
            item.setAttribute('data-id', chat.id);

            item.innerHTML = [
                '<div class="history-item-left">',
                '  <svg class="history-item-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
                '  <span class="history-item-title">' + escapeHTML(chat.title || 'New Conversation') + '</span>',
                '</div>',
                '<div class="history-item-actions">',
                '  <button class="history-action-btn rename-btn" title="Rename"><svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg></button>',
                '  <button class="history-action-btn delete-btn" title="Delete"><svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg></button>',
                '</div>'
            ].join('');

            // Click item to switch
            item.addEventListener('click', function () {
                switchConversation(chat.id);
            });

            // Rename button
            const renameBtn = item.querySelector('.rename-btn');
            renameBtn.addEventListener('click', function (e) {
                renameConversation(chat.id, e);
            });

            // Delete button
            const deleteBtn = item.querySelector('.delete-btn');
            deleteBtn.addEventListener('click', function (e) {
                deleteConversation(chat.id, e);
            });

            DOM.chatHistoryList.appendChild(item);
        });
    }

    // ------------------------------------------------------------------------
    // 6. Message Rendering & Markdown Code Formatting
    // ------------------------------------------------------------------------
    function formatIntentLabel(intent) {
        if (!intent || intent === 'general') return '';
        const map = {
            code_generation: '⚡ Code',
            code_debug: '🐞 Debug',
            explanation: '💡 Concept',
            creative: '✨ Creative',
            reasoning: '🧠 Reasoning',
            casual: '👋 Chat'
        };
        return map[intent] || intent;
    }

    function appendMessageToDOM(role, rawText, timestamp, isError, intent) {
        DOM.welcomeScreen.style.display = 'none';

        const row = document.createElement('div');
        row.className = 'message-row ' + (role === 'user' ? 'user-row' : 'assistant-row');

        const formattedTime = timestamp ? new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : '';
        const intentLabel = formatIntentLabel(intent);

        if (role === 'user') {
            row.innerHTML = [
                '<div class="message-bubble">',
                '  <div class="message-text">' + escapeHTML(rawText) + '</div>',
                '  <div class="message-footer">',
                '    <span>' + formattedTime + '</span>',
                '  </div>',
                '</div>'
            ].join('');
        } else {
            const errorClass = isError ? ' error-bubble' : '';
            const parsedHTML = isError ? escapeHTML(rawText) : parseMarkdown(rawText);
            const intentBadgeHtml = intentLabel ? '<span class="msg-intent-badge">' + escapeHTML(intentLabel) + '</span>' : '';

            row.innerHTML = [
                '<div class="ai-avatar-badge">',
                '  <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2L2 7L12 12L22 7L12 2Z"/></svg>',
                '</div>',
                '<div class="message-bubble' + errorClass + '">',
                '  <div class="message-text">' + parsedHTML + '</div>',
                '  <div class="message-footer">',
                '    <span>' + formattedTime + '</span>',
                     intentBadgeHtml,
                '    <button class="msg-copy-btn" title="Copy response">Copy</button>',
                '  </div>',
                '</div>'
            ].join('');

            // Attach copy event to message copy button
            const copyBtn = row.querySelector('.msg-copy-btn');
            if (copyBtn) {
                copyBtn.addEventListener('click', function () {
                    copyToClipboard(rawText);
                    copyBtn.textContent = 'Copied!';
                    setTimeout(function () { copyBtn.textContent = 'Copy'; }, 2000);
                });
            }

            // Attach copy events to code block headers
            attachCodeBlockCopyEvents(row);
        }

        DOM.messagesFeed.appendChild(row);
        scrollToBottom();
    }

    function attachCodeBlockCopyEvents(container) {
        const copyBtns = container.querySelectorAll('.copy-code-btn');
        copyBtns.forEach(function (btn) {
            btn.addEventListener('click', function () {
                const codePre = btn.closest('.code-block-wrapper').querySelector('.code-pre code');
                if (codePre) {
                    copyToClipboard(codePre.innerText);
                    btn.classList.add('copied');
                    btn.innerHTML = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg> Copied!';
                    setTimeout(function () {
                        btn.classList.remove('copied');
                        btn.innerHTML = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/></svg> Copy code';
                    }, 2000);
                }
            });
        });
    }

    /**
     * Enhanced, secure Markdown Formatter.
     * Parses fenced code blocks, tables, headings, ordered/unordered lists, blockquotes, inline code, bold, italic, and links.
     */
    function parseMarkdown(text) {
        if (!text) return '';

        // 1. Extract fenced code blocks first to protect from formatting
        const codeBlocks = [];
        let html = text.replace(/```([a-zA-Z0-9_\-\+]*)\n([\s\S]*?)```/g, function (match, lang, code) {
            const index = codeBlocks.length;
            const cleanLang = (lang || 'code').trim().toLowerCase();
            const escapedCode = escapeHTML(code.replace(/\n$/, ''));
            const blockHtml = [
                '<div class="code-block-wrapper">',
                '  <div class="code-header">',
                '    <span class="code-lang">' + cleanLang + '</span>',
                '    <button class="copy-code-btn" title="Copy code">',
                '      <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/></svg> Copy code',
                '    </button>',
                '  </div>',
                '  <pre class="code-pre"><code>' + escapedCode + '</code></pre>',
                '</div>'
            ].join('');
            codeBlocks.push(blockHtml);
            return '@@CODE_BLOCK_' + index + '@@';
        });

        // 2. Extract markdown tables before escaping
        const tableBlocks = [];
        html = html.replace(/((?:^|\n)\|[^\n]+\|\n\|[\s\-:|]+\|\n(?:\|[^\n]+\|\n?)+)/g, function (match, tableText) {
            const index = tableBlocks.length;
            const rows = tableText.trim().split('\n').map(function(r) { return r.trim(); }).filter(Boolean);
            if (rows.length < 2) return match;

            const parseRow = function(rowStr) {
                return rowStr.replace(/^\||\|$/g, '').split('|').map(function(cell) { return cell.trim(); });
            };

            const headerCells = parseRow(rows[0]);
            let tableHtml = '<div class="table-container"><table class="md-table"><thead><tr>';
            headerCells.forEach(function(th) {
                tableHtml += '<th>' + escapeHTML(th) + '</th>';
            });
            tableHtml += '</tr></thead><tbody>';

            for (let i = 2; i < rows.length; i++) {
                const cells = parseRow(rows[i]);
                tableHtml += '<tr>';
                cells.forEach(function(td) {
                    tableHtml += '<td>' + escapeHTML(td) + '</td>';
                });
                tableHtml += '</tr>';
            }
            tableHtml += '</tbody></table></div>';
            tableBlocks.push(tableHtml);
            return '\n\n@@TABLE_BLOCK_' + index + '@@\n\n';
        });

        // 3. Escape regular text
        html = escapeHTML(html);

        // 4. Headings
        html = html.replace(/^####\s+(.*)$/gm, '<h4 class="md-h4">$1</h4>');
        html = html.replace(/^###\s+(.*)$/gm, '<h3 class="md-h3">$1</h3>');
        html = html.replace(/^##\s+(.*)$/gm, '<h2 class="md-h2">$1</h2>');
        html = html.replace(/^#\s+(.*)$/gm, '<h1 class="md-h1">$1</h1>');

        // 5. Horizontal rule
        html = html.replace(/^(?:---|\*\*\*|___)$/gm, '<hr class="md-hr">');

        // 6. Inline code
        html = html.replace(/`([^`]+)`/g, '<code class="inline-code">$1</code>');

        // 7. Bold & Italic
        html = html.replace(/\*\*\*([^*]+)\*\*\*/g, '<strong><em>$1</em></strong>');
        html = html.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
        html = html.replace(/__([^_]+)__/g, '<strong>$1</strong>');
        html = html.replace(/\*([^*]+)\*/g, '<em>$1</em>');
        html = html.replace(/_([^_]+)_/g, '<em>$1</em>');

        // 8. Links
        html = html.replace(/\[([^\]]+)\]\((https?:\/\/[^\s\)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');

        // 9. Blockquotes
        html = html.replace(/^&gt;\s?(.*)$/gm, '<blockquote>$1</blockquote>');

        // 10. Lists (Unordered and Ordered)
        html = html.replace(/(?:^[\*\-]\s+.*$\n?)+/gm, function(listBlock) {
            const items = listBlock.trim().split('\n').map(function(item) {
                return '<li>' + item.replace(/^[\*\-]\s+/, '') + '</li>';
            }).join('');
            return '<ul>' + items + '</ul>\n';
        });

        html = html.replace(/(?:^\d+\.\s+.*$\n?)+/gm, function(listBlock) {
            const items = listBlock.trim().split('\n').map(function(item) {
                return '<li>' + item.replace(/^\d+\.\s+/, '') + '</li>';
            }).join('');
            return '<ol>' + items + '</ol>\n';
        });

        // 11. Paragraphs
        const paragraphs = html.split(/\n\n+/);
        html = paragraphs.map(function (para) {
            para = para.trim();
            if (!para) return '';
            if (
                para.startsWith('@@CODE_BLOCK_') ||
                para.startsWith('@@TABLE_BLOCK_') ||
                para.startsWith('<h') ||
                para.startsWith('<ul>') ||
                para.startsWith('<ol>') ||
                para.startsWith('<blockquote>') ||
                para.startsWith('<hr')
            ) {
                return para;
            }
            return '<p>' + para.replace(/\n/g, '<br>') + '</p>';
        }).join('');

        // 12. Restore Tables & Code Blocks
        tableBlocks.forEach(function (block, idx) {
            html = html.replace('@@TABLE_BLOCK_' + idx + '@@', block);
            html = html.replace('<p>@@TABLE_BLOCK_' + idx + '@@</p>', block);
        });

        codeBlocks.forEach(function (block, idx) {
            html = html.replace('@@CODE_BLOCK_' + idx + '@@', block);
            html = html.replace('<p>@@CODE_BLOCK_' + idx + '@@</p>', block);
        });

        return html;
    }

    function escapeHTML(str) {
        if (!str) return '';
        return str
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#039;');
    }

    function scrollToBottom() {
        requestAnimationFrame(function () {
            DOM.chatMessagesScroll.scrollTop = DOM.chatMessagesScroll.scrollHeight;
        });
    }

    // ------------------------------------------------------------------------
    // 7. Chat Submission & Backend API Interaction
    // ------------------------------------------------------------------------
    async function handleSendMessage(customPrompt) {
        const text = (customPrompt !== undefined ? customPrompt : DOM.messageInput.value).trim();
        if (!text || state.isGenerating) return;

        // Ensure active conversation
        let conv = getConversationById(state.activeChatId);
        if (!conv) {
            conv = createNewConversation(true);
        }

        // Auto-generate conversation title from the first message
        if (conv.messages.length === 0) {
            conv.title = text.length > 35 ? text.substring(0, 35) + '...' : text;
            DOM.activeChatTitle.textContent = conv.title;
        }

        const now = new Date().toISOString();

        // 1. Add User Message to conversation & DOM
        const userMsg = { role: 'user', text: text, timestamp: now };
        conv.messages.push(userMsg);
        saveConversations();
        renderHistorySidebar();
        appendMessageToDOM('user', text, now, false);

        // Reset input area
        DOM.messageInput.value = '';
        adjustTextareaHeight();
        updateCharCount();

        // 2. Set UI to Loading State
        setGeneratingState(true);

        // Build multi-turn context (last N messages)
        const historyContext = conv.messages.slice(-CONFIG.MAX_HISTORY_CONTEXT_ITEMS, -1).map(function (m) {
            return { role: m.role, text: m.text };
        });

        // Determine System Persona
        const systemInstruction = SYSTEM_PERSONAS[state.settings.persona] || SYSTEM_PERSONAS.default;

        try {
            // 3. Send request to Flask REST API
            const response = await fetch(state.settings.apiUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify({
                    message: text,
                    history: historyContext,
                    system_instruction: systemInstruction
                })
            });

            const data = await response.json().catch(function () { return {}; });

            if (!response.ok) {
                const errorMsg = data.error || ('Server returned HTTP ' + response.status + '. Please check your backend.');
                throw new Error(errorMsg);
            }

            if (!data.response) {
                throw new Error('Received empty response from the AI server.');
            }

            // 4. Append AI response
            const aiTime = new Date().toISOString();
            const aiMsg = { 
                role: 'assistant', 
                text: data.response, 
                timestamp: aiTime,
                intent: data.intent || null 
            };
            conv.messages.push(aiMsg);
            saveConversations();
            appendMessageToDOM('assistant', data.response, aiTime, false, data.intent);

            // Update model display if returned
            if (data.model) {
                updateModelDisplay(data.model);
            }

            setBackendStatus(true);
        } catch (err) {
            console.error('Chat request error:', err);
            const friendlyError = err.message || 'Sorry, something went wrong. Please check your backend connection and try again.';
            appendMessageToDOM('assistant', friendlyError, new Date().toISOString(), true);
            showToast('Failed to get response: ' + friendlyError, 'error');
            setBackendStatus(false);
        } finally {
            setGeneratingState(false);
            DOM.messageInput.focus();
        }
    }

    function setGeneratingState(isBusy) {
        state.isGenerating = isBusy;
        DOM.sendBtn.disabled = isBusy;
        DOM.messageInput.disabled = isBusy;

        const sendIcon = DOM.sendBtn.querySelector('.send-icon');
        const spinner = DOM.sendBtn.querySelector('.spinner');

        if (isBusy) {
            DOM.thinkingIndicator.style.display = 'flex';
            if (sendIcon) sendIcon.style.display = 'none';
            if (spinner) spinner.style.display = 'inline-block';
            scrollToBottom();
        } else {
            DOM.thinkingIndicator.style.display = 'none';
            if (sendIcon) sendIcon.style.display = 'block';
            if (spinner) spinner.style.display = 'none';
        }
    }

    function formatModelDisplayName(modelStr) {
        if (!modelStr) return 'Gemini 3.5 Flash';
        if (modelStr.includes('3.5-flash')) return 'Gemini 3.5 Flash';
        if (modelStr.includes('2.5-flash')) return 'Gemini 2.5 Flash';
        if (modelStr.includes('2.0-flash')) return 'Gemini 2.0 Flash';
        if (modelStr.includes('1.5-flash')) return 'Gemini 1.5 Flash';
        if (modelStr.includes('1.5-pro')) return 'Gemini 1.5 Pro';
        return modelStr;
    }

    function updateModelDisplay(modelName) {
        const formatted = formatModelDisplayName(modelName);
        state.activeModel = formatted;
        if (DOM.headerModelName) {
            DOM.headerModelName.textContent = formatted;
        }
    }

    // ------------------------------------------------------------------------
    // 8. Health & Backend Status Check
    // ------------------------------------------------------------------------
    async function checkBackendHealth() {
        const healthUrl = state.settings.apiUrl.replace(/\/chat\/?$/, '/health');
        try {
            const res = await fetch(healthUrl, { method: 'GET' });
            if (res.ok) {
                const data = await res.json().catch(function () { return {}; });
                const model = data.gemini ? (data.gemini.primary_model || data.gemini.model) : null;
                if (model) updateModelDisplay(model);
                setBackendStatus(true, state.activeModel + ' Online');
            } else {
                setBackendStatus(false, 'Server Error');
            }
        } catch (e) {
            setBackendStatus(false, 'Backend Offline');
        }
    }

    function setBackendStatus(isOnline, label) {
        state.backendOnline = isOnline;
        if (isOnline) {
            DOM.statusDot.className = 'pulse-dot online';
            DOM.statusText.textContent = label || 'Gemini Online';
            DOM.backendStatusPill.style.borderColor = 'rgba(16, 185, 129, 0.3)';
        } else {
            DOM.statusDot.className = 'pulse-dot offline';
            DOM.statusText.textContent = label || 'Backend Offline';
            DOM.backendStatusPill.style.borderColor = 'rgba(239, 68, 68, 0.3)';
        }
    }

    // ------------------------------------------------------------------------
    // 9. Utilities: Clipboard, Export, Textarea Autosize, Toasts
    // ------------------------------------------------------------------------
    function copyToClipboard(text) {
        if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(text).then(function () {
                showToast('Copied to clipboard!', 'success');
            }).catch(function () {
                fallbackCopy(text);
            });
        } else {
            fallbackCopy(text);
        }
    }

    function fallbackCopy(text) {
        const textArea = document.createElement('textarea');
        textArea.value = text;
        textArea.style.position = 'fixed';
        textArea.style.opacity = '0';
        document.body.appendChild(textArea);
        textArea.select();
        try {
            document.execCommand('copy');
            showToast('Copied to clipboard!', 'success');
        } catch (err) {
            showToast('Failed to copy text', 'error');
        }
        document.body.removeChild(textArea);
    }

    function showToast(message, type) {
        if (!DOM.toastContainer) return;
        type = type || 'info';

        const toast = document.createElement('div');
        toast.className = 'toast toast-' + type;

        const iconSvg = type === 'success'
            ? '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="#10b981" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>'
            : type === 'error'
            ? '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="#ef4444" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>'
            : '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="#818cf8" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>';

        toast.innerHTML = iconSvg + '<span>' + escapeHTML(message) + '</span>';
        DOM.toastContainer.appendChild(toast);

        setTimeout(function () {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(10px)';
            setTimeout(function () {
                if (toast.parentNode) toast.parentNode.removeChild(toast);
            }, 300);
        }, 3200);
    }

    function exportCurrentChat() {
        const conv = getConversationById(state.activeChatId);
        if (!conv || conv.messages.length === 0) {
            showToast('No messages to export', 'info');
            return;
        }

        let mdContent = '# ' + (conv.title || 'Zeno AI Conversation') + '\n';
        mdContent += '*Exported on: ' + new Date().toLocaleString() + '*\n\n---\n\n';

        conv.messages.forEach(function (msg) {
            const author = msg.role === 'user' ? '### 👤 User' : '### 🤖 Zeno AI';
            mdContent += author + ' (' + new Date(msg.timestamp).toLocaleTimeString() + ')\n\n';
            mdContent += msg.text + '\n\n---\n\n';
        });

        const blob = new Blob([mdContent], { type: 'text/markdown;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = (conv.title || 'chat').replace(/[^a-zA-Z0-9_-]/g, '_') + '.md';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        showToast('Chat exported as Markdown file', 'success');
    }

    function adjustTextareaHeight() {
        DOM.messageInput.style.height = 'auto';
        DOM.messageInput.style.height = Math.min(DOM.messageInput.scrollHeight, 200) + 'px';
    }

    function updateCharCount() {
        const len = DOM.messageInput.value.length;
        DOM.charCount.textContent = len + ' / 6000';
    }

    function openMobileSidebar() {
        DOM.sidebar.classList.add('open');
        DOM.sidebarBackdrop.classList.add('active');
    }

    function closeMobileSidebar() {
        DOM.sidebar.classList.remove('open');
        DOM.sidebarBackdrop.classList.remove('active');
    }

    function openSettingsModal() {
        DOM.backendUrlInput.value = state.settings.apiUrl;
        DOM.personaSelect.value = state.settings.persona;
        DOM.testResultText.textContent = '';
        DOM.testResultText.className = 'test-result-text';
        DOM.settingsModal.style.display = 'flex';
    }

    function closeSettingsModal() {
        DOM.settingsModal.style.display = 'none';
    }

    // ------------------------------------------------------------------------
    // 10. Event Listeners
    // ------------------------------------------------------------------------
    function bindEvents() {
        // Form Submission
        DOM.chatForm.addEventListener('submit', function (e) {
            e.preventDefault();
            handleSendMessage();
        });

        // Textarea Input & Keyboard Shortcuts
        DOM.messageInput.addEventListener('input', function () {
            adjustTextareaHeight();
            updateCharCount();
        });

        DOM.messageInput.addEventListener('keydown', function (e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSendMessage();
            }
        });

        // Global Keyboard Shortcut (Ctrl+K / Cmd+K for New Chat)
        document.addEventListener('keydown', function (e) {
            if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
                e.preventDefault();
                createNewConversation(true);
                DOM.messageInput.focus();
                showToast('Started new conversation', 'info');
            }
        });

        // Clear input button
        DOM.clearInputBtn.addEventListener('click', function () {
            DOM.messageInput.value = '';
            adjustTextareaHeight();
            updateCharCount();
            DOM.messageInput.focus();
        });

        // New Chat Button
        DOM.newChatBtn.addEventListener('click', function () {
            createNewConversation(true);
            DOM.messageInput.focus();
        });

        // Search Chats Input
        DOM.searchChatsInput.addEventListener('input', function (e) {
            const val = e.target.value;
            DOM.clearSearchBtn.style.display = val ? 'flex' : 'none';
            renderHistorySidebar(val);
        });

        DOM.clearSearchBtn.addEventListener('click', function () {
            DOM.searchChatsInput.value = '';
            DOM.clearSearchBtn.style.display = 'none';
            renderHistorySidebar('');
            DOM.searchChatsInput.focus();
        });

        // Suggestion Cards click
        DOM.suggestionCards.forEach(function (card) {
            card.addEventListener('click', function () {
                const prompt = card.getAttribute('data-prompt');
                if (prompt) {
                    handleSendMessage(prompt);
                }
            });
        });

        // Header Actions
        DOM.exportChatBtn.addEventListener('click', exportCurrentChat);

        DOM.clearCurrentChatBtn.addEventListener('click', function () {
            const conv = getConversationById(state.activeChatId);
            if (conv && conv.messages.length > 0) {
                if (confirm('Clear messages in this conversation?')) {
                    conv.messages = [];
                    conv.title = 'New Conversation';
                    saveConversations();
                    renderActiveConversation();
                    renderHistorySidebar();
                    showToast('Current conversation cleared', 'info');
                }
            }
        });

        // Mobile drawer handlers
        DOM.mobileMenuBtn.addEventListener('click', openMobileSidebar);
        DOM.closeSidebarBtn.addEventListener('click', closeMobileSidebar);
        DOM.sidebarBackdrop.addEventListener('click', closeMobileSidebar);

        // Settings Modal
        DOM.settingsBtn.addEventListener('click', openSettingsModal);
        DOM.closeSettingsBtn.addEventListener('click', closeSettingsModal);

        DOM.settingsModal.addEventListener('click', function (e) {
            if (e.target === DOM.settingsModal) closeSettingsModal();
        });

        DOM.saveSettingsBtn.addEventListener('click', function () {
            const newUrl = DOM.backendUrlInput.value.trim();
            const newPersona = DOM.personaSelect.value;
            if (newUrl) state.settings.apiUrl = newUrl;
            state.settings.persona = newPersona;
            saveSettings();
            closeSettingsModal();
            checkBackendHealth();
            showToast('Settings saved successfully', 'success');
        });

        DOM.testBackendBtn.addEventListener('click', async function () {
            const testUrl = (DOM.backendUrlInput.value.trim() || state.settings.apiUrl).replace(/\/chat\/?$/, '/health');
            DOM.testResultText.textContent = 'Testing connection...';
            DOM.testResultText.className = 'test-result-text';

            try {
                const res = await fetch(testUrl, { method: 'GET' });
                if (res.ok) {
                    const data = await res.json().catch(function () { return {}; });
                    DOM.testResultText.textContent = 'Connected: ' + (data.service || 'Flask Backend');
                    DOM.testResultText.className = 'test-result-text success';
                } else {
                    DOM.testResultText.textContent = 'HTTP Error: ' + res.status;
                    DOM.testResultText.className = 'test-result-text error';
                }
            } catch (err) {
                DOM.testResultText.textContent = 'Failed to connect. Is Flask running?';
                DOM.testResultText.className = 'test-result-text error';
            }
        });

        DOM.clearAllHistoryBtn.addEventListener('click', clearAllConversations);
    }

    // Initialize application when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
