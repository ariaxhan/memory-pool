import { Hono } from 'hono'

interface Env {
  DB: D1Database
}

export const configRoutes = new Hono<{ Bindings: Env }>()

// Get config
configRoutes.get('/', async (c) => {
  try {
    const config = await c.env.DB.prepare(
      'SELECT * FROM user_config LIMIT 1'
    ).first()

    if (!config) {
      return c.json({
        user_name: '',
        relationship_names: [],
        setup_complete: false,
        theme: 'dark'
      })
    }

    return c.json({
      user_name: (config as any).user_name || '',
      relationship_names: JSON.parse((config as any).relationship_names || '[]'),
      setup_complete: (config as any).setup_complete === 1,
      theme: (config as any).theme || 'dark'
    })
  } catch (error) {
    console.error('Config fetch error:', error)
    return c.json({
      user_name: '',
      relationship_names: [],
      setup_complete: false,
      theme: 'dark'
    })
  }
})

// Update config
configRoutes.put('/', async (c) => {
  try {
    const body = await c.req.json()

    // Check if config exists
    const existing = await c.env.DB.prepare(
      'SELECT id FROM user_config LIMIT 1'
    ).first()

    if (existing) {
      await c.env.DB.prepare(`
        UPDATE user_config SET
          user_name = COALESCE(?, user_name),
          relationship_names = COALESCE(?, relationship_names),
          theme = COALESCE(?, theme),
          updated_at = ?
        WHERE id = ?
      `).bind(
        body.user_name,
        body.relationship_names ? JSON.stringify(body.relationship_names) : null,
        body.theme,
        new Date().toISOString(),
        (existing as any).id
      ).run()
    } else {
      await c.env.DB.prepare(`
        INSERT INTO user_config (id, user_name, relationship_names, setup_complete, theme, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
      `).bind(
        crypto.randomUUID(),
        body.user_name || '',
        JSON.stringify(body.relationship_names || []),
        0,
        body.theme || 'dark',
        new Date().toISOString(),
        new Date().toISOString()
      ).run()
    }

    const config = await c.env.DB.prepare(
      'SELECT * FROM user_config LIMIT 1'
    ).first()

    return c.json({
      user_name: (config as any)?.user_name || '',
      relationship_names: JSON.parse((config as any)?.relationship_names || '[]'),
      setup_complete: (config as any)?.setup_complete === 1,
      theme: (config as any)?.theme || 'dark'
    })
  } catch (error) {
    console.error('Config update error:', error)
    return c.json({ error: 'Failed to update config' }, 500)
  }
})

// Get user name
configRoutes.get('/user-name', async (c) => {
  try {
    const config = await c.env.DB.prepare(
      'SELECT user_name FROM user_config LIMIT 1'
    ).first()

    return c.json({ user_name: (config as any)?.user_name || '' })
  } catch (error) {
    return c.json({ user_name: '' })
  }
})

// Set user name
configRoutes.put('/user-name', async (c) => {
  try {
    const { name } = await c.req.json()

    const existing = await c.env.DB.prepare(
      'SELECT id FROM user_config LIMIT 1'
    ).first()

    if (existing) {
      await c.env.DB.prepare(
        'UPDATE user_config SET user_name = ?, updated_at = ? WHERE id = ?'
      ).bind(name, new Date().toISOString(), (existing as any).id).run()
    } else {
      await c.env.DB.prepare(`
        INSERT INTO user_config (id, user_name, relationship_names, setup_complete, theme, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
      `).bind(
        crypto.randomUUID(),
        name,
        '[]',
        0,
        'dark',
        new Date().toISOString(),
        new Date().toISOString()
      ).run()
    }

    return c.json({ user_name: name, success: true })
  } catch (error) {
    console.error('Set user name error:', error)
    return c.json({ error: 'Failed to set user name' }, 500)
  }
})

// Get setup status
configRoutes.get('/setup-status', async (c) => {
  try {
    const config = await c.env.DB.prepare(
      'SELECT setup_complete FROM user_config LIMIT 1'
    ).first()

    return c.json({ setup_complete: (config as any)?.setup_complete === 1 })
  } catch (error) {
    return c.json({ setup_complete: false })
  }
})

// Complete setup
configRoutes.post('/setup-complete', async (c) => {
  try {
    const existing = await c.env.DB.prepare(
      'SELECT id FROM user_config LIMIT 1'
    ).first()

    if (existing) {
      await c.env.DB.prepare(
        'UPDATE user_config SET setup_complete = 1, updated_at = ? WHERE id = ?'
      ).bind(new Date().toISOString(), (existing as any).id).run()
    } else {
      await c.env.DB.prepare(`
        INSERT INTO user_config (id, user_name, relationship_names, setup_complete, theme, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
      `).bind(
        crypto.randomUUID(),
        '',
        '[]',
        1,
        'dark',
        new Date().toISOString(),
        new Date().toISOString()
      ).run()
    }

    return c.json({ setup_complete: true, success: true })
  } catch (error) {
    console.error('Complete setup error:', error)
    return c.json({ error: 'Failed to complete setup' }, 500)
  }
})
