// dev helper: reload with fresh files (await import(...).then(m => m.go())) 
export async function go() { for (const f of ['/js/river.js', '/js/main.js', '/js/assets.js', '/js/life.js', '/js/data/river-map.js', '/assets/river/river.glb', '/js/cities.js']) await fetch(f, { cache: 'reload' }); setTimeout(() => location.reload(), 30); return 'reloading'; }
