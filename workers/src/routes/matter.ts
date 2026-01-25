import { Hono } from 'hono'

interface Env {
  DB: D1Database
}

export const matterRoutes = new Hono<{ Bindings: Env }>()

// Get all matter with optional filters
matterRoutes.get('/', async (c) => {
  const { layer, min_toxicity, max_toxicity, limit, offset, search } = c.req.query()

  let query = 'SELECT * FROM memory_matter WHERE 1=1'
  const params: (string | number)[] = []

  if (layer) {
    query += ' AND layers LIKE ?'
    params.push(`%${layer}%`)
  }

  if (min_toxicity) {
    query += ' AND toxicity >= ?'
    params.push(parseInt(min_toxicity))
  }

  if (max_toxicity) {
    query += ' AND toxicity <= ?'
    params.push(parseInt(max_toxicity))
  }

  if (search) {
    query += ' AND (raw LIKE ? OR tags LIKE ? OR name LIKE ?)'
    params.push(`%${search}%`, `%${search}%`, `%${search}%`)
  }

  query += ' ORDER BY timestamp_actual DESC'

  if (limit) {
    query += ' LIMIT ?'
    params.push(parseInt(limit))
  }

  if (offset) {
    query += ' OFFSET ?'
    params.push(parseInt(offset))
  }

  try {
    const result = await c.env.DB.prepare(query).bind(...params).all()
    return c.json(result.results || [])
  } catch (error) {
    console.error('Matter fetch error:', error)
    return c.json([])
  }
})

// Get single matter by ID
matterRoutes.get('/:id', async (c) => {
  const id = c.req.param('id')

  try {
    const result = await c.env.DB.prepare(
      'SELECT * FROM memory_matter WHERE id = ?'
    ).bind(id).first()

    if (!result) {
      return c.json({ error: 'Matter not found' }, 404)
    }

    return c.json(result)
  } catch (error) {
    console.error('Matter fetch error:', error)
    return c.json({ error: 'Failed to fetch matter' }, 500)
  }
})

// Create new matter
matterRoutes.post('/', async (c) => {
  try {
    const body = await c.req.json()
    const id = crypto.randomUUID()
    const now = new Date().toISOString()

    await c.env.DB.prepare(`
      INSERT INTO memory_matter (
        id, timestamp_actual, timestamp_confidence, source_type, source_date,
        raw, layers, tags, toxicity, nutrient_density, decay_state,
        pool_reaction, linked_matter, name, created_at, updated_at
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `).bind(
      id,
      body.timestamp_actual || now.split('T')[0],
      body.timestamp_confidence || 'exact',
      body.source_type || 'journal',
      body.source_date || null,
      body.raw,
      body.layers || '',
      body.tags || '',
      body.toxicity || 0,
      body.nutrient_density || 0,
      body.decay_state || 'fresh',
      body.pool_reaction || '',
      body.linked_matter || '',
      body.name || '',
      now,
      now
    ).run()

    return c.json({ id, ...body, created_at: now, updated_at: now }, 201)
  } catch (error) {
    console.error('Matter create error:', error)
    return c.json({ error: 'Failed to create matter' }, 500)
  }
})

// Update matter
matterRoutes.put('/:id', async (c) => {
  const id = c.req.param('id')

  try {
    const body = await c.req.json()
    const now = new Date().toISOString()

    const updates: string[] = []
    const params: (string | number | null)[] = []

    const fields = [
      'timestamp_actual', 'timestamp_confidence', 'source_type', 'source_date',
      'raw', 'layers', 'tags', 'toxicity', 'nutrient_density', 'decay_state',
      'pool_reaction', 'linked_matter', 'name'
    ]

    for (const field of fields) {
      if (body[field] !== undefined) {
        updates.push(`${field} = ?`)
        params.push(body[field])
      }
    }

    if (updates.length === 0) {
      return c.json({ error: 'No fields to update' }, 400)
    }

    updates.push('updated_at = ?')
    params.push(now)
    params.push(id)

    await c.env.DB.prepare(
      `UPDATE memory_matter SET ${updates.join(', ')} WHERE id = ?`
    ).bind(...params).run()

    const result = await c.env.DB.prepare(
      'SELECT * FROM memory_matter WHERE id = ?'
    ).bind(id).first()

    return c.json(result)
  } catch (error) {
    console.error('Matter update error:', error)
    return c.json({ error: 'Failed to update matter' }, 500)
  }
})

