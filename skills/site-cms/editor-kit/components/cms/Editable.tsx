"use client";
// One editable text field bound to a content path. Renders the value via the chosen element;
// in edit mode it becomes contentEditable and commits on blur (so React never re-renders mid-type
// and the caret stays put). whiteSpace:pre-wrap means "\n" shows as a line break in both modes.
import { createElement } from 'react';
import { useCms } from './ContentProvider';

export function Editable(
  { as = 'span', path, initial = '', className }:
  { as?: any; path?: string; initial?: string; className?: string },
) {
  const cms = useCms();
  const value = cms && path ? (cms.get(path) ?? initial) : initial;
  const editing = !!cms?.editing && !!path;

  return createElement(as, {
    className,
    style: {
      whiteSpace: 'pre-wrap',
      ...(editing ? { outline: '1px dashed rgba(127,127,127,.5)', outlineOffset: '2px', cursor: 'text' } : {}),
    },
    contentEditable: editing || undefined,
    suppressContentEditableWarning: true,
    'data-cms': path,
    onBlur: editing
      ? (e: any) => {
          // textContent (not innerText) so CSS text-transform (e.g. uppercase
          // eyebrows) doesn't get baked into the saved value.
          const t = e.currentTarget.textContent ?? '';
          if (t !== value) cms!.set(path!, t);
        }
      : undefined,
  }, value);
}
