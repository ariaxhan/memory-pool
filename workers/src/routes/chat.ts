import { Hono } from 'hono'

interface Env {
  DB: D1Database
}

export const chatRoutes = new Hono<{ Bindings: Env }>()

// Chat status
chatRoutes.get('/status', async (c) => {
  return c.json({
    available: true,
    model: 'local-placeholder',
    message: 'Chat available (WebLLM pending)'
  })
})

// Get guided prompts
chatRoutes.get('/guided-prompts', async (c) => {
  return c.json({
    prompts: [
      {
        key: 'pattern_analysis',
        label: 'Analyze Patterns',
        description: 'Discover recurring patterns in your memories',
        params: []
      },
      {
        key: 'synthesis_suggest',
        label: 'Suggest Synthesis',
        description: 'Get synthesis recommendations',
        params: []
      },
      {
        key: 'emotional_timeline',
        label: 'Emotional Timeline',
        description: 'Map your emotional journey',
        params: []
      }
    ]
  })
})

// Get slash commands
chatRoutes.get('/commands', async (c) => {
  return c.json({
    commands: [
      { name: '/search', description: 'Search memories' },
      { name: '/analyze', description: 'Analyze patterns' },
      { name: '/synthesize', description: 'Create synthesis' },
      { name: '/stats', description: 'Pool statistics' }
    ]
  })
})

// Get context data
chatRoutes.get('/context-data', async (c) => {
  try {
    // Get unique layers
    const layers = await c.env.DB.prepare(`
      SELECT DISTINCT layers FROM memory_matter
      WHERE layers != '' AND layers IS NOT NULL
    `).all()

    // Get unique tags (simple extraction)
    const tags = await c.env.DB.prepare(`
      SELECT DISTINCT tags FROM memory_matter
      WHERE tags != '' AND tags IS NOT NULL
      LIMIT 50
    `).all()

    // Get memory IDs
    const memories = await c.env.DB.prepare(`
      SELECT id FROM memory_matter
      ORDER BY timestamp_actual DESC
      LIMIT 100
    `).all()

    // Get synthesis IDs
    const syntheses = await c.env.DB.prepare(`
      SELECT id FROM synthesis_outputs
      ORDER BY harvest_date DESC
      LIMIT 50
    `).all()

    return c.json({
      people: [],
      layers: layers.results?.map((r: any) => r.layers).filter(Boolean) || [],
      tags: tags.results?.map((r: any) => r.tags).filter(Boolean) || [],
      memory_ids: memories.results?.map((r: any) => r.id) || [],
      synthesis_ids: syntheses.results?.map((r: any) => r.id) || []
    })
  } catch (error) {
    console.error('Context data error:', error)
    return c.json({
      people: [],
      layers: [],
      tags: [],
      memory_ids: [],
      synthesis_ids: []
    })
  }
})

// Chat endpoint (placeholder - WebLLM will handle this client-side)
chatRoutes.post('/', async (c) => {
  const { messages } = await c.req.json()

  return c.json({
    response: 'Chat is handled client-side with WebLLM. This endpoint is a placeholder.',
    message: messages?.[messages.length - 1]?.content || '',
    context_used: 0
  })
})

// Run guided prompt (placeholder)
chatRoutes.post('/guided/:key', async (c) => {
  const key = c.req.param('key')

  return c.json({
    prompt_key: key,
    response: `Guided prompt "${key}" will be processed with WebLLM client-side.`,
    status: 'pending_client_processing'
  })
})

// Session focus (placeholder)
chatRoutes.get('/focus', async (c) => {
  return c.json({ focus: null })
})

chatRoutes.post('/focus', async (c) => {
  const focus = await c.req.json()
  return c.json({ focus, saved: true })
})

chatRoutes.delete('/focus', async (c) => {
  return c.json({ cleared: true })
})

// Debug parse (placeholder)
chatRoutes.post('/debug-parse', async (c) => {
  const message = c.req.query('message') || ''
  return c.json({
    message,
    parsed: { intent: 'unknown', entities: [] }
  })
})
