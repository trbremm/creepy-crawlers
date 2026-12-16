/** Two volume-preserving shear modes of a single capsule. SI units. */
export const capsule = Object.freeze({ radius: 0.03, length: 0.10, shearModulus: 16000, platenStiffness: 2200 });

export function capsuleVolume({ radius: r, length: l }) {
  return Math.PI * r * r * (l + 4 * r / 3);
}

export function shearPoint([x, y, z], [sx, sy]) {
  return [x + sx * z, y + sy * z, z];
}

export function capsuleCollisionShape(body, strain) {
  const [x, y] = strain;
  const stretch = Math.hypot(x, y, 1);
  const length = body.length * stretch;
  const volume = capsuleVolume(body) / Math.PI;
  let radius = body.radius / Math.sqrt(stretch);
  for (let k = 0; k < 4; k++) {
    radius -= (radius ** 2 * (length + 4 * radius / 3) - volume) /
      (radius * (2 * length + 4 * radius));
  }
  const w = Math.sqrt((1 + 1 / stretch) / 2);
  return { radius, length, quat: [w, -y / (2 * w * stretch), x / (2 * w * stretch), 0] };
}

export function platenEquilibrium(body, indentation, rest = [0, 0]) {
  const { length, radius, shearModulus, platenStiffness } = body;
  const stiffness = shearModulus * capsuleVolume(body);
  // A positive-side platen compresses the distal cap. In this direction the
  // sheared cap's support point lies on its equator, at material z = length.
  // Solve about the displaced rest shear. A platen cannot pull the cap
  // back into contact if it has already moved away from the support.
  const strain = indentation.map((depth,i) => rest[i] -
    platenStiffness * Math.max(0, depth + rest[i]*length) * length /
    (stiffness + platenStiffness * length ** 2));
  const support = strain.map(value => radius + value * length);
  const reaction = support.map((value, k) => platenStiffness * Math.max(0, value - radius + indentation[k]));
  return { strain, reaction, support };
}

export function capsuleMesh({ radius, length }, sides = 48, capRings = 12) {
  const profile = [];
  for (let k = 0; k <= capRings; k++) {
    const angle = Math.PI / 2 * k / capRings;
    profile.push([radius * Math.sin(angle), -radius * Math.cos(angle)]);
  }
  for (let k = 0; k <= capRings; k++) {
    const angle = Math.PI / 2 * k / capRings;
    profile.push([radius * Math.cos(angle), length + radius * Math.sin(angle)]);
  }
  const rings = profile.map(([r, z]) => Array.from({ length: sides }, (_, k) => {
    const angle = 2 * Math.PI * k / sides;
    return [r * Math.cos(angle), r * Math.sin(angle), z];
  }));
  const faces = [];
  for (let i = 0; i < rings.length - 1; i++) {
    for (let k = 0; k < sides; k++) {
      const current = i * sides + k;
      const next = i * sides + (k + 1) % sides;
      faces.push([current, next, next + sides], [current, next + sides, current + sides]);
    }
  }
  return { rings, faces };
}

export function meshVolume(vertices, faces) {
  let volume = 0;
  for (const [i, j, k] of faces) {
    const [ax, ay, az] = vertices[i], [bx, by, bz] = vertices[j], [cx, cy, cz] = vertices[k];
    volume += ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx);
  }
  return volume / 6;
}
