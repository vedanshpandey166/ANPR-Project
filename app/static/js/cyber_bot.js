class CyberBot {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        if (!this.container) return;

        this.scene = new THREE.Scene();
        this.camera = new THREE.PerspectiveCamera(45, this.container.clientWidth / this.container.clientHeight, 0.1, 1000);
        this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
        
        this.renderer.setSize(this.container.clientWidth, this.container.clientHeight);
        this.renderer.setPixelRatio(window.devicePixelRatio);
        this.container.appendChild(this.renderer.domElement);

        this.botColor = '#18181b';
        this.visorColor = '#09090b';
        this.accentColor = '#f59e0b'; // Amber
        
        this.createBot();
        this.setupLights();
        this.setupSpeechBubble();
        
        this.camera.position.set(0, 0, 6);
        this.camera.lookAt(0, 0, 0);

        this.phrases = [
            "Neural link strengthened! <3",
            "I love monitoring your fleet, Agent!",
            "Scanning... you look focused today! ^_^",
            "System status: ADORABLE.",
            "Authorized nodes detected... and looking sharp!",
            "Neural sync at 100%. Ready for commands!",
            "Cyber-Bot AG-1 is happy to help!",
            "Everything is secure. Just for you!"
        ];

        this.isSpeaking = false;
        this.mouse = new THREE.Vector2();
        this.targetRotation = new THREE.Vector2();
        this.currentRotation = new THREE.Vector2();

        this.animate();

        // Interaction
        this.renderer.domElement.addEventListener('click', () => this.feelLoved());
        window.addEventListener('mousemove', (e) => this.onMouseMove(e));
        window.addEventListener('resize', () => this.onWindowResize());
        
        // Initial Greet
        setTimeout(() => this.speak(), 1500);
    }

    createBot() {
        this.botGroup = new THREE.Group();
        
        // --- 1. Head Unit (Follower Unit) ---
        this.headUnit = new THREE.Group();
        
        const headGeo = new THREE.SphereGeometry(0.6, 32, 32);
        const headMat = new THREE.MeshPhongMaterial({ color: this.botColor, specular: '#3f3f46' });
        this.headChassis = new THREE.Mesh(headGeo, headMat);
        this.headChassis.scale.set(1.4, 1.0, 0.8);
        this.headUnit.add(this.headChassis);

        // Visor
        const visorGeo = new THREE.SphereGeometry(0.55, 32, 32);
        const visorMat = new THREE.MeshStandardMaterial({ color: this.visorColor, roughness: 0.1 });
        this.visor = new THREE.Mesh(visorGeo, visorMat);
        this.visor.scale.set(1.3, 0.9, 0.85);
        this.visor.position.z = 0.05;
        this.headUnit.add(this.visor);

        // Expressive Eyes
        this.eyeGroupL = new THREE.Group();
        this.eyeGroupR = new THREE.Group();
        
        const eyeGeo = new THREE.SphereGeometry(0.1, 16, 16);
        const eyeMat = new THREE.MeshBasicMaterial({ color: this.accentColor });
        
        this.eyeL = new THREE.Mesh(eyeGeo, eyeMat);
        this.eyeR = new THREE.Mesh(eyeGeo, eyeMat);
        
        this.eyeGroupL.add(this.eyeL);
        this.eyeGroupR.add(this.eyeR);
        this.eyeGroupL.position.set(0.28, 0.1, 0.45);
        this.eyeGroupR.position.set(-0.28, 0.1, 0.45);
        
        this.visor.add(this.eyeGroupL, this.eyeGroupR);

        // Smile Dash
        const mouthGeo = new THREE.BoxGeometry(0.15, 0.03, 0.03);
        const mouthMat = new THREE.MeshBasicMaterial({ color: this.accentColor });
        this.mouth = new THREE.Mesh(mouthGeo, mouthMat);
        this.mouth.position.set(0, -0.15, 0.45);
        this.visor.add(this.mouth);

        this.headUnit.position.y = 0.7;
        this.botGroup.add(this.headUnit);

        // --- 2. Torso (Emotional Core) ---
        const torsoGeo = new THREE.SphereGeometry(0.6, 32, 32);
        const torsoMat = new THREE.MeshPhongMaterial({ color: this.botColor, specular: '#3f3f46' });
        this.torso = new THREE.Mesh(torsoGeo, torsoMat);
        this.torso.scale.set(1.0, 1.2, 0.8);
        this.torso.position.y = -0.6;
        this.botGroup.add(this.torso);

        // Hidden Heart Glow
        const heartShape = new THREE.Shape();
        heartShape.moveTo(0, 0);
        heartShape.bezierCurveTo(0.2, 0.2, 0.4, 0, 0, -0.4);
        heartShape.bezierCurveTo(-0.4, 0, -0.2, 0.2, 0, 0);
        
        const heartGeo = new THREE.ShapeGeometry(heartShape);
        const heartMat = new THREE.MeshBasicMaterial({ color: '#ff3b3b', transparent: true, opacity: 0 });
        this.heart = new THREE.Mesh(heartGeo, heartMat);
        this.heart.rotation.x = Math.PI;
        this.heart.position.set(0, -0.3, 0.55);
        this.heart.scale.setScalar(0.4);
        this.botGroup.add(this.heart);

        // --- 3. Arms ---
        const armGeo = new THREE.SphereGeometry(0.3, 16, 16);
        const armMat = new THREE.MeshPhongMaterial({ color: this.botColor });
        this.armL = new THREE.Mesh(armGeo, armMat);
        this.armL.scale.set(0.5, 1.0, 0.5);
        this.armL.position.set(0.9, -0.45, 0);
        this.armR = new THREE.Mesh(armGeo, armMat);
        this.armR.scale.set(0.5, 1.0, 0.5);
        this.armR.position.set(-0.9, -0.45, 0);
        this.botGroup.add(this.armL, this.armR);

        this.scene.add(this.botGroup);
    }

    onMouseMove(e) {
        const rect = this.container.getBoundingClientRect();
        this.mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
        this.mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
        
        this.targetRotation.y = this.mouse.x * 0.4;
        this.targetRotation.x = this.mouse.y * 0.2;
    }

    feelLoved() {
        if (this.isLoveAnim) return;
        this.isLoveAnim = true;

        // Happy Jump
        gsap.to(this.botGroup.position, { y: 0.8, duration: 0.3, yoyo: true, repeat: 1, ease: "power2.out" });
        
        // Show Heart
        gsap.to(this.heart.material, { opacity: 0.9, duration: 0.2 });
        gsap.to(this.heart.scale, { x: 0.6, y: 0.6, duration: 0.2, yoyo: true, repeat: 3 });
        
        // Smile
        this.setFace('HAPPY');
        this.speak();

        setTimeout(() => {
            gsap.to(this.heart.material, { opacity: 0, duration: 0.5 });
            this.setFace('NORMAL');
            this.isLoveAnim = false;
        }, 1500);
    }

    setFace(state) {
        if (state === 'HAPPY') {
            this.eyeL.scale.y = 0.2;
            this.eyeR.scale.y = 0.2;
            this.mouth.scale.x = 2;
        } else {
            this.eyeL.scale.y = 1;
            this.eyeR.scale.y = 1;
            this.mouth.scale.x = 1;
        }
    }

    speak() {
        if (this.isSpeaking) return;
        this.isSpeaking = true;
        
        const phrase = this.phrases[Math.floor(Math.random() * this.phrases.length)];
        this.bubble.style.display = 'block';
        this.bubble.classList.add('active');
        
        const textSpan = this.bubble.querySelector('.typing-text');
        textSpan.textContent = 'NEURAL UPLINK > ';
        
        let i = 0;
        const interval = setInterval(() => {
            textSpan.textContent += phrase[i];
            i++;
            if (i >= phrase.length) {
                clearInterval(interval);
                setTimeout(() => {
                    this.bubble.classList.remove('active');
                    this.isSpeaking = false;
                }, 3000);
            }
        }, 40);
    }

    setupLights() {
        this.scene.add(new THREE.AmbientLight(0xffffff, 0.7));
        const p = new THREE.PointLight(this.accentColor, 1.5, 10);
        p.position.set(2, 2, 4);
        this.scene.add(p);
    }

    setupSpeechBubble() {
        this.bubble = document.createElement('div');
        this.bubble.className = 'cyber-bubble-premium';
        this.bubble.innerHTML = '<span class="typing-text"></span>';
        this.container.appendChild(this.bubble);
        
        if (!document.getElementById('bot-style-override')) {
            const s = document.createElement('style');
            s.id = 'bot-style-override';
            s.textContent = `
                .cyber-bubble-premium {
                    position: absolute;
                    bottom: 75%; left: 50%; transform: translateX(-50%);
                    background: rgba(9, 9, 11, 0.85);
                    border: 1px solid hsla(var(--primary), 0.5);
                    box-shadow: 0 0 20px hsla(var(--primary), 0.2);
                    color: hsl(var(--primary));
                    padding: 0.8rem 1.2rem;
                    border-radius: 0.5rem;
                    font-family: 'JetBrains Mono', monospace;
                    font-size: 0.7rem;
                    display: none;
                    z-index: 100;
                    backdrop-filter: blur(10px);
                    max-width: 80%;
                    animation: botPop 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
                }
                .cyber-bubble-premium.active { display: block; }
                @keyframes botPop { from { opacity: 0; transform: translate(-50%, 20px) scale(0.9); } to { opacity: 1; transform: translate(-50%, 0) scale(1); } }
            `;
            document.head.appendChild(s);
        }
    }

    onWindowResize() {
        this.camera.aspect = this.container.clientWidth / this.container.clientHeight;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(this.container.clientWidth, this.container.clientHeight);
    }

    animate() {
        requestAnimationFrame(() => this.animate());

        const t = Date.now() * 0.002;
        
        // Tracking Look-at
        this.currentRotation.x += (this.targetRotation.x - this.currentRotation.x) * 0.1;
        this.currentRotation.y += (this.targetRotation.y - this.currentRotation.y) * 0.1;
        
        this.headUnit.rotation.x = this.currentRotation.x;
        this.headUnit.rotation.y = this.currentRotation.y;

        // Idle Bobbing
        if (!this.isLoveAnim) {
            this.botGroup.position.y = Math.sin(t) * 0.15;
            this.armL.rotation.z = Math.sin(t * 1.5) * 0.1 + 0.3;
            this.armR.rotation.z = Math.sin(t * 1.5 + Math.PI) * 0.1 - 0.3;
        }

        // Random Blink
        if (Math.random() > 0.992 && !this.isLoveAnim) {
            this.eyeGroupL.scale.y = 0.1;
            this.eyeGroupR.scale.y = 0.1;
            setTimeout(() => { this.eyeGroupL.scale.y = 1; this.eyeGroupR.scale.y = 1; }, 100);
        }

        this.renderer.render(this.scene, this.camera);
    }
}
