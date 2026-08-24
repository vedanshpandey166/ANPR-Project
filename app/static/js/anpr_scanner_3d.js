/**
 * AnprScanner3D: High-Tech 3D Scanning Visualization
 */
class AnprScanner3D {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        if (!this.container) return;

        this.width = this.container.clientWidth;
        this.height = 300;

        this.scene = new THREE.Scene();
        this.camera = new THREE.PerspectiveCamera(45, this.width / this.height, 0.1, 1000);
        this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
        
        this.renderer.setSize(this.width, this.height);
        this.container.appendChild(this.renderer.domElement);

        this.initScene();
        this.animate();
    }

    initScene() {
        const ambient = new THREE.AmbientLight(0xffffff, 0.4);
        this.scene.add(ambient);

        const point = new THREE.PointLight(0xffb400, 1.5);
        point.position.set(2, 4, 3);
        this.scene.add(point);

        // Stylized "Ghost" Car
        const carGeo = new THREE.BoxGeometry(1, 0.5, 2);
        const carMat = new THREE.MeshPhongMaterial({
            color: 0xffb400,
            wireframe: true,
            transparent: true,
            opacity: 0.3
        });
        this.car = new THREE.Mesh(carGeo, carMat);
        this.scene.add(this.car);

        // The Scanner Beam (A thin glowing plane)
        const beamGeo = new THREE.PlaneGeometry(3, 0.1);
        const beamMat = new THREE.MeshBasicMaterial({
            color: 0xffb400,
            side: THREE.DoubleSide,
            transparent: true,
            opacity: 0.8
        });
        this.beam = new THREE.Mesh(beamGeo, beamMat);
        this.beam.rotation.x = Math.PI / 2;
        this.scene.add(this.beam);

        this.camera.position.set(3, 3, 3);
        this.camera.lookAt(0, 0, 0);

        // Animate beam
        gsap.to(this.beam.position, {
            z: 1,
            duration: 1.5,
            repeat: -1,
            yoyo: true,
            ease: "power1.inOut"
        });
    }

    animate() {
        requestAnimationFrame(() => this.animate());
        if (this.car) this.car.rotation.y += 0.01;
        this.renderer.render(this.scene, this.camera);
    }
}
