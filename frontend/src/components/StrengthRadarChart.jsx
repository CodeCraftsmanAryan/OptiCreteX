
import {
    RadarChart,
    PolarGrid,
    PolarAngleAxis,
    PolarRadiusAxis,
    Radar,
    ResponsiveContainer,
    Tooltip,
} from 'recharts'

const materials = [
    { key: 'cement', label: 'Cement' },
    { key: 'blast_furnace_slag', label: 'Slag' },
    { key: 'fly_ash', label: 'Fly ash' },
    { key: 'water', label: 'Water' },
    { key: 'superplasticizer', label: 'Superplasticizer' },
    { key: 'coarse_aggregate', label: 'Coarse agg.' },
    { key: 'fine_aggregate', label: 'Fine agg.' },
]

function StrengthRadarChart({ mix }) {
    const values = materials.map((material) => ({
        material: material.label,
        value: Math.max(0, Number(mix[material.key]) || 0),
    }))

    const maxValue = Math.max(...values.map((item) => item.value), 1)

    return (
        <section className="panel radar-panel">
            <p className="eyebrow">LIVE MIX PROFILE</p>
            <h2>Concrete mix radar</h2>
            <p className="panel-description">
                Updates as you change material quantities.
            </p>

            <div style={{ width: '100%', height: 420, minWidth: 0 }}>                <ResponsiveContainer width="100%" height="100%">
                <RadarChart
                    data={values}
                    cx="50%"
                    cy="50%"
                    outerRadius="75%"
                    margin={{ top: 25, right: 55, bottom: 25, left: 55 }}
                >
                    <PolarGrid
                        stroke="#DDE3EB"
                        gridType="polygon"
                        radialLines={true}
                    />

                    <PolarAngleAxis
                        dataKey="material"
                        tick={{
                            fill: '#586579',
                            fontSize: 11,
                        }}
                        stroke="#AEB8C6"
                    />

                    <PolarRadiusAxis
                        domain={[0, maxValue * 1.1]}
                        tick={{
                            fill: '#8491A3',
                            fontSize: 10,
                        }}
                        axisLine={false}
                        stroke="#DDE3EB"
                    />

                    <Tooltip
                        contentStyle={{
                            background: '#FFFFFF',
                            border: '1px solid #E1E7EF',
                            borderRadius: '10px',
                            color: '#334155',
                            fontSize: '12px',
                        }}
                        formatter={(value) => [
                            `${value} kg/m³`,
                            'Quantity',
                        ]}
                    />

                    <Radar
                        name="Material quantity"
                        dataKey="value"
                        stroke="#4385F5"
                        strokeWidth={2}
                        fill="#4385F5"
                        fillOpacity={0.18}
                        dot={false}
                        activeDot={{
                            r: 4,
                            fill: '#4385F5',
                            stroke: '#FFFFFF',
                            strokeWidth: 2,
                        }}
                        isAnimationActive={true}
                        animationBegin={0}
                        animationDuration={700}
                        animationEasing="ease-in-out"
                    />
                </RadarChart>
            </ResponsiveContainer>
            </div>
        </section>
    )
}

export default StrengthRadarChart
