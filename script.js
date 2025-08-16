// AI Quick Clip Generator - Frontend JavaScript

class VideoGenerator {
    constructor() {
        this.selectedStyle = 'photorealistic';
        this.history = this.loadHistory();
        this.currentVideo = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.renderHistory();
        // Select default style
        const defaultStyle = document.querySelector('.style-option[data-style="photorealistic"]');
        if (defaultStyle) {
            this.selectStyle(defaultStyle);
        }
    }

    bindEvents() {
        // Style selection
        document.querySelectorAll('.style-option').forEach(option => {
            option.addEventListener('click', (e) => {
                this.selectStyle(e.currentTarget);
            });
        });

        // Generate button
        document.getElementById('generateBtn').addEventListener('click', () => {
            this.generateVideo();
        });

        // Download button
        document.getElementById('downloadBtn').addEventListener('click', () => {
            this.downloadVideo();
        });
    }

    selectStyle(selectedElement) {
        // Remove active class from all options
        document.querySelectorAll('.style-option').forEach(option => {
            option.classList.remove('border-purple-500', 'bg-purple-50');
            option.classList.add('border-gray-200');
        });

        // Add active class to selected option
        selectedElement.classList.remove('border-gray-200');
        selectedElement.classList.add('border-purple-500', 'bg-purple-50');

        // Store selected style
        this.selectedStyle = selectedElement.dataset.style;
    }

    async generateVideo() {
        const prompt = document.getElementById('prompt').value.trim();
        
        if (!prompt) {
            this.showNotification('Please enter a description for your video', 'error');
            return;
        }

        try {
            this.showProgress(true);
            this.disableGenerateButton(true);

            // Call the MCP backend service
            const response = await fetch('/api/generate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    prompt: prompt,
                    style: this.selectedStyle
                })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const result = await response.json();
            
            if (result.success) {
                this.displayVideo(result.videoUrl, prompt);
                this.addToHistory(prompt, this.selectedStyle, result.videoUrl);
                this.showNotification('Video generated successfully!', 'success');
            } else {
                throw new Error(result.error || 'Failed to generate video');
            }

        } catch (error) {
            console.error('Error generating video:', error);
            this.showNotification('Failed to generate video. Please try again.', 'error');
        } finally {
            this.showProgress(false);
            this.disableGenerateButton(false);
        }
    }

    displayVideo(videoUrl, prompt) {
        const resultSection = document.getElementById('resultSection');
        const resultVideo = document.getElementById('resultVideo');
        
        resultVideo.src = videoUrl;
        this.currentVideo = { url: videoUrl, prompt: prompt };
        
        resultSection.classList.remove('hidden');
        resultSection.scrollIntoView({ behavior: 'smooth' });
    }

    downloadVideo() {
        if (!this.currentVideo) {
            this.showNotification('No video to download', 'error');
            return;
        }

        const link = document.createElement('a');
        link.href = this.currentVideo.url;
        link.download = `ai-clip-${Date.now()}.mp4`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        
        this.showNotification('Video download started!', 'success');
    }

    addToHistory(prompt, style, videoUrl) {
        const historyItem = {
            id: Date.now(),
            prompt: prompt,
            style: style,
            videoUrl: videoUrl,
            timestamp: new Date().toISOString()
        };

        this.history.unshift(historyItem);
        
        // Keep only last 12 items
        if (this.history.length > 12) {
            this.history = this.history.slice(0, 12);
        }

        this.saveHistory();
        this.renderHistory();
    }

    renderHistory() {
        const historyGrid = document.getElementById('historyGrid');
        
        if (this.history.length === 0) {
            historyGrid.innerHTML = `
                <div class="text-center py-12 col-span-full">
                    <i class="fas fa-video text-4xl text-gray-300 mb-4"></i>
                    <p class="text-gray-500">No videos generated yet. Create your first clip above!</p>
                </div>
            `;
            return;
        }

        historyGrid.innerHTML = this.history.map(item => `
            <div class="bg-gray-50 rounded-lg p-4 hover:shadow-md transition-shadow cursor-pointer" onclick="videoGenerator.playHistoryVideo('${item.videoUrl}', '${item.prompt}')">
                <div class="aspect-video bg-gray-200 rounded-lg mb-3 flex items-center justify-center">
                    <i class="fas fa-play text-2xl text-gray-400"></i>
                </div>
                <div class="space-y-2">
                    <p class="text-sm font-medium text-gray-800 line-clamp-2">${item.prompt}</p>
                    <div class="flex items-center justify-between text-xs text-gray-500">
                        <span class="capitalize">${item.style}</span>
                        <span>${this.formatDate(item.timestamp)}</span>
                    </div>
                </div>
            </div>
        `).join('');
    }

    playHistoryVideo(videoUrl, prompt) {
        this.displayVideo(videoUrl, prompt);
    }

    showProgress(show) {
        const progressSection = document.getElementById('progressSection');
        if (show) {
            progressSection.classList.remove('hidden');
        } else {
            progressSection.classList.add('hidden');
        }
    }

    disableGenerateButton(disable) {
        const generateBtn = document.getElementById('generateBtn');
        if (disable) {
            generateBtn.disabled = true;
            generateBtn.classList.add('opacity-50', 'cursor-not-allowed');
            generateBtn.innerHTML = '<i class="fas fa-spinner fa-spin mr-2"></i>Generating...';
        } else {
            generateBtn.disabled = false;
            generateBtn.classList.remove('opacity-50', 'cursor-not-allowed');
            generateBtn.innerHTML = '<i class="fas fa-magic mr-2"></i>Generate Video';
        }
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `fixed top-4 right-4 px-6 py-3 rounded-lg shadow-lg z-50 ${
            type === 'success' ? 'bg-green-500 text-white' :
            type === 'error' ? 'bg-red-500 text-white' :
            'bg-blue-500 text-white'
        }`;
        notification.innerHTML = `
            <div class="flex items-center">
                <i class="fas ${
                    type === 'success' ? 'fa-check-circle' :
                    type === 'error' ? 'fa-exclamation-circle' :
                    'fa-info-circle'
                } mr-2"></i>
                <span>${message}</span>
            </div>
        `;

        document.body.appendChild(notification);

        // Remove notification after 3 seconds
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }

    loadHistory() {
        try {
            const saved = localStorage.getItem('videoGeneratorHistory');
            return saved ? JSON.parse(saved) : [];
        } catch (error) {
            console.error('Error loading history:', error);
            return [];
        }
    }

    saveHistory() {
        try {
            localStorage.setItem('videoGeneratorHistory', JSON.stringify(this.history));
        } catch (error) {
            console.error('Error saving history:', error);
        }
    }

    formatDate(timestamp) {
        const date = new Date(timestamp);
        return date.toLocaleDateString('en-US', { 
            month: 'short', 
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.videoGenerator = new VideoGenerator();
});