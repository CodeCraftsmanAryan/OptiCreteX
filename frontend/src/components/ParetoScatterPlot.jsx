
import { useMemo, useState } from 'react'
import {
  CartesianGrid,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from 'recharts'

function ParetoScatterPlot({ candidates = [], onSelectCandidate }) {
  const [selectedIndex, setSelectedIndex] = useState(null)

  const points = useMemo(
    () =>
      candidates
        .map((candidate, index) => ({
          ...candidate,
          pointIndex: index,
          total_material: Number(candidate.total_material),
          cement_objective: Number(candidate.cement_objective),
          predicted_strength_mpa: Number(candidate.predicted_strength_mpa),
        }))
        .filter(
          (candidate) =>
            Number.isFinite(candidate.total_material) &&
            Number.isFinite(candidate.cement_objective) &&
            Number.isFinite(candidate.predicted_strength_mpa)
        ),
    [candidates]
  )

  function selectPoint(point) {
    if (!point || !candidates[point.pointIndex]) return

    setSelectedIndex(point.pointIndex)
    onSelectCandidate?.(candidates[point.pointIndex])
  }

  const selectedCandidate =
    selectedIndex === null ? null : candidates[selectedIndex]

  return (
    <section className="panel pareto-panel">
      <p className="eyebrow">MULTI-OBJECTIVE OPTIMIZATION</p>
      <h2>Pareto trade-off analysis</h2>
      <p className="panel-description">
        Compare total material usage with cement consumption across feasible
        candidate mixes. Select a point to inspect its predicted strength.
      </p>

      <div className="pareto-chart">
        {points.length > 0 ? (
          <ResponsiveContainer width="100%" height="100%">
            <ScatterChart margin={{ top: 12, right: 18, bottom: 18, left: 8 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e6ece7" />

              <XAxis
                type="number"
                dataKey="total_material"
                name="Total material"
                unit=" kg/m³"
                tick={{ fontSize: 10, fill: '#758278' }}
                label={{
                  value: 'Total material (kg/m³)',
                  position: 'insideBottom',
                  offset: -10,
                  fontSize: 11,
                  fill: '#52665a',
                }}
              />

              <YAxis
                type="number"
                dataKey="cement_objective"
                name="Cement"
                unit=" kg/m³"
                tick={{ fontSize: 10, fill: '#758278' }}
                label={{
                  value: 'Cement (kg/m³)',
                  angle: -90,
                  position: 'insideLeft',
                  fontSize: 11,
                  fill: '#52665a',
                }}
              />

              <ZAxis range={[90, 90]} />

              <Tooltip
                cursor={{ strokeDasharray: '3 3' }}
                formatter={(value, name) => {
                  const labels = {
                    total_material: 'Total material',
                    cement_objective: 'Cement',
                    predicted_strength_mpa: 'Predicted strength',
                  }

                  const units =
                    name === 'predicted_strength_mpa' ? ' MPa' : ' kg/m³'

                  return [
                    `${Number(value).toFixed(2)}${units}`,
                    labels[name] || name,
                  ]
                }}
                labelFormatter={() => 'Candidate mix'}
              />

              <Scatter
                name="Candidate mixes"
                data={points}
                fill="#27845b"
                isAnimationActive
                animationDuration={650}
                onClick={selectPoint}
                shape="circle"
              />
            </ScatterChart>
          </ResponsiveContainer>
        ) : (
          <div className="pareto-empty">
            <strong>No optimization candidates yet</strong>
            <p>Run mix optimization to populate the scatter plot.</p>
          </div>
        )}
      </div>

      <div className="pareto-footer">
        <span>{points.length} feasible candidate(s)</span>
        <span>Lower values are preferred for both plotted objectives.</span>
      </div>

      {selectedCandidate && (
        <div className="pareto-selection">
          <p className="eyebrow">SELECTED CANDIDATE</p>
          <div className="pareto-metrics">
            <div>
              <span>Total material</span>
              <strong>
                {Number(selectedCandidate.total_material).toFixed(2)} kg/m³
              </strong>
            </div>

            <div>
              <span>Cement</span>
              <strong>
                {Number(selectedCandidate.cement_objective).toFixed(2)} kg/m³
              </strong>
            </div>

            <div>
              <span>Predicted strength</span>
              <strong>
                {Number(selectedCandidate.predicted_strength_mpa).toFixed(2)} MPa
              </strong>
            </div>
          </div>

          <p className="form-footnote">
            Engineering screening:{' '}
            {selectedCandidate.engineering_validation?.valid
              ? 'Passed preliminary screening'
              : 'Not confirmed'}
          </p>
        </div>
      )}
    </section>
  )
}

export default ParetoScatterPlot
