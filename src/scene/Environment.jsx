// Width and length of the ground, in meters
const groundSize = 10;

// The 3D world around the fighters: background, lights, ground and grid
export function Environment() {
  return (
    <>
      {/* OPTIONAL: dark background color */}
      <color attach="background" args={['#1a1d24']} />

      {/* OPTIONAL: soft light from everywhere, so shadowed sides aren't black */}
      <ambientLight color="white" intensity={0.6} />
      {/* A light that shines in one direction, like the sun */}
      <directionalLight color="white" intensity={2.5} position={[3, 4, 5]} />

      {/* The ground, rotated to lie flat (planes start upright) */}
      <mesh rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[groundSize, groundSize]} />
        <meshStandardMaterial color="#4a4f59" />
      </mesh>

      {/* Grid lines, 1 square per meter, lifted slightly so they don't flicker against the ground */}
      <gridHelper args={[groundSize, groundSize, '#9aa3b2', '#666d7a']} position={[0, 0.01, 0]} />
    </>
  );
}
