import { Hono } from 'hono'

interface Env {
  DB: D1Database
}

export const poolRoutes = new Hono<{ Bindings: Env }>()

// Get pool state
poolRoutes.get('/state', async (c) => {
  try {
    const state = await c.env.DB.prepare(
      'SELECT * FROM pool_states ORDER BY snapshot_date DESC LIMIT 1'
    ).first()

    if (!state) {
      // Return default state if none exists
      return c.json({
        snapshot_date: new Date().toISOString(),
        health: 75,
        matter_count: 0,
        active_synthesis: 0,
        distress_signals: 0,
        contamination: 0
      })
    }

    return c.json(state)
  } catch (error) {
    console.error('Pool state fetch error:', error)
    return c.json({
      snapshot_date: new Date().toISOString(),
      health: 75,
      matter_count: 0,
      active_synthesis: 0,
      distress_signals: 0,
      contamination: 0
    })
  }
})

// Get pool stats
poolRoutes.get('/stats', async (c) => {
  try {
    // Count matter
    const matterCount = await c.env.DB.prepare(
      'SELECT COUNT(*) as count FROM memory_matter'
    ).first() as { count: number } | null

    // Count synthesis
    const synthesisCount = await c.env.DB.prepare(
      'SELECT COUNT(*) as count FROM synthesis_outputs'
    ).first() as { count: number } | null

    // Average toxicity
    const avgToxicity = await c.env.DB.prepare(
      'SELECT AVG(toxicity) as avg FROM memory_matter'
    ).first() as { avg: number } | null

    // Average nutrient
    const avgNutrient = await c.env.DB.prepare(
      'SELECT AVG(nutrient_density) as avg FROM memory_matter'
    ).first() as { avg: number } | null

    // Layer distribution
    const layers = await c.env.DB.prepare(`
      SELECT layers, COUNT(*) as count FROM memory_matter
      WHERE layers != '' AND layers IS NOT NULL
      GROUP BY layers
      ORDER BY count DESC
      LIMIT 10
    `).all()

    // Tag distribution
    const tags = await c.env.DB.prepare(`
      SELECT tags, COUNT(*) as count FROM memory_matter
      WHERE tags != '' AND tags IS NOT NULL
      GROUP BY tags
      ORDER BY count DESC
      LIMIT 10
    `).all()

    return c.json({
      matter_count: matterCount?.count || 0,
      synthesis_count: synthesisCount?.count || 0,
      avg_toxicity: avgToxicity?.avg || 0,
      avg_nutrient: avgNutrient?.avg || 0,
      layer_distribution: layers.results || [],
      tag_distribution: tags.results || [],
      health: 75 // Placeholder
    })
  } catch (error) {
    console.error('Pool stats fetch error:', error)
    return c.json({
      matter_count: 0,
      synthesis_count: 0,
      avg_toxicity: 0,
      avg_nutrient: 0,
      layer_distribution: [],
      tag_distribution: [],
      health: 75
    })
  }
})

// Get pool history
poolRoutes.get('/history', async (c) => {
  const limit = parseInt(c.req.query('limit') || '30')

  try {
    const result = await c.env.DB.prepare(
      'SELECT * FROM pool_states ORDER BY snapshot_date DESC LIMIT ?'
    ).bind(limit).all()

    return c.json(result.results || [])
  } catch (error) {
    console.error('Pool history fetch error:', error)
    return c.json([])
  }
})

// Get pool insights (placeholder)
poolRoutes.get('/insights', async (c) => {
  try {
    // High toxicity memories
    const highTox = await c.env.DB.prepare(`
      SELECT id, name, raw, toxicity, timestamp_actual
      FROM memory_matter
      WHERE toxicity >= 4
      ORDER BY toxicity DESC, timestamp_actual DESC
      LIMIT 5
    `).all()

    // High nutrient memories
    const highNutrient = await c.env.DB.prepare(`
      SELECT id, name, raw, nutrient_density, timestamp_actual
      FROM memory_matter
      WHERE nutrient_density >= 4
      ORDER BY nutrient_density DESC, timestamp_actual DESC
      LIMIT 5
    `).all()

    // Recent activity
    const recentCount = await c.env.DB.prepare(`
      SELECT COUNT(*) as count FROM memory_matter
      WHERE timestamp_actual >= date('now', '-7 days')
    `).first() as { count: number } | null

    return c.json({
      high_toxicity_memories: highTox.results || [],
      high_nutrient_memories: highNutrient.results || [],
      recent_activity: recentCount?.count || 0,
      insights: [
        'Pool analysis available',
        'Patterns detected across memories'
      ]
    })
  } catch (error) {
    console.error('Pool insights error:', error)
    return c.json({
      high_toxicity_memories: [],
      high_nutrient_memories: [],
      recent_activity: 0,
      insights: []
    })
  }
})

// Get pool details
poolRoutes.get('/details', async (c) => {
  try {
    const stats = await c.env.DB.prepare(`
      SELECT
        COUNT(*) as total_count,
        AVG(toxicity) as avg_toxicity,
        AVG(nutrient_density) as avg_nutrient,
        MIN(timestamp_actual) as earliest_date,
        MAX(timestamp_actual) as latest_date
      FROM memory_matter
    `).first()

    const decayStates = await c.env.DB.prepare(`
      SELECT decay_state, COUNT(*) as count
      FROM memory_matter
      GROUP BY decay_state
    `).all()

    return c.json({
      ...(stats || {}),
      decay_distribution: decayStates.results || []
    })
  } catch (error) {
    console.error('Pool details error:', error)
    return c.json({
      total_count: 0,
      avg_toxicity: 0,
      avg_nutrient: 0,
      earliest_date: null,
      latest_date: null,
      decay_distribution: []
    })
  }
})

// Distress analysis placeholder
poolRoutes.get('/distress-analysis', async (c) => {
  try {
    const distress = await c.env.DB.prepare(`
      SELECT id, name, raw, toxicity, timestamp_actual, layers
      FROM memory_matter
      WHERE toxicity >= 4
      ORDER BY timestamp_actual DESC
      LIMIT 20
    `).all()

    return c.json({
      distress_signals: distress.results || [],
      count: distress.results?.length || 0,
      analysis: 'High toxicity patterns detected'
    })
  } catch (error) {
    console.error('Distress analysis error:', error)
    return c.json({ distress_signals: [], count: 0, analysis: '' })
  }
})

// Insights history placeholder
poolRoutes.get('/insights/history', async (c) => {
  return c.json({
    history: [],
    message: 'Insights history not yet implemented'
  })
})
