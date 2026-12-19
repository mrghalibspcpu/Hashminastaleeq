import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const FONT_DIR = path.resolve(__dirname, '..', 'fonts')
const REFERENCE_TTF = path.resolve(__dirname, '..', 'Jameel Noori Nastaleeq Regular.ttf')
const REFERENCE_ALIAS = 'reference.ttf'
const REFERENCE_KASHEEDA_TTF = path.resolve(__dirname, '..', 'Jameel-Noori-Nastaleeq-Kasheeda.ttf')
const REFERENCE_KASHEEDA_ALIAS = 'reference-kasheeda.ttf'
const REFERENCE_QALMI_TTF = path.resolve(__dirname, '..', 'Al Qalam Quran Majeed Web.ttf')
const REFERENCE_QALMI_ALIAS = 'reference-qalmi.ttf'

/**
 * Serve the repository's `fonts/` directory at /fonts/ in dev, and copy it
 * into dist/ on build. Keeps one single copy of the fonts in the repository.
 */
function repoFonts() {
  const typeOf = (f) =>
    f.endsWith('.woff2') ? 'font/woff2'
      : f.endsWith('.ttf') ? 'font/ttf'
        : 'application/octet-stream'
  return {
    name: 'hashmi-repo-fonts',
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        const url = (req.url || '').split('?')[0]
        const m = url.match(/^\/fonts\/(.+)$/)
        if (!m) return next()
        const asked = decodeURIComponent(m[1])
        const alias = {
          [REFERENCE_ALIAS]: REFERENCE_TTF,
          [REFERENCE_KASHEEDA_ALIAS]: REFERENCE_KASHEEDA_TTF,
          [REFERENCE_QALMI_ALIAS]: REFERENCE_QALMI_TTF,
        }[asked]
        if (alias) {
          if (!fs.existsSync(alias)) return next()
          res.setHeader('Content-Type', 'font/ttf')
          res.setHeader('Cache-Control', 'no-cache')
          return fs.createReadStream(alias).pipe(res)
        }
        const file = path.join(FONT_DIR, asked)
        if (!file.startsWith(FONT_DIR) || !fs.existsSync(file) ||
            !fs.statSync(file).isFile()) return next()
        res.setHeader('Content-Type', typeOf(file))
        res.setHeader('Cache-Control', 'no-cache')
        fs.createReadStream(file).pipe(res)
      })
    },
    closeBundle() {
      const out = path.resolve(__dirname, 'dist', 'fonts')
      if (!fs.existsSync(FONT_DIR)) return
      fs.mkdirSync(out, { recursive: true })
      for (const f of fs.readdirSync(FONT_DIR)) {
        fs.copyFileSync(path.join(FONT_DIR, f), path.join(out, f))
      }
      if (fs.existsSync(REFERENCE_TTF)) {
        fs.copyFileSync(REFERENCE_TTF, path.join(out, REFERENCE_ALIAS))
      }
      if (fs.existsSync(REFERENCE_KASHEEDA_TTF)) {
        fs.copyFileSync(REFERENCE_KASHEEDA_TTF, path.join(out, REFERENCE_KASHEEDA_ALIAS))
      }
      if (fs.existsSync(REFERENCE_QALMI_TTF)) {
        fs.copyFileSync(REFERENCE_QALMI_TTF, path.join(out, REFERENCE_QALMI_ALIAS))
      }
    },
  }
}

export default defineConfig({
  plugins: [react(), repoFonts()],
  base: './',
  server: {
    host: '0.0.0.0',
    port: 5173,
    strictPort: true,
    allowedHosts: true,
  },
  preview: { host: '0.0.0.0', port: 4173, allowedHosts: true },
  build: { chunkSizeWarningLimit: 1200 },
})
