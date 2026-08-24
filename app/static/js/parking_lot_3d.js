class ParkingLot3D {
    constructor(containerId, slotData) {
        this.container = document.getElementById(containerId);
        if (!this.container) return;

        this.slotData = slotData;
        this.width = this.container.clientWidth;
        this.height = 500;

        this.scene = new THREE.Scene();
        this.camera = new THREE.PerspectiveCamera(45, this.width / this.height, 0.1, 1000);
        this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
        
        this.renderer.setSize(this.width, this.height);
        this.renderer.setPixelRatio(window.devicePixelRatio);
        this.container.appendChild(this.renderer.domElement);

        this.raycaster = new THREE.Raycaster();
        this.mouse = new THREE.Vector2();
        this.slots = [];
        this.selectedSlot = null;

        this.initScene();
        this.animate();

        window.addEventListener('resize', () => this.onResize());
        this.renderer.domElement.addEventListener('click', (e) => this.onMouseClick(e));
        this.renderer.domElement.addEventListener('mousemove', (e) => this.onMouseMove(e));
    }

    initScene() {
        // Lighting: Cinematic setup with high-intensity spot for holographic depth
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
        this.scene.add(ambientLight);

        const spotLight = new THREE.SpotLight(0xffb400, 2);
        spotLight.position.set(10, 20, 10);
        spotLight.angle = Math.PI / 4;
        spotLight.penumbra = 0.1;
        spotLight.castShadow = true;
        this.scene.add(spotLight);

        // Floor: Glossy Slate
        const floorGeo = new THREE.PlaneGeometry(30, 20);
        const floorMat = new THREE.MeshStandardMaterial({ 
            color: 0x09090b, 
            roughness: 0.1, 
            metalness: 0.5 
        });
        const floor = new THREE.Mesh(floorGeo, floorMat);
        floor.rotation.x = -Math.PI / 2;
        this.scene.add(floor);

        // Grid of Slots
        const cols = 5;
        const spacingX = 3.5;
        const spacingZ = 4.5;

        this.slotData.forEach((data, index) => {
            const row = Math.floor(index / cols);
            const col = index % cols;
            const isOccupied = data.status === 'OCCUPIED';
            const baseColor = isOccupied ? 0xef4444 : 0x10b981;

            const group = new THREE.Group();
            group.position.set(
                (col - (cols-1)/2) * spacingX,
                0,
                (row - 1) * spacingZ
            );

            // Base Plate (Glassy)
            const plateGeo = new THREE.BoxGeometry(3, 0.1, 4);
            const plateMat = new THREE.MeshStandardMaterial({
                color: baseColor,
                transparent: true,
                opacity: 0.2,
                metalness: 0.9,
                roughness: 0.1
            });
            const plate = new THREE.Mesh(plateGeo, plateMat);
            group.add(plate);

            // Border Glow
            const borderGeo = new THREE.BoxGeometry(3.1, 0.05, 4.1);
            const borderMat = new THREE.MeshBasicMaterial({ color: baseColor, transparent: true, opacity: 0.4 });
            const border = new THREE.Mesh(borderGeo, borderMat);
            group.add(border);

            group.userData = { ...data, baseColor };
            this.scene.add(group);
            this.slots.push(group);

            if (isOccupied) {
                this.addHolographicVehicle(group, data);
            }
        });

        this.camera.position.set(0, 15, 15);
        this.camera.lookAt(0, 0, 0);
        
        // Initial Entrance Animation
        gsap.to(this.camera.position, { y: 12, z: 12, duration: 2, ease: "power2.out" });
    }

    addHolographicVehicle(parent, data) {
        const vehicleGroup = new THREE.Group();
        vehicleGroup.name = "holographicVehicle";
        
        const type = (data.vehicle_type || 'Car').toUpperCase();
        const color = data.vehicle_color || '#f59e0b';
        
        // Wireframe holographic material factory
        const getWireMat = () => new THREE.MeshPhongMaterial({
            color: 0xffffff,
            wireframe: true,
            transparent: true,
            opacity: 0.6,
            emissive: 0xffffff,
            emissiveIntensity: 0.1
        });

        const createPart = (geo, pos, rot = [0, 0, 0]) => {
            const mesh = new THREE.Mesh(geo, getWireMat());
            mesh.position.set(...pos);
            mesh.rotation.set(...rot);
            vehicleGroup.add(mesh);
        };

        const createWheel = (pos, isBike = false) => {
            const radius = isBike ? 0.45 : 0.35;
            const width = isBike ? 0.1 : 0.25;
            const wheelGeo = new THREE.CylinderGeometry(radius, radius, width, 12);
            const wheelMat = new THREE.MeshPhongMaterial({ color: 0x3f3f46, wireframe: true, opacity: 0.2, transparent: true });
            const wheel = new THREE.Mesh(wheelGeo, wheelMat);
            wheel.rotation.x = Math.PI / 2;
            wheel.position.set(...pos);
            vehicleGroup.add(wheel);
            return wheel;
        };

        // Spectral Pulsing Core
        const coreGeo = new THREE.SphereGeometry(0.25, 10, 10);
        const coreMat = new THREE.MeshBasicMaterial({ color: color });
        const core = new THREE.Mesh(coreGeo, coreMat);
        core.position.y = 0.2;
        core.name = "pulsingCore";
        vehicleGroup.add(core);

        // Detailed Architecture Selection
        if (type.includes('BIKE')) {
            createPart(new THREE.BoxGeometry(1.2, 0.15, 0.2), [-0.1, 0.1, 0]);
            createPart(new THREE.CylinderGeometry(0.05, 0.05, 1.2, 8), [0.6, 0.3, 0], [0, 0, -0.5]);
            createPart(new THREE.BoxGeometry(0.05, 0.05, 0.8), [0.85, 0.8, 0]);
            createWheel([0.9, -0.2, 0], true);
            createWheel([-0.8, -0.2, 0], true);
        } else if (type.includes('SUV')) {
            // Standard SUV Platform (Boxy Architecture)
            createPart(new THREE.BoxGeometry(2.8, 0.3, 1.5), [0, 0.1, 0]); // Chassis
            createPart(new THREE.BoxGeometry(2.1, 0.9, 1.4), [-0.2, 0.7, 0]); // Main Cab
            createPart(new THREE.BoxGeometry(0.7, 0.6, 1.4), [1.0, 0.5, 0]); // Hood
            
            // Wheels
            [[1.0, -0.1, 0.75], [1.0, -0.1, -0.75], [-1.0, -0.1, 0.75], [-1.0, -0.1, -0.75]].forEach(p => createWheel(p));
        } else if (type.includes('HEAVY') || type.includes('COMMERCIAL') || type.includes('TRUCK')) {
            createPart(new THREE.BoxGeometry(1.2, 1.3, 1.4), [1.2, 0.4, 0]);
            createPart(new THREE.BoxGeometry(3.0, 1.2, 1.4), [-1.0, 0.6, 0]);
            createPart(new THREE.BoxGeometry(4.0, 0.2, 1.2), [0, -0.1, 0]);
            [[1.2, -0.2, 0.7], [1.2, -0.2, -0.7], [-0.5, -0.2, 0.7], [-0.5, -0.2, -0.7], [-1.8, -0.2, 0.7], [-1.8, -0.2, -0.7]].forEach(p => createWheel(p));
        } else {
            createPart(new THREE.BoxGeometry(2.8, 0.2, 1.3), [0, 0, 0]);
            createPart(new THREE.BoxGeometry(1.3, 0.6, 1.1), [-0.2, 0.5, 0]);
            [[1.0, -0.1, 0.6], [1.0, -0.1, -0.6], [-1.0, -0.1, 0.6], [-1.0, -0.1, -0.6]].forEach(p => createWheel(p));
        }

        vehicleGroup.position.y = 0.5;
        vehicleGroup.scale.setScalar(0.7);
        parent.add(vehicleGroup);
        
        // Neural Spotlight for individual visibility
        const pointLight = new THREE.PointLight(color, 2, 5);
        pointLight.position.set(0, 2, 0);
        vehicleGroup.add(pointLight);

        gsap.from(vehicleGroup.scale, { x: 0, y: 0, z: 0, duration: 1, ease: "back.out(1.7)" });
    }

    onMouseMove(event) {
        const rect = this.renderer.domElement.getBoundingClientRect();
        this.mouse.x = ((event.clientX - rect.left) / this.width) * 2 - 1;
        this.mouse.y = -((event.clientY - rect.top) / this.height) * 2 + 1;
    }

    onMouseClick(event) {
        this.raycaster.setFromCamera(this.mouse, this.camera);
        const intersects = this.raycaster.intersectObjects(this.slots, true);

        if (intersects.length > 0) {
            let selected = intersects[0].object;
            while (selected.parent && !selected.userData.slot_number) {
                selected = selected.parent;
            }
            this.focusOnSlot(selected);
        } else {
            this.resetCamera();
        }
    }

    focusOnSlot(slot) {
        if (this.selectedSlot === slot) return;
        this.selectedSlot = slot;

        // Visual Feedback
        this.slots.forEach(s => {
            gsap.to(s.position, { y: s === slot ? 0.5 : 0, duration: 0.3 });
        });

        // Camera Pivot
        gsap.to(this.camera.position, {
            x: slot.position.x,
            y: 8,
            z: slot.position.z + 8,
            duration: 1,
            ease: "power3.inOut"
        });

        // Dispatch Event to Show UI
        const event = new CustomEvent('slotSelected', { detail: slot.userData });
        window.dispatchEvent(event);
    }

    resetCamera() {
        this.selectedSlot = null;
        gsap.to(this.camera.position, { x: 0, y: 12, z: 12, duration: 1 });
        this.slots.forEach(s => gsap.to(s.position, { y: 0, duration: 0.3 }));
        window.dispatchEvent(new CustomEvent('slotDeselected'));
    }

    onResize() {
        this.width = this.container.clientWidth;
        this.camera.aspect = this.width / this.height;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(this.width, this.height);
    }

    animate() {
        requestAnimationFrame(() => this.animate());
        
        // Kinetic Rotation and Spectral Pulsing loop
        this.slots.forEach(slot => {
            const vehicle = slot.getObjectByName("holographicVehicle");
            if (vehicle) {
                vehicle.rotation.y += 0.01;
                const core = vehicle.getObjectByName("pulsingCore");
                if (core) {
                    const s = 1 + Math.sin(Date.now() * 0.005) * 0.15;
                    core.scale.set(s, s, s);
                }
            }
        });

        this.renderer.render(this.scene, this.camera);
    }
}
