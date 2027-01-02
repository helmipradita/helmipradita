// Public, stateless renderer. No GitHub access or credentials.
function badges(request) {
  const match = /^\/v1\/(\d{1,7})-(\d{1,7})-(\d{1,7})\.svg$/.exec(new URL(request.url).pathname)
  if (!match || request.method !== 'GET') return new Response(null, {status: 404})
  const [merged, open, closed] = match.slice(1).map(Number)
  const counts = [merged + open + closed, merged, open, closed]
  const colors = ['0969da', '8250df', '1a7f37', 'cf222e']
  const groups = ['Tracked', 'Merged', 'Open', 'Closed'].map((label, i) =>
    `<g transform="translate(${i * 150} 0)"><rect width="144" height="28" rx="5" fill="#${colors[i]}"/><text x="72" y="19" text-anchor="middle" fill="white" font-family="Verdana,sans-serif" font-size="13">${label} ${counts[i]}</text></g>`
  )
  return new Response(`<svg xmlns="http://www.w3.org/2000/svg" width="594" height="28" viewBox="0 0 594 28">${groups.join('')}</svg>`, {
    headers: {'Content-Type': 'image/svg+xml', 'Cache-Control': 'public, max-age=86400', 'X-Content-Type-Options': 'nosniff'}
  })
}
addEventListener('fetch', event => event.respondWith(badges(event.request)))
