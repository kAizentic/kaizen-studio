"use client";
// Free-drag reposition for one element. In edit mode a ✜ handle appears; dragging stores an {x,y}
// px offset (keyed by `movePath`) in content.offsets, applied as a `translate` COMPOSED onto the
// element's own transform. The offset persists into the live render too (it's derived from saved
// data, not from edit mode), so "move it, then Done editing to see it" works.
//
// THE RULE (transform ownership): never put Movable ON the node GSAP animates. Put it on a static
// element (A), or on a wrapper/parent GSAP leaves alone (B) — e.g. a fan card's static tilt slot
// (GSAP animates the inner card), or a span around a scaled word. Then the drag offset and the
// scroll motion compose instead of clobbering each other. `translate` is layout-neutral (siblings
// don't reflow) and survives responsive resizes better than absolute coords (it's a delta).
import { useEffect, useRef, useState } from 'react';
import { useCms } from './ContentProvider';

export function Movable(
  { movePath, as: Tag = 'div', className, style, positioned, label, children }:
  {
    movePath: string;
    as?: any;
    className?: string;
    style?: React.CSSProperties;
    /** True if the element is already positioned (absolute/sticky) via its own classes — then we
     *  must NOT override `position`. Default false → set `position: relative` so the handle anchors
     *  and z-index applies, a no-op for an in-flow element's placement. */
    positioned?: boolean;
    label?: string;
    children: React.ReactNode;
  },
) {
  const cms = useCms();
  const off = cms?.getOffset(movePath) ?? { x: 0, y: 0 };
  const editing = !!cms?.editing && !!movePath;
  const [dragging, setDragging] = useState(false);
  const drag = useRef<{ sx: number; sy: number; ox: number; oy: number } | null>(null);

  useEffect(() => {
    if (!dragging) return;
    const onMove = (e: PointerEvent) => {
      const d = drag.current;
      if (!d || !cms) return;
      cms.setOffset(movePath, { x: d.ox + (e.clientX - d.sx), y: d.oy + (e.clientY - d.sy) });
    };
    const onUp = () => { drag.current = null; setDragging(false); };
    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerup', onUp);
    return () => { window.removeEventListener('pointermove', onMove); window.removeEventListener('pointerup', onUp); };
  }, [dragging, cms, movePath]);

  const moved = off.x !== 0 || off.y !== 0;
  const translate = moved ? `translate(${off.x}px, ${off.y}px)` : undefined;
  // Drag translate FIRST (outermost, applied last) so the offset is screen-space even when the
  // element's own transform rotates its axes (e.g. tilted fan cards).
  const transform = [translate, style?.transform].filter(Boolean).join(' ') || undefined;

  if (!editing) return <Tag className={className} style={{ ...style, transform }} data-cms-movable={movePath}>{children}</Tag>;

  return (
    <Tag
      className={className}
      style={{
        ...style,
        transform,
        ...(positioned ? null : { position: 'relative' }),
        ...(dragging ? { zIndex: 60, outline: '1.5px solid #C8893A' } : null),
      }}
      data-cms-movable={movePath}
    >
      <span
        data-cms-ui=""
        onPointerDown={(e) => {
          e.preventDefault();
          e.stopPropagation();
          cms!.beginGesture();
          drag.current = { sx: e.clientX, sy: e.clientY, ox: off.x, oy: off.y };
          setDragging(true);
        }}
        title={label ? `Move ${label}` : 'Move — drag to reposition'}
        style={{
          position: 'absolute', top: -11, left: -11, zIndex: 61, width: 22, height: 22,
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          background: '#C8893A', color: '#0a0f11', borderRadius: 6, cursor: 'grab',
          touchAction: 'none', font: '700 13px/1 system-ui', boxShadow: '0 2px 8px rgba(0,0,0,.45)',
          userSelect: 'none',
        }}
      >
        ✜
      </span>
      {children}
    </Tag>
  );
}
