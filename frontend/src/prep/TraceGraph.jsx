// Visualise the actual sample. Array positions always use zero-based indices.
function NetworkDiagram({ frame }) {
  const [n, ...edges] = frame.values,
    weighted = frame.chart === 'weighted',
    links = []
  const points = Array.from({ length: n }, (_, i) => [
    165 + 122 * Math.cos((i * 2 * Math.PI) / n - 1.57),
    111 + 85 * Math.sin((i * 2 * Math.PI) / n - 1.57),
  ])
  for (let i = 0; i < edges.length; i += weighted ? 3 : 2)
    links.push(edges.slice(i, i + 3))
  return (
    <svg
      viewBox="0 0 330 222"
      className="traceNodes"
      role="img"
      aria-label="Graph of the sample connections"
    >
      <defs>
        <marker
          id="toNode"
          markerWidth="5"
          markerHeight="5"
          refX="4"
          refY="2.5"
          orient="auto"
        >
          <path d="M0 0L5 2.5L0 5Z" fill="#807aa4" />
        </marker>
      </defs>
      {links.map(([x, y, w], i) => {
        const [a, b] = points[x],
          [c, d] = points[y],
          angle = Math.atan2(d - b, c - a)
        return (
          <g key={i}>
            <line
              x1={a}
              y1={b}
              x2={c - 18 * Math.cos(angle)}
              y2={d - 18 * Math.sin(angle)}
              stroke="#807aa4"
              strokeWidth="2"
              markerEnd="url(#toNode)"
            />
            {weighted && (
              <text
                x={(a + c) / 2}
                y={(b + d) / 2 - 5}
                fill="#4523a7"
                style={{ paintOrder: 'stroke', stroke: '#fff', strokeWidth: 4 }}
              >
                {w}
              </text>
            )}
          </g>
        )
      })}
      {points.map(([x, y], i) => (
        <g key={i} transform={'translate(' + x + ',' + y + ')'}>
          <circle r={16} fill={frame.at.includes(i) ? '#5038cf' : '#dfdafa'} />
          <text y={5} fill={frame.at.includes(i) ? 'white' : '#342c52'}>
            {i}
          </text>
        </g>
      ))}
    </svg>
  )
}
function Nodes({ frame, tree }) {
  const a = frame.values
  const coords = a.map((_, i) => {
    if (tree) {
      const layer = Math.floor(Math.log2(i + 1)),
        width = 2 ** layer
      return [((i + 1 - width + 0.5) * 324) / width, 24 + layer * 64]
    }
    const angle = (i * 2 * Math.PI) / a.length - Math.PI / 2
    return [162 + 115 * Math.cos(angle), 99 + 77 * Math.sin(angle)]
  })
  const lines = tree
    ? a.slice(1).map((_, j) => [j >> 1, j + 1])
    : a.map((v, i) => [i, v]).filter(([, v]) => v >= 0)
  return (
    <svg
      className="traceNodes"
      viewBox="0 0 324 205"
      role="img"
      aria-label={
        tree
          ? 'Complete tree with active nodes in violet'
          : 'Arrows point from each index to its next index. Active indices in violet.'
      }
    >
      <defs>
        <marker
          id="edgeTip"
          viewBox="0 0 10 10"
          refX="8"
          refY="5"
          markerWidth="6"
          markerHeight="6"
          orient="auto-start-reverse"
        >
          <path fill="#656497" d="M0 0L10 5L0 10Z" />
        </marker>
      </defs>
      {lines.map(([i, j]) => {
        const [x, y] = coords[i],
          [u, v] = coords[j],
          angle = Math.atan2(v - y, u - x)
        return (
          <line
            key={i + '-' + j}
            x1={x}
            y1={y}
            x2={u - 21 * Math.cos(angle)}
            y2={v - 21 * Math.sin(angle)}
            markerEnd={tree ? undefined : 'url(#edgeTip)'}
            stroke="#656497"
            strokeWidth={1.8}
          />
        )
      })}
      {coords.map(([x, y], i) => (
        <g key={i} transform={'translate(' + x + ' ' + y + ')'}>
          <circle r="17" fill={frame.at.includes(i) ? '#5843db' : '#e4e1f9'} />
          <text
            y="5"
            fill={frame.at.includes(i) ? 'white' : '#262440'}
            textAnchor="middle"
          >
            {tree ? a[i] : i}
          </text>
          {tree && (
            <text y="30" className="sub" textAnchor="middle">
              i={i}
            </text>
          )}
          {!tree && a[i] === -1 && (
            <text y="30" className="sub" textAnchor="middle">
              end
            </text>
          )}
        </g>
      ))}
    </svg>
  )
}
export default function TraceGraph({ frame: s, topic }) {
  if (s.chart && s.chart !== 'bars') return <NetworkDiagram frame={s} />
  if (!s.chart && ['Graphs', 'Trees', 'Linked Lists'].includes(topic))
    return (
      <div>
        <small>
          {topic === 'Trees'
            ? 'Node values · indices below'
            : 'Index links · follow the arrows'}{' '}
          · violet marks the current step
        </small>
        <Nodes tree={topic === 'Trees'} frame={s} />
      </div>
    )
  if (topic === 'Bit Manipulation') {
    const size = Math.max(4, ...s.values.map((x) => x.toString(2).length))
    return (
      <div>
        <small>Binary values · active positions in violet</small>
        <div className="bitSteps">
          {s.values.map((x, i) => (
            <div key={i} className={s.at.includes(i) ? 'lit' : ''}>
              <span>{x}</span>
              <b>{x.toString(2).padStart(size, '0')}</b>
            </div>
          ))}
        </div>
      </div>
    )
  }
  return (
    <>
      <small>Sample sequence · active positions in violet</small>
      <div className="histogram">
        {s.values.map((x, i) => (
          <div key={i} className={s.at.includes(i) ? 'lit' : ''}>
            <strong>{x}</strong>
            <i
              style={{
                height:
                  10 +
                  (68 * Math.abs(x)) / Math.max(1, ...s.values.map(Math.abs)) +
                  'px',
              }}
            />
            <small>{i}</small>
          </div>
        ))}
      </div>
    </>
  )
}
