import { useState } from 'react'
import './App.css'
import StrengthRadarChart from './components/StrengthRadarChart'
import ParetoScatterPlot from './components/ParetoScatterPlot'
const initialMix = {
  cement: 350,
  blast_furnace_slag: 0,
  fly_ash: 0,
  water: 185,
  superplasticizer: 5,
  coarse_aggregate: 1050,
  fine_aggregate: 775,
  age_days: 28,
}

const fields = [
  { key: 'cement', label: 'Cement', unit: 'kg/m³' },
  { key: 'blast_furnace_slag', label: 'Blast furnace slag', unit: 'kg/m³' },
  { key: 'fly_ash', label: 'Fly ash', unit: 'kg/m³' },
  { key: 'water', label: 'Water', unit: 'kg/m³' },
  { key: 'superplasticizer', label: 'Superplasticizer', unit: 'kg/m³' },
  { key: 'coarse_aggregate', label: 'Coarse aggregate', unit: 'kg/m³' },
  { key: 'fine_aggregate', label: 'Fine aggregate', unit: 'kg/m³' },
  { key: 'age_days', label: 'Concrete age', unit: 'days' },
]

const initialBatch = {
  cement: 350,
  blast_furnace_slag: 50,
  fly_ash: 30,
  fine_aggregate: 700,
  coarse_aggregate: 1100,
  water: 175,
  superplasticizer: 5,
}

const batchMaterials = [
  { key: 'cement', label: 'Cement' },
  { key: 'blast_furnace_slag', label: 'Blast furnace slag' },
  { key: 'fly_ash', label: 'Fly ash' },
  { key: 'fine_aggregate', label: 'Fine aggregate' },
  { key: 'coarse_aggregate', label: 'Coarse aggregate' },
  { key: 'water', label: 'Water' },
  { key: 'superplasticizer', label: 'Superplasticizer' },
]

