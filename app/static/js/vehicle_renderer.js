class VehicleRenderer3D {
    constructor(containerId, carColor = '#ffffff', vehicleType = 'Car') {
        this.container = document.getElementById(containerId);
        if (!this.container) return;

        this.scene = new THREE.Scene();
        this.camera = new THREE.PerspectiveCamera(45, this.container.clientWidth / this.container.clientHeight, 0.1, 1000);
        this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
        
        this.renderer.setSize(this.container.clientWidth, this.container.clientHeight);
        this.renderer.setPixelRatio(window.devicePixelRatio);
        this.container.appendChild(this.renderer.domElement);

        this.lineColor = '#ffffff'; // Enforce white lines as requested
        this.accentColor = carColor; // Pulsing core uses the vehicle's color
        this.vehicleType = vehicleType;
        this.group = new THREE.Group();
        this.setupLights();
        
        const type = vehicleType.toUpperCase();
        if (type.includes('BIKE')) this.createDetailedBike();
        else if (type.includes('SUV')) this.createDetailedSUV();
        else if (type.includes('HEAVY') || type.includes('COMMERCIAL') || type.includes('TRUCK')) this.createDetailedHeavy();
        else this.createDetailedCar();

        this.scene.add(this.group);
        
        this.camera.position.set(6, 4, 6);
        this.camera.lookAt(0, 0, 0);

        this.animate();

        window.addEventListener('resize', () => {
            this.camera.aspect = this.container.clientWidth / this.container.clientHeight;
            this.camera.updateProjectionMatrix();
            this.renderer.setSize(this.container.clientWidth, this.container.clientHeight);
        });
    }

    getLineMaterial() {
        return new THREE.MeshPhongMaterial({
            color: this.lineColor,
            wireframe: true,
            transparent: true,
            opacity: 0.8,
            emissive: this.lineColor,
            emissiveIntensity: 0.2
        });
    }

    createPiece(geo, pos, rot = [0, 0, 0]) {
        const mesh = new THREE.Mesh(geo, this.getLineMaterial());
        mesh.position.set(...pos);
        mesh.rotation.set(...rot);
        this.group.add(mesh);
        return mesh;
    }

    createWheel(pos, isBike = false) {
        const radius = isBike ? 0.45 : 0.35;
        const width = isBike ? 0.1 : 0.25;
        const wheelGeo = new THREE.CylinderGeometry(radius, radius, width, 16);
        const wheelMat = new THREE.MeshPhongMaterial({ color: '#3f3f46', wireframe: true, opacity: 0.3, transparent: true });
        const wheel = new THREE.Mesh(wheelGeo, wheelMat);
        
        // Correct alignment: Cylinder height (axis) should be perpendicular to rolling direction
        wheel.rotation.x = Math.PI / 2;
        
        wheel.position.set(...pos);
        this.group.add(wheel);
        
        // Add Axial line for detail
        const axisGeo = new THREE.CylinderGeometry(0.05, 0.05, width + 0.1, 8);
        const axis = new THREE.Mesh(axisGeo, this.getLineMaterial());
        axis.rotation.copy(wheel.rotation);
        axis.position.set(...pos);
        this.group.add(axis);
        return wheel;
    }

    createCore() {
        const coreGeo = new THREE.SphereGeometry(0.2, 16, 16);
        const coreMat = new THREE.MeshBasicMaterial({ color: this.accentColor });
        this.core = new THREE.Mesh(coreGeo, coreMat);
        this.core.position.y = 0.2;
        this.group.add(this.core);
    }

    createDetailedCar() {
        const mat = this.getLineMaterial();
        // Chassis Bottom
        this.createPiece(new THREE.BoxGeometry(2.8, 0.2, 1.3), [0, 0, 0]);
        // Hood
        this.createPiece(new THREE.BoxGeometry(1.0, 0.3, 1.2), [0.9, 0.25, 0]);
        // Trunk
        this.createPiece(new THREE.BoxGeometry(0.6, 0.3, 1.2), [-1.1, 0.25, 0]);
        // Cabin
        this.createPiece(new THREE.BoxGeometry(1.3, 0.6, 1.1), [-0.2, 0.5, 0]);
        // Pillars (A-Pillar slant)
        const pillarGeo = new THREE.BoxGeometry(0.05, 0.8, 0.05);
        this.createPiece(pillarGeo, [0.4, 0.5, 0.5], [0, 0, 0.5]);
        this.createPiece(pillarGeo, [0.4, 0.5, -0.5], [0, 0, 0.5]);
        
        this.createWheel([1.0, -0.1, 0.6]);
        this.createWheel([1.0, -0.1, -0.6]);
        this.createWheel([-1.0, -0.1, 0.6]);
        this.createWheel([-1.0, -0.1, -0.6]);
        this.createCore();
    }

    createDetailedBike() {
        const mat = this.getLineMaterial();
        // Main Frame
        this.createPiece(new THREE.BoxGeometry(1.2, 0.15, 0.2), [-0.1, 0.1, 0]);
        // Front Fork (Slanted)
        this.createPiece(new THREE.CylinderGeometry(0.05, 0.05, 1.2, 8), [0.6, 0.3, 0], [0, 0, -0.5]);
        // Handlebars
        this.createPiece(new THREE.BoxGeometry(0.05, 0.05, 0.8), [0.85, 0.8, 0]);
        // Fuel Tank (Curved/Slanted)
        this.createPiece(new THREE.BoxGeometry(0.6, 0.4, 0.45), [0.1, 0.5, 0], [0, 0, 0.2]);
        // Seat
        this.createPiece(new THREE.BoxGeometry(0.5, 0.1, 0.35), [-0.5, 0.45, 0]);
        // Engine Block area
        this.createPiece(new THREE.BoxGeometry(0.4, 0.4, 0.3), [0, 0.1, 0]);
        
        this.createWheel([0.9, -0.2, 0], true);
        this.createWheel([-0.8, -0.2, 0], true);
        this.createCore();
    }

    createDetailedSUV() {
        const mat = this.getLineMaterial();
        // Chassis
        this.createPiece(new THREE.BoxGeometry(2.6, 0.3, 1.5), [0, 0.1, 0]);
        // Main Cab (Boxy)
        this.createPiece(new THREE.BoxGeometry(2.0, 0.9, 1.4), [-0.2, 0.7, 0]);
        // Hood (Vertical front)
        this.createPiece(new THREE.BoxGeometry(0.6, 0.6, 1.4), [1.0, 0.5, 0]);
        // Rear Spare Tire
        const spare = this.createWheel([-1.3, 0.7, 0]);
        spare.scale.set(0.8, 0.8, 0.8);
        spare.rotation.z = Math.PI/2;
        
        const wheelPos = [[0.9, -0.1, 0.75], [0.9, -0.1, -0.75], [-0.9, -0.1, 0.75], [-0.9, -0.1, -0.75]];
        wheelPos.forEach(p => this.group.add(this.createWheel(p)));
        this.createCore();
    }

    createDetailedCybertruck() {
        const mat = this.getLineMaterial();
        const vehicleGroup = this.group;
        const createPart = (geo, pos, rot = [0, 0, 0]) => this.createPiece(geo, pos, rot);

        // Official Geometric Calibration (Dimensions.com Protocol)
        const dToR = (d) => (d * Math.PI) / 180;
        
        // 1. Lower Base & Underbody (0°)
        createPart(new THREE.BoxGeometry(3.3, 0.3, 1.55), [0, 0.15, 0]);

        // 2. Front Low Wedge (18°)
        createPart(new THREE.BoxGeometry(0.35, 0.05, 1.45), [1.6, 0.45, 0], [0, 0, dToR(18)]);
        
        // 3. Front Nose / Leading Edge (35°)
        createPart(new THREE.BoxGeometry(0.5, 0.05, 1.45), [1.35, 0.6, 0], [0, 0, dToR(35)]);
        
        // 4. Primary Windshield / Hood Line (53°)
        createPart(new THREE.BoxGeometry(1.25, 0.05, 1.4), [0.75, 0.95, 0], [0, 0, dToR(53)]);
        
        // 5. Rear Upper Slope / Bed (28°)
        createPart(new THREE.BoxGeometry(2.1, 0.05, 1.4), [-0.7, 0.85, 0], [0, 0, -dToR(28)]);
        
        // 6. Rear Tail Edge (90°)
        createPart(new THREE.BoxGeometry(0.05, 0.65, 1.4), [-1.65, 0.53, 0]);

        // Secondary Structural Highlights
        // Signature Neural Peak (Ridge)
        createPart(new THREE.BoxGeometry(0.1, 0.05, 1.4), [0.22, 1.28, 0]);
        // Side Window / Panel Division
        createPart(new THREE.BoxGeometry(1.5, 0.02, 1.48), [0, 0.65, 0]);

        // Emissive Spectral Hardware
        const fBar = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.08, 1.42), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.95 }));
        fBar.position.set(1.65, 0.5, 0);
        vehicleGroup.add(fBar);
        const rBar = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.05, 1.42), new THREE.MeshBasicMaterial({ color: 0xff0000, transparent: true, opacity: 0.85 }));
        rBar.position.set(-1.65, 0.48, 0);
        vehicleGroup.add(rBar);
        
        // High-Clearance Cladding Fenders
        [[1.1, 0.3, 0], [-1.1, 0.3, 0]].forEach(p => createPart(new THREE.BoxGeometry(0.9, 0.1, 1.6), p));
        
        // Reinforced Cyber-Wheels (Oversized Industrial Nodes)
        [[1.1, -0.1, 0.85], [1.1, -0.1, -0.85], [-1.1, -0.1, 0.85], [-1.1, -0.1, -0.85]].forEach(p => {
            const w = this.createWheel(p);
            w.scale.set(1.3, 1.3, 1.3);
        });
        
        this.createCore();
    }

    createDetailedHeavy() {
        const mat = this.getLineMaterial();
        // Truck Cab head
        this.createPiece(new THREE.BoxGeometry(1.2, 1.3, 1.4), [1.2, 0.4, 0]);
        // Windshield
        this.createPiece(new THREE.BoxGeometry(0.1, 0.5, 1.2), [1.75, 0.8, 0]);
        // Exhaust Stacks
        this.createPiece(new THREE.CylinderGeometry(0.05, 0.05, 1.5, 8), [0.7, 0.8, 0.6]);
        this.createPiece(new THREE.CylinderGeometry(0.05, 0.05, 1.5, 8), [0.7, 0.8, -0.6]);
        // Trailer
        this.createPiece(new THREE.BoxGeometry(3.0, 1.2, 1.4), [-1.0, 0.6, 0]);
        // Chassis linking
        this.createPiece(new THREE.BoxGeometry(4.0, 0.2, 1.2), [0, -0.1, 0]);

        const wheelPos = [
            [1.2, -0.2, 0.7], [1.2, -0.2, -0.7], 
            [-0.5, -0.2, 0.7], [-0.5, -0.2, -0.7],
            [-1.8, -0.2, 0.7], [-1.8, -0.2, -0.7]
        ];
        wheelPos.forEach(p => this.group.add(this.createWheel(p)));
        this.createCore();
    }

    setupLights() {
        this.scene.add(new THREE.AmbientLight(0xffffff, 0.6));
        const point = new THREE.PointLight('#ffffff', 2, 20);
        point.position.set(5, 5, 5);
        this.scene.add(point);
    }

    updateColor(color) {
        this.accentColor = color;
        if (this.core) this.core.material.color.set(color);
    }

    animate() {
        requestAnimationFrame(() => this.animate());
        if (this.group) {
            this.group.rotation.y += 0.005;
            if (this.core) this.core.scale.setScalar(1 + Math.sin(Date.now() * 0.005) * 0.2);
        }
        this.renderer.render(this.scene, this.camera);
    }
}
