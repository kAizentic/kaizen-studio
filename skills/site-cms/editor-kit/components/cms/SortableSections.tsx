"use client";
// Renders the site's sections in their content order. In edit mode each gets a grip bar (⠿ drag +
// ↑/↓) to reorder; the new order persists to site-content.json (the sections[] array order). Preview
// mode renders them plain. `render(section, i)` returns the section's component for a given section
// object — typically your existing `switch (section.type)`.
//
//   <SortableSections render={(s) => <SectionSwitch key={s.id} section={s} />} />
//
// Reorder is one undo step per drag (coalesced). Note: this reorders WHOLE sections; free-dragging
// individual elements within a section is <Movable>.
import { Fragment, useEffect, useRef, useState } from 'react';
import { useCms } from './ContentProvider';

export function SortableSections({ render }: { render: (section: any, i: number) => React.ReactNode }) {
  const cms = useCms();
  const sections: any[] = cms?.sections ?? [];
  const editing = !!cms?.editing;
  const [dragId, setDragId] = useState<string | null>(null);
  const rows = useRef<Record<string, HTMLDivElement | null>>({});

  useEffect(() => {
    if (!dragId) return;
    const clear = () => setDragId(null);
    window.addEventListener('pointerup', clear);
    return () => window.removeEventListener('pointerup', clear);
  }, [dragId]);

  if (!editing) {
    return <>{sections.map((s, i) => <Fragment key={s.id}>{render(s, i)}</Fragment>)}</>;
  }

  const onPointerMove = (e: React.PointerEvent) => {
    if (!dragId || !cms) return;
    const target = sections.findIndex((s) => {
      const r = rows.current[s.id]?.getBoundingClientRect();
      return r && e.clientY >= r.top && e.clientY <= r.bottom;
    });
    if (target === -1) return;
    const from = sections.findIndex((s) => s.id === dragId);
    if (target !== from) cms.reorder(from, target);
  };

  return (
    <div onPointerMove={onPointerMove}>
      {sections.map((s, i) => (
        <div
          key={s.id}
          ref={(el) => { rows.current[s.id] = el; }}
          style={{ position: 'relative', outline: dragId === s.id ? '2px solid #C8893A' : '1px dashed rgba(200,137,58,.35)', outlineOffset: -1 }}
        >
          <div style={{ position: 'sticky', top: 0, zIndex: 40, display: 'flex', alignItems: 'center', gap: 10, padding: '6px 10px', background: 'rgba(10,15,17,.82)', backdropFilter: 'blur(4px)', font: '600 12px/1 ui-monospace, monospace', color: '#fff' }}>
            <span
              onPointerDown={() => { cms!.beginGesture(); setDragId(s.id); }}
              title="drag to reorder"
              style={{ cursor: 'grab', fontSize: 16, color: 'rgba(255,255,255,.5)', touchAction: 'none', padding: '2px 4px' }}
            >⠿</span>
            <span style={{ color: '#C8893A' }}>{s.id}</span>
            <span style={{ color: 'rgba(255,255,255,.4)' }}>{i + 1}/{sections.length}</span>
            <button onClick={() => { if (i > 0) { cms!.beginGesture(); cms!.reorder(i, i - 1); } }} disabled={i === 0} style={gripBtn}>↑</button>
            <button onClick={() => { if (i < sections.length - 1) { cms!.beginGesture(); cms!.reorder(i, i + 1); } }} disabled={i === sections.length - 1} style={gripBtn}>↓</button>
          </div>
          {render(s, i)}
        </div>
      ))}
    </div>
  );
}

const gripBtn: React.CSSProperties = {
  border: '1px solid rgba(255,255,255,.25)', background: 'transparent', color: '#fff',
  borderRadius: 6, width: 22, height: 22, cursor: 'pointer', lineHeight: 1, fontSize: 12,
};
