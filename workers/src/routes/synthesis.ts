import { Hono } from 'hono'

interface Env {
  DB: D1Database
}

export const synthesisRoutes = new Hono<{ Bindings: Env }>()

// Get all synthesis outputs
synthesisRoutes.get('/', async (c) => {
  const { type, limit } = c.req.query()

  let query = 'SELECT * FROM synthesis_outputs WHERE 1=1'
  const params: (string | number)[] = []

  if (type) {
    query += ' AND type = ?'
    params.push(type)
  }

  query += ' ORDER BY harvest_date DESC'

  if (limit) {
    query += ' LIMIT ?'
    params.push(parseInt(limit))
  }

  try {
    const result = await c.env.DB.prepare(query).bind(...params).all()
    return c.json(result.results || [])
  } catch (error) {
    console.error('Synthesis fetch error:', error)
    return c.json([])
  }
})

// Get single synthesis by ID
synthesisRoutes.get('/:id', async (c) => {
  const id = c.req.param('id')

  try {
    const result = await c.env.DB.prepare(
      'SELECT * FROM synthesis_outputs WHERE id = ?'
    ).bind(id).first()

    if (!result) {
      return c.json({ error: 'Synthesis not found' }, 404)
    }

    return c.json(result)
  } catch (error) {
    console.error('Synthesis fetch error:', error)
    return c.json({ error: 'Failed to fetch synthesis' }, 500)
  }
})

// Create new synthesis
synthesisRoutes.post('/', async (c) => {
  try {
    const body = await c.req.json()
    const id = crypto.randomUUID()
    const now = new Date().toISOString()

    await c.env.DB.prepare(`
      INSERT INTO synthesis_outputs (
        id, type, derived_from, concentration, label, description,
        application, harvest_date, created_at
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    `).bind(
      id,
      body.type || 'manual',
      JSON.stringify(body.derived_from || []),
      body.concentration || 0,
      body.label || '',
      body.description || '',
      body.application || '',
      now,
      now
    ).run()

    return c.json({ id, ...body, harvest_date: now, created_at: now }, 201)
  } catch (error) {
    console.error('Synthesis create error:', error)
    return c.json({ error: 'Failed to create synthesis' }, 500)
  }
})

// Delete synthesis
synthesisRoutes.delete('/:id', async (c) => {
  const id = c.req.param('id')

  try {
    await c.env.DB.prepare(
      'DELETE FROM synthesis_outputs WHERE id = ?'
    ).bind(id).run()

    return c.json({ deleted: true })
  } catch (error) {
    console.error('Synthesis delete error:', error)
    return c.json({ error: 'Failed to delete synthesis' }, 500)
  }
})
