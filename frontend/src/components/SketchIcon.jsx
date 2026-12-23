import { useId } from "react";

// Hand-drawn style icons. Each path is slightly wobbly on purpose, and the
// icon is drawn twice (a faint line behind a darker one) like pencil sketching.
const PATHS = {
  user: [
    "M12 4.2c2.1-.1 3.6 1.5 3.5 3.5-.1 2-1.6 3.4-3.6 3.3-2-.1-3.5-1.5-3.4-3.5.1-1.9 1.4-3.3 3.5-3.3z",
    "M4.6 20c.4-3.6 3.4-5.6 7.5-5.5 4 .1 6.9 2.1 7.4 5.6",
  ],
  lock: [
    "M5.6 10.8c4.2-.3 8.6-.3 12.8 0 .3 2.9.3 5.6 0 8.4-4.2.4-8.6.4-12.8 0-.3-2.8-.3-5.5 0-8.4z",
    "M8.3 10.6C8 7.4 8.8 4.6 12 4.4c3.2.2 4 3 3.7 6.2",
    "M12 14.2v2.6",
  ],
  eye: [
    "M2.8 12.2C5.4 7.6 8.6 5.9 12 6c3.6.1 6.6 2 9.2 6.1-2.6 4.4-5.6 6.1-9.2 6-3.4-.1-6.7-1.6-9.2-5.9z",
    "M12 9.6c1.5 0 2.5 1 2.5 2.4s-1 2.5-2.5 2.5-2.6-1-2.5-2.5c0-1.4 1-2.4 2.5-2.4z",
  ],
  eyeOff: [
    "M2.8 12.2C5.4 7.6 8.6 5.9 12 6c3.6.1 6.6 2 9.2 6.1-2.6 4.4-5.6 6.1-9.2 6-3.4-.1-6.7-1.6-9.2-5.9z",
    "M12 9.6c1.5 0 2.5 1 2.5 2.4s-1 2.5-2.5 2.5-2.6-1-2.5-2.5c0-1.4 1-2.4 2.5-2.4z",
    "M4 4.5L20 19.6",
  ],
  chart: [
    "M4 4.5v15.4c5 .3 10.4.3 16 0",
    "M6.6 15.4l4-4.6 3.2 2.8 5-6.2",
    "M16.2 7.5l2.8.1-.1 2.9",
  ],
  briefcase: [
    "M3.8 8.6c5.4-.4 10.8-.4 16.4 0 .4 3.6.4 7 0 10.6-5.4.4-11 .4-16.4 0-.4-3.6-.4-7 0-10.6z",
    "M9 8.4C8.8 6.4 9.2 5.2 12 5c2.8.2 3.2 1.4 3 3.4",
    "M3.9 13.2c5.4.5 10.8.5 16.2 0",
  ],
  news: [
    "M5 4.8c4.8-.4 9.6-.4 14.2 0 .4 4.8.4 9.6 0 14.4-4.8.4-9.6.4-14.2 0-.4-4.8-.4-9.6 0-14.4z",
    "M8 9h8M8 12.4h8M8 15.8h4.8",
  ],
  bulb: [
    "M12 3.8c-3.2.1-5.4 2.5-5.3 5.5.1 2.1 1.2 3.3 2.4 4.5.6.6.9 1.2.9 2.2h4c0-1 .3-1.6.9-2.2 1.2-1.2 2.3-2.4 2.4-4.5.1-3-2.1-5.4-5.3-5.5z",
    "M9.6 18.6h4.8M10.4 20.8h3.2",
  ],
  shield: [
    "M12 3.6c2.6 1.6 5 2.2 7.4 2.4-.2 6.2-2 11.2-7.4 14.4-5.4-3.2-7.2-8.2-7.4-14.4C7 5.8 9.4 5.2 12 3.6z",
    "M8.8 12.2l2.4 2.6 4.2-5",
  ],
  robot: [
    "M5.2 8.6c4.6-.4 9-.4 13.6 0 .4 3.2.4 6 0 9.2-4.6.4-9 .4-13.6 0-.4-3.2-.4-6 0-9.2z",
    "M12 8.4V5.2",
    "M12 3.4c.6 0 1 .4 1 .9s-.4.9-1 .9-1-.4-1-.9.4-.9 1-.9z",
    "M9.2 12.4v1.4M14.8 12.4v1.4",
    "M9.6 16c1.6.8 3.2.8 4.8 0",
    "M3.4 12v3M20.6 12v3",
  ],
  arrow: [
    "M4.5 12.3c5 .1 10 0 15 0",
    "M14.2 7c2 1.8 3.8 3.6 5.6 5.3-1.8 1.7-3.6 3.5-5.6 5.2",
  ],
};

function SketchIcon({ name, size = 22, title, className = "" }) {
  const id = useId().replace(/:/g, "");
  const paths = PATHS[name];
  if (!paths) return null;

  const lines = paths.map((d) => <path key={d} d={d} />);

  return (
    <svg
      className={`sketch-icon ${className}`}
      viewBox="0 0 24 24"
      width={size}
      height={size}
      fill="none"
      stroke="currentColor"
      strokeLinecap="round"
      strokeLinejoin="round"
      role={title ? "img" : undefined}
      aria-hidden={title ? undefined : true}
      focusable="false"
    >
      {title && <title>{title}</title>}

      <defs>
        <filter id={id} x="-10%" y="-10%" width="120%" height="120%">
          <feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves="2" seed="7" result="noise" />
          <feDisplacementMap in="SourceGraphic" in2="noise" scale="2.4" />
        </filter>
      </defs>

      <g filter={`url(#${id})`}>
        <g strokeWidth="1.4" opacity="0.55" transform="translate(0.9 0.7) rotate(0.8 12 12)">
          {lines}
        </g>
        <g strokeWidth="2">{lines}</g>
      </g>
    </svg>
  );
}

export default SketchIcon;
