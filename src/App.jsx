import { useState } from 'react';
import { FightScene } from './scene/FightScene.jsx';
import { Logo } from './interface/Logo.jsx';
import { MovesPanel } from './interface/MovesPanel.jsx';
import { TopBar } from './interface/TopBar.jsx';

// Puts the interface on top of the 3D view
export function App() {
  // 'orthodox' or 'southpaw'
  const [stance, setStance] = useState('orthodox');
  // The moves in order, such as [{ id: 1, name: 'Jab' }, { id: 2, name: 'Cross' }]
  const [sequence, setSequence] = useState([]);

  function flipStance() {
    setStance(stance === 'orthodox' ? 'southpaw' : 'orthodox');
  }

  return (
    <>
      <FightScene stance={stance} />

      {/* pointer-events-none lets the mouse reach the 3D view around the bar */}
      <div className="pointer-events-none fixed inset-x-0 top-0 px-3.5 pt-2.5">
        <Logo />
        <TopBar stance={stance} onFlipStance={flipStance} />
      </div>

      <MovesPanel sequence={sequence} onSequenceChange={setSequence} />
    </>
  );
}
