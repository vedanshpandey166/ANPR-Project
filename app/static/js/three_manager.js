/**
 * ThreeManager: Global 3D Effects Orchestrator
 * Handles the background canvas and shared 3D resources.
 */
class ThreeManager {
    constructor() {
        this.canvas = document.getElementById('bg-canvas');
        if (!this.canvas) return;

        this.scene = new THREE.Scene();
        this.camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
        this.renderer = new THREE.WebGLRenderer({
            canvas: this.canvas,
            alpha: true,
            antialias: true
        });

        this.renderer.setSize(window.innerWidth, window.innerHeight);
        this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

        this.mouse = new THREE.Vector2();
        this.targetMouse = new THREE.Vector2();
        this.raycaster = new THREE.Raycaster();

        this.initBackground();
        this.animate();

        window.addEventListener('resize', () => this.onWindowResize());
        window.addEventListener('mousemove', (e) => this.onMouseMove(e));
    }

    onMouseMove(event) {
        this.targetMouse.x = (event.clientX / window.innerWidth) * 2 - 1;
        this.targetMouse.y = -(event.clientY / window.innerHeight) * 2 + 1;
    }

    initBackground() {
        const amber = new THREE.Color(0xffb400);
        this.scene.fog = new THREE.FogExp2(0x09090b, 0.1);

        // Grid Plane
        this.grid = new THREE.GridHelper(30, 60, amber, 0x111111);
        this.grid.position.y = -3;
        this.grid.material.transparent = true;
        this.grid.material.opacity = 0.1;
        this.scene.add(this.grid);

        // Starfield / Neural Nodes
        const particlesGeometry = new THREE.BufferGeometry();
        const count = 400;
        const positions = new Float32Array(count * 3);

        for (let i = 0; i < count * 3; i++) {
            positions[i] = (Math.random() - 0.5) * 20;
        }

        particlesGeometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));

        const particlesMaterial = new THREE.PointsMaterial({
            size: 0.04,
            color: amber,
            transparent: true,
            opacity: 0.4,
            blending: THREE.AdditiveBlending
        });

        this.particles = new THREE.Points(particlesGeometry, particlesMaterial);
        this.scene.add(this.particles);

        this.camera.position.z = 8;
    }

    onWindowResize() {
        this.camera.aspect = window.innerWidth / window.innerHeight;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(window.innerWidth, window.innerHeight);
    }

    animate() {
        requestAnimationFrame(() => this.animate());

        // Smooth Mouse Parallax
        this.mouse.x += (this.targetMouse.x - this.mouse.x) * 0.05;
        this.mouse.y += (this.targetMouse.y - this.mouse.y) * 0.05;

        if (this.particles) {
            this.particles.rotation.y += 0.0002;
            this.particles.position.x = this.mouse.x * 0.5;
            this.particles.position.y = this.mouse.y * 0.5;
        }

        if (this.grid) {
            this.grid.rotation.x = this.mouse.y * 0.05;
            this.grid.rotation.y = this.mouse.x * 0.05;
        }

        this.renderer.render(this.scene, this.camera);
    }
}

// Global instance
window.anprThree = new ThreeManager();
