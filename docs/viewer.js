import {
  AlwaysStencilFunc, BackSide, Box3, BufferAttribute, BufferGeometry, DecrementWrapStencilOp, DirectionalLight,
  FrontSide, Group, HemisphereLight, IncrementWrapStencilOp, Mesh, MeshBasicMaterial, MeshStandardMaterial,
  NotEqualStencilFunc, OrbitControls, PerspectiveCamera, Plane, PlaneGeometry, ReplaceStencilOp, Scene, Vector3,
  WebGLRenderer, toCreasedNormals
} from "./vendor/three/three.bundle.min.js";

// How far each part moves (mm: right, back, up) when the speaker is taken apart.
// Keep the first number at 0, so the cut stays through the middle of every part.
const EXPLODE = {
  classic: {
    body: [0, 0, 0], back_panel: [0, 250, 0], port_left: [0, 130, 0], port_right: [0, 130, 0],
    port_flare: [0, 130, -35], crossover_dummy: [0, 185, 0], woofer_dummy: [0, -130, 0], tweeter_dummy: [0, -130, 0],
    tweeter_clamp: [0, -70, 0], clamp_screws_dummy: [0, -45, 0]
  },
  vortex: {
    body: [0, 80, 0], port: [0, 210, 0], foot: [0, 80, -70], foot_cover: [0, 80, -110], crossover_dummy: [0, -55, 0],
    baffle: [0, -110, 0], woofer_dummy: [0, -210, 0], tweeter_dummy: [0, -230, 0],
    tweeter_clamp: [0, -170, 0], clamp_screws_dummy: [0, -145, 0]
  },
  geyser: {
    body: [0, 0, 0], cover: [0, 190, 0], amp_dummy: [0, 110, 0], woofer_dummy: [0, 0, 150], fullrange_dummy: [0, -90, 0]
  }
};
// Where each model is first seen from, and how close (1 = the whole model always fits)
const VIEW = { classic: { from: [-0.62, -1, 0.38], near: 1.02 }, vortex: { from: [-1.25, -1, 0.42], near: 0.84 },
  geyser: { from: [-0.6, -1, 0.62], near: 0.95 } };
const CUT_X = 0.3; // mm, just off the middle, where the port halves meet
const CREASE = 0.6; // radians: sharper edges than this stay sharp

async function load(name) {
  const get = async (file) => {
    const r = await fetch(file);
    if (!r.ok) throw new Error(file + ": " + r.status);
    return r;
  };
  const [info, bin] = await Promise.all([
    get(`models/${name}.json`).then((r) => r.json()),
    get(`models/${name}.bin`).then((r) => r.arrayBuffer())
  ]);
  return info.parts.map((p) => {
    const q = new Int16Array(bin, p.positions, p.vertices * 3);
    const xyz = new Float32Array(q.length);
    for (let i = 0; i < q.length; i++) xyz[i] = (q[i] + 32767) * p.scale[i % 3] + p.min[i % 3];
    const g = new BufferGeometry();
    g.setAttribute("position", new BufferAttribute(xyz, 3));
    g.setIndex(new BufferAttribute(new Uint32Array(bin, p.indices, p.triangles * 3), 1));
    return { name: p.name, color: p.color, geometry: toCreasedNormals(g, CREASE) };
  });
}

