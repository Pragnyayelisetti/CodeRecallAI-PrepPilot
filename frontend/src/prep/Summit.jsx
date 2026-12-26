// An isometric route shared by the account screen and the practice workspace.
const steps = [
  [112, 322, 0],
  [275, 233, 1],
  [439, 275, 2],
  [600, 150, 3],
]
function KeyCap({ x, y, n }) {
  const end = n === 3
  return (
    <g transform={`translate(${x} ${y})`}>
      <ellipse rx="92" ry="46" cy="42" fill="#080727" opacity=".4" />
      {[26, 13, 0].map((v, i) => (
        <g key={v} transform={`translate(0 ${v})`}>
          <path
            d="M-78 0v10q0 5 9 10L-9 51q9 5 18 0l60-31q9-5 9-10V0"
            fill={end ? '#719435' : '#5541aa'}
          />
          <path
            d="M0 43v11q4 0 9-3l60-31q9-5 9-10V0"
            fill={end ? '#4a7639' : '#332578'}
          />
          <path
            d="M-70-7-10-39q10-5 20 0L70-7Q86 0 70 8L10 40Q0 45-10 40L-70 8Q-86 0-70-7Z"
            fill={
              i === 2 ? (end ? 'url(#limeKey)' : 'url(#violetKey)') : '#251d56'
            }
            stroke={end ? '#e0ffa0' : '#b2a5ff'}
            strokeWidth={i === 2 ? 2 : 1.2}
          />
        </g>
      ))}
      <g
        transform="matrix(.86 .46 -.86 .46 0 0)"
        fill="none"
        stroke={end ? '#26331c' : 'white'}
        strokeWidth="5"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        {n === 0 && <path d="M-7-19h-11v38h11M7-19h11v38H7M-4-4h8M-4 5h8" />}
        {n === 1 && (
          <>
            <path d="M-15 10V0h30v10M0 0v-10" />
            {[
              [0, -16],
              [-15, 16],
              [15, 16],
            ].map(([cx, cy]) => (
              <circle key={cx} cx={cx} cy={cy} r="6" />
            ))}
          </>
        )}
        {n === 2 && <path d="M-13-13-25 0l12 13M13-13 25 0 13 13M5-20-5 20" />}
        {end && (
          <>
            <circle r="19" />
            <path d="m-8 1 6 6 12-14" />
          </>
        )}
      </g>
      {end && (
        <g transform="translate(19 -18)">
          <path
            d="M0 4v-81"
            stroke="#f8ffdf"
            strokeWidth="4"
            strokeLinecap="round"
          />
          <path d="M2-74q25-18 48-6v31q-24-12-48 6" fill="#ccff73" />
        </g>
      )}
    </g>
  )
}
export function Summit() {
  return (
    <svg
      viewBox="0 0 720 440"
      preserveAspectRatio="xMidYMax meet"
      className="summit"
      aria-hidden="true"
    >
      <defs>
        <linearGradient id="limeKey" x2=".6" y2="1">
          <stop stopColor="#f3ffc3" />
          <stop offset="1" stopColor="#b6f758" />
        </linearGradient>
        <linearGradient id="violetKey" x2=".5" y2="1">
          <stop stopColor="#bfb3ff" />
          <stop offset="1" stopColor="#6851ee" />
        </linearGradient>
        <pattern
          id="mesh"
          width="104"
          height="54"
          patternUnits="userSpaceOnUse"
        >
          <path
            d="M0 0 104 54M104 0 0 54"
            stroke="#ada5ff"
            strokeOpacity=".2"
            fill="none"
          />
          <circle cx="52" cy="27" r="2" fill="#9387ed" opacity=".45" />
        </pattern>
        <linearGradient id="fade" x2="0" y2="1">
          <stop stopColor="#fff" stopOpacity="0" />
          <stop offset=".54" stopColor="#fff" />
        </linearGradient>
        <mask id="mask">
          <rect width="720" height="440" fill="url(#fade)" />
        </mask>
      </defs>
      <path d="M0 0h720v440H0Z" fill="url(#mesh)" mask="url(#mask)" />
      <g stroke="#9282ff" fill="none" strokeWidth="2" opacity=".74">
        <path d="m-6 273 132-68-95-49M178 446l114-60 99 51m123-96 84-45 47 25 108-56M305 213l158-83-68-36" />
        <path
          strokeDasharray="5 8"
          d="M-10 405 380 202l47 25 286-153M500 446l190-99M2 228l166-86"
        />
      </g>
      <path
        d="m-32 393 145-71 163-89 114 60 48-21 65-37-34-19 131-66 167 89"
        fill="none"
        stroke="#cfff75"
        strokeWidth="4"
        strokeDasharray="6 10"
        strokeLinecap="round"
      />
      {steps.map(([x, y, n]) => (
        <KeyCap key={n} x={x} y={y} n={n} />
      ))}
      {[
        [92, 155],
        [362, 114],
        [578, 339],
        [661, 283],
        [224, 383],
        [176, 203],
        [464, 178],
      ].map(([x, y], i) => (
        <g key={i} transform={`translate(${x} ${y})`}>
          <path
            d="M-6 0H6M0-6V6"
            stroke={i % 2 ? '#cfff75' : '#e1dcff'}
            strokeWidth="2"
            strokeLinecap="round"
          />
        </g>
      ))}
    </svg>
  )
}
export function Brand() {
  return (
    <div className="brand">
      <img src="/favicon.svg" alt="" />
      CodeRecall
    </div>
  )
}