// Delete matter
matterRoutes.delete('/:id', async (c) => {
  const id = c.req.param('id')

  try {
    await c.env.DB.prepare(
      'DELETE FROM memory_matter WHERE id = ?'
    ).bind(id).run()

    return c.json({ deleted: true })
  } catch (error) {
    console.error('Matter delete error:', error)
    return c.json({ error: 'Failed to delete matter' }, 500)
  }
})

// Import matter (bulk)
matterRoutes.post('/import', async (c) => {
  try {
    const { rows } = await c.req.json()
    const now = new Date().toISOString()
    let imported = 0
    const errors: { row: number; error: string }[] = []

    for (let i = 0; i < rows.length; i++) {
      const row = rows[i]
      try {
        const id = row.id || crypto.randomUUID()
        await c.env.DB.prepare(`
          INSERT INTO memory_matter (
            id, timestamp_actual, timestamp_confidence, source_type, source_date,
            raw, layers, tags, toxicity, nutrient_density, decay_state,
            pool_reaction, linked_matter, name, created_at, updated_at
          ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        `).bind(
          id,
          row.timestamp_actual || now.split('T')[0],
          row.timestamp_confidence || 'exact',
          row.source_type || 'import',
          row.source_date || null,
          row.raw || '',
          row.layers || '',
          row.tags || '',
          row.toxicity || 0,
          row.nutrient_density || 0,
          row.decay_state || 'fresh',
          row.pool_reaction || '',
          row.linked_matter || '',
          row.name || '',
          now,
          now
        ).run()
        imported++
      } catch (err) {
        errors.push({ row: i, error: String(err) })
      }
    }

    return c.json({ imported, errors })
  } catch (error) {
    console.error('Import error:', error)
    return c.json({ error: 'Failed to import' }, 500)
  }
})

// Semantic search placeholder (basic text search for now)
matterRoutes.post('/search/semantic', async (c) => {
  try {
    const { query, limit = 10 } = await c.req.json()

    const result = await c.env.DB.prepare(`
      SELECT * FROM memory_matter
      WHERE raw LIKE ? OR tags LIKE ? OR name LIKE ?
      ORDER BY timestamp_actual DESC
      LIMIT ?
    `).bind(`%${query}%`, `%${query}%`, `%${query}%`, limit).all()

    return c.json({
      query,
      count: result.results?.length || 0,
      results: result.results || []
    })
  } catch (error) {
    console.error('Search error:', error)
    return c.json({ query: '', count: 0, results: [] })
  }
})

// Hybrid search placeholder
matterRoutes.post('/search/hybrid', async (c) => {
  try {
    const { query, limit = 10, semantic_weight = 0.7 } = await c.req.json()

    const result = await c.env.DB.prepare(`
      SELECT * FROM memory_matter
      WHERE raw LIKE ? OR tags LIKE ? OR name LIKE ?
      ORDER BY timestamp_actual DESC
      LIMIT ?
    `).bind(`%${query}%`, `%${query}%`, `%${query}%`, limit).all()

    return c.json({
      query,
      semantic_weight,
      count: result.results?.length || 0,
      results: result.results || []
    })
  } catch (error) {
    console.error('Search error:', error)
    return c.json({ query: '', semantic_weight: 0.7, count: 0, results: [] })
  }
})

// Find similar (placeholder)
matterRoutes.get('/:id/similar', async (c) => {
  const id = c.req.param('id')
  const limit = parseInt(c.req.query('limit') || '5')

  try {
    // Get source matter
    const source = await c.env.DB.prepare(
      'SELECT * FROM memory_matter WHERE id = ?'
    ).bind(id).first()

    if (!source) {
      return c.json({ source_id: id, count: 0, similar: [] })
    }

    // Simple similarity: same tags or layers
    const result = await c.env.DB.prepare(`
      SELECT * FROM memory_matter
      WHERE id != ? AND (
        layers LIKE ? OR tags LIKE ?
      )
      ORDER BY timestamp_actual DESC
      LIMIT ?
    `).bind(
      id,
      `%${(source as any).layers?.split(',')[0] || ''}%`,
      `%${(source as any).tags?.split(',')[0] || ''}%`,
      limit
    ).all()

    return c.json({
      source_id: id,
      count: result.results?.length || 0,
      similar: result.results || []
    })
  } catch (error) {
    console.error('Similar search error:', error)
    return c.json({ source_id: id, count: 0, similar: [] })
  }
})
