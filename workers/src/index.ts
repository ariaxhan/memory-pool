import { Hono } from 'hono'
import { cors } from 'hono/cors'
import { matterRoutes } from './routes/matter'
import { synthesisRoutes } from './routes/synthesis'
import { poolRoutes } from './routes/pool'
import { chatRoutes } from './routes/chat'
import { configRoutes } from './routes/config'

export interface Env {
  DB: D1Database
  ALLOWED_ORIGINS: string
}

const app = new Hono<{ Bindings: Env }>()

// CORS middleware
app.use('*', async (c, next) => {
  const allowedOrigins = c.env.ALLOWED_ORIGINS?.split(',') || ['*']
  const origin = c.req.header('Origin') || ''

  if (allowedOrigins.includes('*') || allowedOrigins.includes(origin)) {
    c.header('Access-Control-Allow-Origin', origin || '*')
    c.header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
    c.header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
  }

  if (c.req.method === 'OPTIONS') {
    return c.text('', 204)
  }

  await next()
})

// Health check
app.get('/api/health', (c) => {
  return c.json({
    status: 'alive',
    pool: 'breathing',
    version: '1.0.1',
    features: ['matter', 'synthesis', 'pool', 'chat', 'config']
  })
})

// Mount routes
app.route('/api/matter', matterRoutes)
app.route('/api/synthesis', synthesisRoutes)
app.route('/api/pool', poolRoutes)
app.route('/api/chat', chatRoutes)
app.route('/api/config', configRoutes)

// Catch-all for unimplemented routes
app.all('/api/*', (c) => {
  return c.json({ error: 'Not implemented', path: c.req.path }, 501)
})

export default app
