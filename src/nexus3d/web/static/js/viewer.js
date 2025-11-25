// Nexus3D Web Viewer - Three.js Integration and Chat Client

class Nexus3DViewer {
    constructor() {
        this.scene = null;
        this.camera = null;
        this.renderer = null;
        this.avatar = null;
        this.currentEmotion = 'neutral';
        this.currentAnimation = 'none';

        this.initScene();
        this.initChat();
        this.animate();
    }

    initScene() {
        // Setup scene
        this.scene = new THREE.Scene();
        this.scene.background = new THREE.Color(0x000000);

        // Setup camera
        const container = document.getElementById('scene-container');
        const width = container.clientWidth;
        const height = container.clientHeight;

        this.camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 1000);
        this.camera.position.z = 5;

        // Setup renderer
        this.renderer = new THREE.WebGLRenderer({ antialias: true });
        this.renderer.setSize(width, height);
        container.innerHTML = '';
        container.appendChild(this.renderer.domElement);

        // Add lights
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
        this.scene.add(ambientLight);

        const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8);
        directionalLight.position.set(10, 10, 10);
        this.scene.add(directionalLight);

        // Add placeholder avatar (cube for now)
        const geometry = new THREE.BoxGeometry(2, 2, 2);
        const material = new THREE.MeshPhongMaterial({
            color: 0x00d4ff,
            emissive: 0x0066ff,
            specular: 0x00ffff,
            shininess: 30
        });
        this.avatar = new THREE.Mesh(geometry, material);
        this.scene.add(this.avatar);

        // Add grid
        const gridHelper = new THREE.GridHelper(10, 10, 0x444444, 0x222222);
        this.scene.add(gridHelper);

        // Handle window resize
        window.addEventListener('resize', () => this.onWindowResize());
    }

    initChat() {
        const input = document.getElementById('chat-input');
        const sendButton = document.getElementById('send-button');

        sendButton.addEventListener('click', () => this.sendMessage());

        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });

        // Welcome message
        this.addMessage('assistant', 'Hello! I\'m Nexus3D. How can I help you today?', 'neutral');
    }

    async sendMessage() {
        const input = document.getElementById('chat-input');
        const sendButton = document.getElementById('send-button');
        const message = input.value.trim();

        if (!message) return;

        // Add user message
        this.addMessage('user', message);
        input.value = '';
        sendButton.disabled = true;

        try {
            // Call API
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message }),
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            const data = await response.json();

            // Add assistant message
            this.addMessage('assistant', data.response, data.sentiment.emotion);

            // Update emotion and animation
            this.updateEmotion(data.sentiment.emotion);
            this.updateAnimation(data.animation);

        } catch (error) {
            console.error('Error:', error);
            this.addMessage('assistant', 'Sorry, I encountered an error. Please try again.', 'neutral');
        } finally {
            sendButton.disabled = false;
            input.focus();
        }
    }

    addMessage(sender, content, emotion = null) {
        const messagesContainer = document.getElementById('chat-messages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;

        let html = `
            <div class="message-sender">${sender === 'user' ? 'You' : 'Nexus3D'}</div>
            <div class="message-content">${content}</div>
        `;

        if (emotion) {
            const emotionEmoji = this.getEmotionEmoji(emotion);
            html += `<div class="message-emotion">${emotionEmoji} ${emotion}</div>`;
        }

        messageDiv.innerHTML = html;
        messagesContainer.appendChild(messageDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    getEmotionEmoji(emotion) {
        const emojiMap = {
            'happy': '😊',
            'sad': '😢',
            'angry': '😠',
            'surprised': '😮',
            'fearful': '😨',
            'neutral': '😐'
        };
        return emojiMap[emotion] || '😐';
    }

    updateEmotion(emotion) {
        this.currentEmotion = emotion;
        const emotionDisplay = document.getElementById('emotion-display');
        const emoji = this.getEmotionEmoji(emotion);
        emotionDisplay.textContent = `${emoji} ${emotion.charAt(0).toUpperCase() + emotion.slice(1)}`;

        // Update avatar color based on emotion
        const colorMap = {
            'happy': 0x00ff88,
            'sad': 0x4444ff,
            'angry': 0xff4444,
            'surprised': 0xffff44,
            'fearful': 0x8844ff,
            'neutral': 0x00d4ff
        };

        if (this.avatar && this.avatar.material) {
            this.avatar.material.color.setHex(colorMap[emotion] || 0x00d4ff);
            this.avatar.material.emissive.setHex((colorMap[emotion] || 0x00d4ff) >> 1);
        }
    }

    updateAnimation(animation) {
        this.currentAnimation = animation;
        const animationDisplay = document.getElementById('animation-display');
        animationDisplay.textContent = `Animation: ${animation}`;

        // Trigger avatar animation
        this.playAnimation(animation);
    }

    playAnimation(animationType) {
        if (!this.avatar) return;

        // Simple animation examples
        switch (animationType) {
            case 'smile':
                this.animateScale(1.2, 1.0);
                break;
            case 'wave':
                this.animateRotation(0.3);
                break;
            case 'nod':
                this.animateBounce();
                break;
            default:
                // Default idle animation
                break;
        }
    }

    animateScale(targetScale, duration = 0.5) {
        const startScale = this.avatar.scale.x;
        const startTime = Date.now();

        const animate = () => {
            const elapsed = (Date.now() - startTime) / 1000;
            const progress = Math.min(elapsed / duration, 1);

            // Ease in-out
            const easeProgress = progress < 0.5
                ? 2 * progress * progress
                : 1 - Math.pow(-2 * progress + 2, 2) / 2;

            const currentScale = startScale + (targetScale - startScale) * easeProgress;
            this.avatar.scale.set(currentScale, currentScale, currentScale);

            if (progress < 1) {
                requestAnimationFrame(animate);
            } else {
                // Return to normal
                setTimeout(() => this.animateScale(1.0, duration), 100);
            }
        };

        animate();
    }

    animateRotation(amount, duration = 0.5) {
        const startRotation = this.avatar.rotation.y;
        const targetRotation = startRotation + amount;
        const startTime = Date.now();

        const animate = () => {
            const elapsed = (Date.now() - startTime) / 1000;
            const progress = Math.min(elapsed / duration, 1);

            const currentRotation = startRotation + (targetRotation - startRotation) * progress;
            this.avatar.rotation.y = currentRotation;

            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        };

        animate();
    }

    animateBounce() {
        const startY = this.avatar.position.y;
        const bounceHeight = 0.5;
        const duration = 0.3;
        const startTime = Date.now();

        const animate = () => {
            const elapsed = (Date.now() - startTime) / 1000;
            const progress = Math.min(elapsed / duration, 1);

            // Sine wave for bounce
            const currentY = startY + Math.sin(progress * Math.PI) * bounceHeight;
            this.avatar.position.y = currentY;

            if (progress < 1) {
                requestAnimationFrame(animate);
            } else {
                this.avatar.position.y = startY;
            }
        };

        animate();
    }

    animate() {
        requestAnimationFrame(() => this.animate());

        // Gentle idle rotation
        if (this.avatar) {
            this.avatar.rotation.y += 0.005;
        }

        this.renderer.render(this.scene, this.camera);
    }

    onWindowResize() {
        const container = document.getElementById('scene-container');
        const width = container.clientWidth;
        const height = container.clientHeight;

        this.camera.aspect = width / height;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(width, height);
    }
}

// Initialize viewer when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new Nexus3DViewer();
});