function App() {
  const [activeSection, setActiveSection] = useState('strength')
  const [mix, setMix] = useState(initialMix)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const [batchTarget, setBatchTarget] = useState({ ...initialBatch })
  const [batchActual, setBatchActual] = useState({ ...initialBatch })
  const [batchResult, setBatchResult] = useState(null)
  const [batchError, setBatchError] = useState('')
  const [batchLoading, setBatchLoading] = useState(false)

  // Optimization state — add here
 
  const [optimizationResult, setOptimizationResult] = useState(null)
  const [optimizationError, setOptimizationError] = useState('')
  const [optimizationLoading, setOptimizationLoading] = useState(false)
  const [selectedCandidate, setSelectedCandidate] = useState(null)
  const [originalImpact, setOriginalImpact] = useState(null)

  const [optimizationSettings, setOptimizationSettings] = useState({
    target_strength: 30,
    age_days: 28,
    concrete_type: 'rcc',
    exposure: 'moderate',
    grade: 'M30',
    pop_size: 50,
    generations: 20,
    structure_type: 'Bridge',
  })

  const [cadFile, setCadFile] = useState(null)
  const [cadUnits, setCadUnits] = useState('mm')
  const [cadThickness, setCadThickness] = useState('0.15')
  const [cadAge, setCadAge] = useState('28')
  const [cadResult, setCadResult] = useState(null)
  const [cadError, setCadError] = useState('')
  const [cadLoading, setCadLoading] = useState(false)

  function navigateToSection(sectionId) {
    setActiveSection(sectionId)

    document.getElementById(sectionId)?.scrollIntoView({
      behavior: 'smooth',
      block: 'start',
    })
  }

  async function analyzeCadDrawing(event) {
    event.preventDefault()
    if (!cadFile) {
      setCadError('Choose a DXF file first.')
      return
    }

    setCadLoading(true)
    setCadError('')
    setCadResult(null)
    const formData = new FormData()
    formData.append('file', cadFile)
    formData.append('drawing_units', cadUnits)
    formData.append('thickness_m', cadThickness)
    formData.append('age_days', cadAge)

    try {
      const response = await fetch('http://127.0.0.1:5000/api/v1/analyze-cad', {
        method: 'POST',
        body: formData,
      })
      const data = await response.json()
      if (!response.ok) throw new Error(data.error || 'CAD analysis failed.')
      setCadResult(data)
    } catch (err) {
      setCadError(
        err.message === 'Failed to fetch'
          ? 'Cannot reach Flask. Make sure the backend is running on port 5000.'
          : err.message
      )
    } finally {
      setCadLoading(false)
    }
  }

  function updateMix(event) {
    const { name, value } = event.target
    setMix((current) => ({ ...current, [name]: value }))
  }

  async function predictStrength(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await fetch('http://127.0.0.1:5000/api/v1/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(
          Object.fromEntries(
            Object.entries(mix).map(([key, value]) => [
              key,
              value === '' ? '' : Number(value),
            ])
          )
        ),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.missing_features
            ? `Missing fields: ${data.missing_features.join(', ')}`
            : data.error || 'Prediction failed.'
        )
      }

      setResult(data)
    } catch (err) {
      setError(
        err.message === 'Failed to fetch'
          ? 'Cannot reach the API. Make sure the Flask backend is running on port 5000.'
          : err.message
      )
    } finally {
      setLoading(false)
    }
  }

 async function optimizeMix(event) {
  event.preventDefault()
  setOptimizationLoading(true)
  setOptimizationError('')
  setOptimizationResult(null)
  setSelectedCandidate(null)
  setOriginalImpact(null)

    try {
      const response = await fetch(
        'http://127.0.0.1:5000/api/v1/optimize',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
         body: JSON.stringify({
  ...optimizationSettings,
  original_mix: {
    cement: Number(mix.cement),
    blast_furnace_slag: Number(mix.blast_furnace_slag),
    fly_ash: Number(mix.fly_ash),
    water: Number(mix.water),
    superplasticizer: Number(mix.superplasticizer),
    coarse_aggregate: Number(mix.coarse_aggregate),
    fine_aggregate: Number(mix.fine_aggregate),
  },
}),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Failed to optimize concrete mix.')
      }

setOptimizationResult(data)
setOriginalImpact(data.original_impact)
setSelectedCandidate(data.candidates?.[0] ?? null) } catch (err) {
      setOptimizationError(
        err.message || 'Unable to connect to the optimization server.'
      )
    } finally {
      setOptimizationLoading(false)
    }
  }

  function updateBatchQuantity(setter, name, value) {
    setter((current) => ({
      ...current,
      [name]: value,
    }))
  }

  async function validateBatch(event) {
    event.preventDefault()
    setBatchLoading(true)
    setBatchError('')
    setBatchResult(null)

    try {
      const toNumbers = (values) =>
        Object.fromEntries(
          Object.entries(values).map(([key, value]) => [
            key,
            value === '' ? '' : Number(value),
          ])
        )

      const response = await fetch(
        'http://127.0.0.1:5000/api/v1/validate-batch',
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            target: toNumbers(batchTarget),
            actual: toNumbers(batchActual),
          }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Batch validation failed.')
      }

      setBatchResult(data)
    } catch (err) {
      setBatchError(
        err.message === 'Failed to fetch'
          ? 'Cannot reach the API. Check that Flask is running on port 5000.'
          : err.message
      )
    } finally {
      setBatchLoading(false)
    }
  }

  function resetBatch() {
    setBatchTarget({ ...initialBatch })
    setBatchActual({ ...initialBatch })
    setBatchResult(null)
    setBatchError('')
  }

  function calculateCandidateImpact(candidate) {
  if (!candidate || !optimizationResult) return null

  const prices = optimizationResult.material_prices
  const factors = optimizationResult.co2_factors

  const materials = Object.keys(prices)

  const cost = materials.reduce(
    (total, material) =>
      total + Number(candidate[material] || 0) * prices[material],
    0
  )

  const co2 = materials.reduce(
    (total, material) =>
      total + Number(candidate[material] || 0) * factors[material],
    0
  )

  return {
    cost: Number(cost.toFixed(2)),
    co2: Number(co2.toFixed(2)),
  }
}
  