function setup(root) {
  const name = root.dataset.model;
  const view = VIEW[name] || VIEW.classic;
  const stage = root.querySelector(".stage");
  const status = root.querySelector(".stage-status");
  const cut = root.querySelector("[data-cut]");
  const apart = root.querySelector("[data-apart]");
  const reset = root.querySelector("[data-reset]");

  let renderer;
  try {
    renderer = new WebGLRenderer({ antialias: true, alpha: true, stencil: true });
  } catch {
    status.textContent = "This browser cannot show the 3D model.";
    return;
  }
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  renderer.localClippingEnabled = true;
  stage.prepend(renderer.domElement);
  renderer.domElement.setAttribute("aria-hidden", "true");

  const scene = new Scene();
  const camera = new PerspectiveCamera(28, 1, 10, 6000);
  camera.up.set(0, 0, 1);
  scene.add(new HemisphereLight(0xffffff, 0x666666, 1.35));
  const lamp = new DirectionalLight(0xffffff, 2.3);
  camera.add(lamp);
  lamp.position.set(-0.5, 1.6, 0.1);
  scene.add(camera);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enablePan = false;
  controls.enableDamping = false;
  controls.minPolarAngle = 0.1;
  controls.maxPolarAngle = Math.PI - 0.1;

  const plane = new Plane(new Vector3(1, 0, 0), -CUT_X); // keeps x > CUT_X
  const box = new Box3();
  const parts = [];
  let queued = false;
  const render = () => {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => { queued = false; renderer.render(scene, camera); });
  };
  controls.addEventListener("change", render);

  function frame(fromCut) {
    const size = box.getSize(new Vector3()), mid = box.getCenter(new Vector3());
    const r = size.length() / 2;
    const fit = Math.min(1, camera.aspect);
    const dist = (r / Math.sin((camera.fov * Math.PI) / 360) / fit) * view.near * (1 + 1.1 * (Number(apart.value) / 100));
    const dir = (fromCut ? new Vector3(-1, -0.42, 0.28) : new Vector3(...view.from)).normalize();
    controls.target.copy(mid);
    camera.position.copy(mid).addScaledVector(dir, dist);
    controls.minDistance = r * 0.8;
    controls.maxDistance = dist * 3;
    controls.update();
    render();
  }

  function update() {
    const on = cut.checked, t = Number(apart.value) / 100;
    parts.forEach((p) => {
      const o = p.offset;
      p.group.position.set(0, o[1] * t, o[2] * t);
      p.solid.material.clippingPlanes = on ? [plane] : null;
      p.solid.material.needsUpdate = p.on !== on;
      p.on = on;
      p.cap.visible = p.back.visible = p.front.visible = on;
    });
    render();
  }

  function resize() {
    const w = stage.clientWidth, h = stage.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    render();
  }

  load(name).then((list) => {
    list.forEach((p) => { p.geometry.computeBoundingBox(); box.union(p.geometry.boundingBox); });
    const mid = box.getCenter(new Vector3());
    const span = box.getSize(new Vector3()).length() * 2;
    const table = EXPLODE[name] || {};
    list.forEach((p, i) => {
      const group = new Group();
      const solid = new Mesh(p.geometry, new MeshStandardMaterial({ color: p.color, roughness: 0.62, metalness: 0, side: FrontSide }));
      solid.renderOrder = 100;
      // Fill the cut faces: count surfaces behind the plane in the stencil buffer, then paint where the plane is inside
      const count = (side, op) => {
        const m = new MeshBasicMaterial({ colorWrite: false, depthWrite: false, depthTest: false, side, clippingPlanes: [plane] });
        m.stencilWrite = true;
        m.stencilFunc = AlwaysStencilFunc;
        m.stencilFail = m.stencilZFail = m.stencilZPass = op;
        const mesh = new Mesh(p.geometry, m);
        mesh.renderOrder = i + 1;
        return mesh;
      };
      const back = count(BackSide, IncrementWrapStencilOp), front = count(FrontSide, DecrementWrapStencilOp);
      const capMat = new MeshBasicMaterial({ color: p.color, side: BackSide });
      capMat.color.lerp(capMat.color.clone().set("#ffffff"), 0.35);
      capMat.stencilWrite = true;
      capMat.stencilRef = 0;
      capMat.stencilFunc = NotEqualStencilFunc;
      capMat.stencilFail = capMat.stencilZFail = capMat.stencilZPass = ReplaceStencilOp;
      const cap = new Mesh(new PlaneGeometry(span * 2, span * 2), capMat);
      cap.rotation.y = Math.PI / 2;
      cap.position.set(CUT_X, mid.y, mid.z);
      cap.renderOrder = i + 1.1;
      cap.onAfterRender = (r) => r.clearStencil();
      group.add(back, front, cap, solid);
      scene.add(group);
      const c = p.geometry.boundingBox.getCenter(new Vector3());
      parts.push({ group, solid, cap, back, front, on: null, offset: table[p.name] || [0, Math.sign(c.y - mid.y) * 120, 0] });
    });
    status.remove();
    resize();
    frame(false);
    update();
    root.dataset.ready = "true";
  }).catch(() => { status.textContent = "The 3D model could not be loaded."; });

  cut.addEventListener("change", () => { update(); frame(cut.checked); });
  let zoom = 1;
  apart.addEventListener("input", () => {
    const next = 1 + 1.1 * (Number(apart.value) / 100);
    camera.position.sub(controls.target).multiplyScalar(next / zoom).add(controls.target);
    zoom = next;
    controls.update();
    update();
  });
  reset.addEventListener("click", () => { cut.checked = false; apart.value = 0; zoom = 1; update(); frame(false); });
  stage.addEventListener("keydown", (e) => {
    const step = { ArrowLeft: [-0.15, 0], ArrowRight: [0.15, 0], ArrowUp: [0, -0.12], ArrowDown: [0, 0.12] }[e.key];
    if (!step) return;
    e.preventDefault();
    const v = camera.position.clone().sub(controls.target);
    v.applyAxisAngle(new Vector3(0, 0, 1), step[0]);
    const axis = new Vector3(0, 0, 1).cross(v).normalize();
    const angle = Math.acos(v.z / v.length()) + step[1];
    if (angle > 0.12 && angle < Math.PI - 0.12) v.applyAxisAngle(axis, step[1]);
    camera.position.copy(controls.target).add(v);
    controls.update();
    render();
  });
  new ResizeObserver(resize).observe(stage);
}

// Start each viewer only when it comes near the screen
const watch = new IntersectionObserver((entries) => {
  entries.forEach((e) => {
    if (!e.isIntersecting) return;
    watch.unobserve(e.target);
    setup(e.target);
  });
}, { rootMargin: "400px" });
document.querySelectorAll("[data-model]").forEach((el) => watch.observe(el));