const selectedImpact = calculateCandidateImpact(selectedCandidate)

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">O</div>
          <div>
            <strong>OptiCreteX</strong>
            <span>CONCRETE INTELLIGENCE</span>
          </div>
        </div>


        <p className="nav-heading">WORKSPACE</p>


        <button
          type="button"
          className={`nav-item ${activeSection === 'strength' ? 'active' : ''}`}
          onClick={() => navigateToSection('strength')}
        >
          <span>◈</span>
          <div className="nav-label">
            <strong>STRENGTH PREDICTION</strong>
            <small>Concrete compressive strength</small>
          </div>
        </button>

        <button
          type="button"
          className={`nav-item ${activeSection === 'quality' ? 'active' : ''}`}
          onClick={() => navigateToSection('quality')}
        >
          <span>✓</span>
          <div className="nav-label">
            <strong>QUALITY CONTROL</strong>
            <small>Concrete batch tolerance validation</small>
          </div>
        </button>

        <button
          type="button"
          className={`nav-item ${activeSection === 'cad' ? 'active' : ''}`}
          onClick={() => navigateToSection('cad')}
        >
          <span>▧</span>
          <div className="nav-label">
            <strong>CAD DRAWING ANALYSIS</strong>
            <small>AutoCAD / DXF drawing analysis</small>
          </div>
        </button>

       

        <button
          type="button"
          className={`nav-item ${activeSection === 'optimization' ? 'active' : ''}`}
          onClick={() => navigateToSection('optimization')}
        >
          <span>⌘</span>
          <div className="nav-label">
            <strong>MULTI-OBJECTIVE OPTIMIZATION</strong>
            <small>Concrete mix optimization</small>
          </div>
        </button>


        <div className="sidebar-bottom">
          <span className="status-dot" />
          API connected when backend is running
          <small>OptiCreteX · Development build</small>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">
            Workspace / <strong>Concrete intelligence</strong>
          </div>
          <div className="model-tag">
            <span /> XGBOOST MODEL
          </div>
        </header>

        <section className="page-intro">
          <p className="eyebrow">AI-POWERED CONCRETE DESIGN</p>
          <h1>Concrete strength prediction</h1>
          <p className="subtitle">
            Explore how concrete mix proportions relate to predicted compressive strength.
          </p>
        </section>

        <section className="summary-grid">
          <article className="summary-card">
            <span className="summary-label">PREDICTION MODEL</span>
            <strong>XGBoost</strong>
            <span className="summary-foot">Trained on concrete mix data</span>
          </article>

          <article className="summary-card">
            <span className="summary-label">TRAINING SAMPLES</span>
            <strong>1,030</strong>
            <span className="summary-foot">UCI concrete dataset</span>
          </article>

          <article className="summary-card">
            <span className="summary-label">TEST R² SCORE</span>
            <strong>0.925</strong>
            <span className="summary-foot">Single train/test split</span>
          </article>
        </section>

        <section id="strength" className="workspace-grid">
          <form className="panel mix-panel" onSubmit={predictStrength}>
            <div className="panel-heading">
              <div>
                <p className="eyebrow">INPUT PARAMETERS</p>
                <h2>Concrete mix composition</h2>
              </div>

              <button
                className="reset-button"
                type="button"
                onClick={() => {
                  setMix({ ...initialMix })
                  setResult(null)
                  setError('')
                }}
              >
                Reset
              </button>
            </div>

            <p className="panel-description">
              Enter material quantities per cubic metre and the concrete age.
            </p>

            <div className="fields-grid">
              {fields.map((field) => (
                <label className="field" key={field.key}>
                  <span>{field.label}</span>
                  <div className="input-wrap">
                    <input
                      type="number"
                      name={field.key}
                      value={mix[field.key]}
                      onChange={updateMix}
                      min={field.key === 'age_days' ? '1' : '0'}
                      step="any"
                      required
                    />
                    <small>{field.unit}</small>
                  </div>
                </label>
              ))}
            </div>

            <button
              className="predict-button"
              type="submit"
              disabled={loading}
            >
              {loading ? 'Predicting strength…' : '↗  Predict compressive strength'}
            </button>

            <p className="form-footnote">
              Prediction is based on the trained model, not a certified mix design.
            </p>
          </form>

          <div className="radar-column">
            <StrengthRadarChart mix={mix} />
          </div>

          <div className="right-column">
            <section className="panel result-panel">
              <p className="eyebrow">MODEL OUTPUT</p>
              <h2>Predicted strength</h2>

              {result ? (
                <div className="result-content">
                  <div className="strength-value">
                    {Number(result.predicted_compressive_strength_mpa).toFixed(2)}
                    <span>MPa</span>
                  </div>

                  <div className="result-status">
                    <span className="status-dot" /> Prediction completed
                  </div>

                  <p className="result-note">{result.notice}</p>
                </div>
              ) : (
                <div className="empty-result">
                  <div className="result-icon">↗</div>
                  <strong>Your result will appear here</strong>
                  <p>
                    Adjust the mix parameters and run a prediction to see the model output.
                  </p>
                </div>
              )}

              {error && <div className="error-message">{error}</div>}
            </section>

            <section className="panel info-panel">
              <p className="eyebrow">ABOUT THIS MODEL</p>
              <h3>What does the prediction mean?</h3>
              <p>
                The model estimates compressive strength from eight input features,
                including material quantities and concrete age.
              </p>

              <div className="info-divider" />

              <div className="metric-row">
                <span>Mean absolute error</span>
                <strong>3.014 MPa</strong>
              </div>

              <div className="metric-row">
                <span>Root mean squared error</span>
                <strong>4.401 MPa</strong>
              </div>

              <p className="disclaimer">
                Baseline evaluation results from one held-out test split. Predictions
                require further validation before engineering use.
              </p>
            </section>
          </div>

        </section>


        {/* CAD DRAWING ANALYSIS */}
        <section id="cad" className="panel cad-section">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">DRAWING TAKEOFF</p>
              <h2>CAD drawing analysis</h2>
            </div>
            <span className="cad-file-badge">DXF SUPPORTED</span>
          </div>
          <p className="panel-description">
            Upload a 2D AutoCAD DXF drawing to inspect drawing entities, layers and annotations.
            Where closed polylines are present, estimate plan area, concrete volume, reference-mix
            material quantities and ML-predicted compressive strength.
          </p>

          <form onSubmit={analyzeCadDrawing} className="cad-form">
            <label className="cad-upload">
              <span className="cad-upload-icon">↑</span>
              <strong>{cadFile ? cadFile.name : 'Choose a DXF drawing'}</strong>
              <small>{cadFile ? `${(cadFile.size / 1024 / 1024).toFixed(2)} MB selected` : 'Select a .dxf file exported from AutoCAD'}</small>
              <input
                type="file"
                accept=".dxf,application/dxf"
                onChange={(event) => { setCadFile(event.target.files?.[0] || null); setCadResult(null); setCadError('') }}
                required
              />
            </label>

            <div className="cad-settings-grid">
              <label className="field">
                <span>Drawing units</span>
                <div className="input-wrap">
                  <select value={cadUnits} onChange={(event) => setCadUnits(event.target.value)}>
                    <option value="mm">Millimetres (mm)</option>
                    <option value="cm">Centimetres (cm)</option>
                    <option value="m">Metres (m)</option>
                    <option value="in">Inches (in)</option>
                    <option value="ft">Feet (ft)</option>
                  </select>
                </div>
              </label>
              <label className="field">
                <span>Concrete thickness (m)</span>
                <div className="input-wrap">
                  <input type="number" min="0.01" max="10" step="0.01" required value={cadThickness} onChange={(event) => setCadThickness(event.target.value)} />
                </div>
              </label>
              <label className="field">
                <span>Strength prediction age (days)</span>
                <div className="input-wrap">
                  <input type="number" min="1" max="365" step="1" required value={cadAge} onChange={(event) => setCadAge(event.target.value)} />
                </div>
              </label>
            </div>
            <button className="predict-button" type="submit" disabled={cadLoading || !cadFile}>
              {cadLoading ? 'Analyzing drawing…' : '⌕  Analyze CAD drawing'}
            </button>
          </form>

          {cadError && <div className="error-message">{cadError}</div>}

          {cadResult && (
            <div className="cad-results">
              <div className="cad-result-heading">
                <div>
                  <p className="eyebrow">ANALYSIS COMPLETE</p>
                  <h3>{cadResult.filename}</h3>
                </div>
                <span>{cadResult.entity_count} entities scanned</span>
              </div>

              {/* SUMMARY CARDS */}
              <div className="cad-metrics-grid">
                <div className="cad-metric">
                  <span>Predicted strength</span>
                  <strong>
                    {cadResult.predicted_compressive_strength_mpa == null
                      ? 'Unavailable'
                      : `${cadResult.predicted_compressive_strength_mpa} MPa`}
                  </strong>
                  <small>At {cadResult.strength_age_days} days</small>
                </div>

                <div className="cad-metric">
                  <span>Concrete volume</span>
                  <strong>
                    {cadResult.estimated_concrete_volume_m3 == null
                      ? 'Unavailable'
                      : `${cadResult.estimated_concrete_volume_m3} m³`}
                  </strong>
                  <small>Estimated</small>
                </div>

                <div className="cad-metric">
                  <span>Plan area</span>
                  <strong>
                    {cadResult.estimated_plan_area_m2 == null
                      ? 'Unavailable'
                      : `${cadResult.estimated_plan_area_m2} m²`}
                  </strong>
                  <small>Estimated</small>
                </div>

                <div className="cad-metric">
                  <span>Entities scanned</span>
                  <strong>{cadResult.entity_count}</strong>
                  <small>{cadResult.closed_polyline_count} closed polylines</small>
                </div>
              </div>

              {/* SCALE WARNING */}
              <div className="cad-warnings">
                <strong>Verify drawing dimensions</strong>
                <p>
                  Check the drawing units and geometry before relying on the
                  estimated area and material quantities. CAD dimensions may
                  require verification against the original drawing.
                </p>
              </div>

              {/* MATERIALS */}
              {cadResult.estimated_material_requirements_kg && (
                <div className="cad-materials-section">
                  <h3>Estimated materials</h3>
                  <p className="panel-description">
                    Quantities based on the configured reference mix and
                    estimated concrete volume.
                  </p>

                  <div className="cad-table-wrap">
                    <table className="cad-table">
                      <thead>
                        <tr>
                          <th>Material</th>
                          <th>Quantity (kg)</th>
                        </tr>
                      </thead>
                      <tbody>
                        {[
                          ['Cement', 'cement'],
                          ['Water', 'water'],
                          ['Coarse aggregate', 'coarse_aggregate'],
                          ['Fine aggregate', 'fine_aggregate'],
                          ['Superplasticizer', 'superplasticizer'],
                          ['Blast furnace slag', 'blast_furnace_slag'],
                          ['Fly ash', 'fly_ash'],
                        ].map(([label, key]) => (
                          <tr key={key}>
                            <td>{label}</td>
                            <td>
                              {cadResult.estimated_material_requirements_kg[key] == null
                                ? '—'
                                : Number(
                                  cadResult.estimated_material_requirements_kg[key]
                                ).toLocaleString(undefined, {
                                  maximumFractionDigits: 2,
                                })}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

              {/* EXPANDABLE TECHNICAL DETAILS */}
              <div className="cad-technical-details">
                <details className="cad-detail-accordion">
                  <summary>Entity types</summary>
                  <div className="cad-accordion-content">
                    {Object.entries(cadResult.entity_counts || {}).map(
                      ([name, count]) => (
                        <div className="metric-row" key={name}>
                          <span>{name}</span>
                          <strong>{count}</strong>
                        </div>
                      )
                    )}
                  </div>
                </details>

                <details className="cad-detail-accordion">
                  <summary>Drawing layers</summary>
                  <div className="cad-accordion-content">
                    {cadResult.layers?.length ? (
                      cadResult.layers.map((layer) => (
                        <div className="metric-row" key={layer.name}>
                          <span>{layer.name}</span>
                          <strong>{layer.entity_count}</strong>
                        </div>
                      ))
                    ) : (
                      <p>No layers detected.</p>
                    )}
                  </div>
                </details>

                <details className="cad-detail-accordion">
                  <summary>
                    Extracted annotations ({cadResult.text_annotations?.length || 0})
                  </summary>
                  <div className="cad-accordion-content">
                    {cadResult.text_annotations?.length ? (
                      <ul className="cad-annotation-list">
                        {cadResult.text_annotations.map((item, index) => (
                          <li key={`${item.layer}-${index}`}>
                            <strong>{item.layer}:</strong> {item.text}
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p>No annotations found.</p>
                    )}
                  </div>
                </details>

                <details className="cad-detail-accordion">
                  <summary>Drawing dimensions and limitations</summary>
                  <div className="cad-accordion-content">
                    {cadResult.extents && (
                      <p>
                        <strong>Drawing extents:</strong>{' '}
                        {cadResult.extents.width_m} m ×{' '}
                        {cadResult.extents.height_m} m
                      </p>
                    )}

                    {cadResult.warnings?.length ? (
                      <ul>
                        {cadResult.warnings.map((warning, index) => (
                          <li key={`${warning}-${index}`}>{warning}</li>
                        ))}
                      </ul>
                    ) : (
                      <p>No additional warnings returned by the analysis.</p>
                    )}

                    <p>{cadResult.notice}</p>
                  </div>
                </details>
              </div>
            </div>
          )}

        </section>

        {/* MIX OPTIMIZATION */}
        <section id="optimization" className="panel optimization-section">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">MULTI-OBJECTIVE OPTIMIZATION</p>
              <h2>Concrete mix optimization</h2>
            </div>
          </div>

          <p className="panel-description">
            Explore candidate mixes that meet the target predicted strength
            while minimizing total material quantity and cement content.
          </p>

          <form onSubmit={optimizeMix}>
            <div className="optimization-form-grid">
              <label className="field">
                <span>Structure Type</span>
                <select
                  value={optimizationSettings.structure_type}
                  onChange={(event) =>
                    setOptimizationSettings((current) => ({
                      ...current,
                      structure_type: event.target.value,
                    }))
                  }
                >
                  <option value="Bridge">Bridge</option>
                  <option value="Column">Column</option>
                  <option value="Beam">Beam</option>
                  <option value="Slab">Slab</option>
                  <option value="Foundation">Foundation</option>
                  <option value="Retaining Wall">Retaining Wall</option>
                  <option value="Road/Pavement">Road/Pavement</option>
                  <option value="Tunnel">Tunnel</option>
                </select>
              </label>

              <label className="field">
                <span>Concrete age (days)</span>
                <div className="input-wrap">
                  <input
                    type="number"
                    min="1"
                    max="365"
                    required
                    value={optimizationSettings.age_days}
                    onChange={(event) =>
                      setOptimizationSettings((current) => ({
                        ...current,
                        age_days: Number(event.target.value),
                      }))
                    }
                  />
                </div>
              </label>

              <label className="field">
                <span>Concrete type</span>
                <select
                  value={optimizationSettings.concrete_type}
                  onChange={(event) =>
                    setOptimizationSettings((current) => ({
                      ...current,
                      concrete_type: event.target.value,
                    }))
                  }
                >
                  <option value="rcc">Reinforced concrete (RCC)</option>
                </select>
              </label>

              <label className="field">
                <span>Exposure condition</span>
                <select
                  value={optimizationSettings.exposure}
                  onChange={(event) =>
                    setOptimizationSettings((current) => ({
                      ...current,
                      exposure: event.target.value,
                    }))
                  }
                >
                  <option value="mild">Mild</option>
                  <option value="moderate">Moderate</option>
                  <option value="severe">Severe</option>
                  <option value="very_severe">Very severe</option>
                  <option value="extreme">Extreme</option>
                </select>
              </label>

              <label className="field">
                <span>Concrete grade</span>
                <select
                  value={optimizationSettings.grade}
                  onChange={(event) =>
                    setOptimizationSettings((current) => ({
                      ...current,
                      grade: event.target.value,
                    }))
                  }
                >
                  <option value="M20">M20</option>
                  <option value="M25">M25</option>
                  <option value="M30">M30</option>
                  <option value="M35">M35</option>
                  <option value="M40">M40</option>
                  <option value="M45">M45</option>
                  <option value="M50">M50</option>
                </select>
              </label>

              <label className="field">
                <span>Population size</span>
                <div className="input-wrap">
                  <input
                    type="number"
                    min="10"
                    max="200"
                    required
                    value={optimizationSettings.pop_size}
                    onChange={(event) =>
                      setOptimizationSettings((current) => ({
                        ...current,
                        pop_size: Number(event.target.value),
                      }))
                    }
                  />
                </div>
              </label>

              <label className="field">
                <span>Generations</span>
                <div className="input-wrap">
                  <input
                    type="number"
                    min="1"
                    max="100"
                    required
                    value={optimizationSettings.generations}
                    onChange={(event) =>
                      setOptimizationSettings((current) => ({
                        ...current,
                        generations: Number(event.target.value),
                      }))
                    }
                  />
                </div>
              </label>
            </div>

            <button
              className="predict-button"
              type="submit"
              disabled={optimizationLoading}
            >
              {optimizationLoading
                ? 'Optimizing concrete mixes…'
                : '↗  Optimize concrete mix'}
            </button>
          </form>

          {optimizationError && (
            <div className="error-message">{optimizationError}</div>
          )}

          {optimizationResult && (
            <div className="optimization-results">
              <div className="optimization-result-heading">
                <div>
                  <p className="eyebrow">OPTIMIZATION RESULTS</p>
                  <h3>Candidate mixes</h3>
                </div>
                <strong>
                  {optimizationResult.candidate_count ??
                    optimizationResult.candidates?.length ??
                    0}{' '}
                  candidates
                </strong>
              </div>

              {optimizationResult.candidates?.length > 0 ? (
                <>
                  <ParetoScatterPlot
                    candidates={optimizationResult.candidates}
                    selectedCandidate={selectedCandidate}
                    onSelectCandidate={setSelectedCandidate}
                  />

                  {selectedCandidate && originalImpact && selectedImpact && (
  <div className="impact-comparison">
    <div className="optimization-result-heading">
      <div>
        <p className="eyebrow">SUSTAINABILITY & COST ANALYSIS</p>
        <h3>Original vs optimized mix</h3>
      </div>
    </div>

    <div className="impact-grid">
      <div className="impact-card">
        <span>Original mix cost</span>
        <strong>
          ₹{Number(originalImpact.estimated_cost_inr_per_m3).toLocaleString('en-IN')}
        </strong>
        <small>Estimated cost per m³</small>
      </div>

      <div className="impact-card">
        <span>Optimized mix cost</span>
        <strong>₹{selectedImpact.cost.toLocaleString('en-IN')}</strong>
        <small>Estimated cost per m³</small>
      </div>

      <div className="impact-card">
        <span>Original mix CO₂</span>
        <strong>{originalImpact.estimated_co2_kg_per_m3} kg</strong>
        <small>Estimated CO₂e per m³</small>
      </div>

      <div className="impact-card">
        <span>Optimized mix CO₂</span>
        <strong>{selectedImpact.co2} kg</strong>
        <small>Estimated CO₂e per m³</small>
      </div>
    </div>

    <div className="impact-summary">
      <div>
        <span>Cost difference</span>
        <strong>
          ₹{(
            originalImpact.estimated_cost_inr_per_m3 - selectedImpact.cost
          ).toFixed(2)} /m³
        </strong>
      </div>

      <div>
        <span>CO₂ reduction</span>
        <strong>
          {(
            originalImpact.estimated_co2_kg_per_m3 - selectedImpact.co2
          ).toFixed(2)} kg CO₂e/m³
        </strong>
      </div>
    </div>

    <p className="form-footnote">
      Select a different point in the Pareto chart to update this comparison.
      Cost rates and embodied emission factors are illustrative estimates,
      not verified market rates or certified lifecycle assessments.
    </p>
  </div>
)}

                  <p className="form-footnote">
                    Select a chart point to inspect its candidate. Results are
                    model-based research outputs, not certified mix designs.
                    Verify applicable standards and conduct laboratory trials
                    before engineering use.
                  </p>
                </>
              ) : (
                <p className="panel-description">
                  No candidate mixes were returned for these settings. Try
                  adjusting the target strength or optimization parameters.
                </p>
              )}
            </div>
          )}
        </section>

        <section id="quality" className="panel batch-section">

          <div className="panel-heading">
            <div>
              <p className="eyebrow">QUALITY CONTROL</p>
              <h2>Concrete batch tolerance validation</h2>
            </div>

            <button
              className="reset-button"
              type="button"
              onClick={resetBatch}
            >
              Reset values
            </button>
          </div>

          <p className="panel-description">
            Compare the target mix quantities with the actual quantities measured
            during batching. All quantities must use the same units, such as kg.
          </p>

          <form onSubmit={validateBatch}>
            <div className="batch-input-grid">
              {batchMaterials.map((material) => (
                <div className="batch-material" key={material.key}>
                  <h3>{material.label}</h3>

                  <label className="field">
                    <span>Target quantity (kg)</span>
                    <div className="input-wrap">
                      <input
                        type="number"
                        min="0"
                        step="any"
                        required
                        value={batchTarget[material.key]}
                        onChange={(event) =>
                          updateBatchQuantity(
                            setBatchTarget,
                            material.key,
                            event.target.value
                          )
                        }
                      />
                    </div>
                  </label>

                  <label className="field">
                    <span>Actual quantity (kg)</span>
                    <div className="input-wrap">
                      <input
                        type="number"
                        min="0"
                        step="any"
                        required
                        value={batchActual[material.key]}
                        onChange={(event) =>
                          updateBatchQuantity(
                            setBatchActual,
                            material.key,
                            event.target.value
                          )
                        }
                      />
                    </div>
                  </label>
                </div>
              ))}
            </div>

            <button
              className="predict-button"
              type="submit"
              disabled={batchLoading}
            >
              {batchLoading ? 'Validating batch…' : '✓  Validate batch tolerances'}
            </button>
          </form>

          {batchError && <div className="error-message">{batchError}</div>}

          {batchResult && (
            <div className="batch-results">
              <div className="batch-result-heading">
                <div>
                  <p className="eyebrow">VALIDATION RESULT</p>
                  <h3>
                    Overall status:{' '}
                    <span className={batchResult.valid ? 'batch-pass' : 'batch-fail'}>
                      {batchResult.valid ? 'PASS' : 'FAIL'}
                    </span>
                  </h3>
                </div>
              </div>

              {batchResult.errors?.length > 0 && (
                <div className="error-message">
                  <strong>Validation errors</strong>
                  <ul>
                    {batchResult.errors.map((item, index) => (
                      <li key={`${item}-${index}`}>{item}</li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="batch-table-wrapper">
                <table className="batch-table">
                  <thead>
                    <tr>
                      <th>Material</th>
                      <th>Target (kg)</th>
                      <th>Actual (kg)</th>
                      <th>Deviation</th>
                      <th>Allowed</th>
                      <th>Permitted range</th>
                      <th>Status</th>
                    </tr>
                  </thead>

                  <tbody>
                    {batchResult.results.map((item) => {
                      const material = batchMaterials.find(
                        (entry) => entry.key === item.material
                      )

                      return (
                        <tr key={item.material}>
                          <td>{material?.label || item.material}</td>
                          <td>{item.target_quantity}</td>
                          <td>{item.actual_quantity}</td>
                          <td>
                            {item.deviation_percent === null
                              ? '—'
                              : `${item.deviation_percent.toFixed(2)}%`}
                          </td>
                          <td>±{item.tolerance_percent}%</td>
                          <td>
                            {item.lower_limit} – {item.upper_limit}
                          </td>
                          <td>
                            <span className={item.passed ? 'batch-pass' : 'batch-fail'}>
                              {item.passed ? 'PASS' : 'FAIL'}
                            </span>
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>

              <p className="form-footnote">
                Reference configured in the backend: {batchResult.standard_reference}.
              </p>

              <p className="disclaimer">{batchResult.notice}</p>
            </div>
          )}
        </section>


  


        <footer>
          <span>
            OptiCreteX <span className="footer-separator">/</span> AI Concrete Mix Intelligence
          </span>
          <span>Research prototype · Not for structural design decisions</span>
        </footer>
      </main>
    </div>
  )
}

export default App
