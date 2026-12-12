const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const dashboard = fs.readFileSync(path.join(__dirname, '../../docs/index.html'));
http.createServer((req, res) => {
  if (req.method !== 'GET' || !['/', '/dashboard.html'].includes(new URL(req.url, 'http://127.0.0.1').pathname)) {
    res.writeHead(404).end();
    return;
  }
  res.writeHead(200, {'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store'});
  res.end(dashboard);
}).listen(18765, '127.0.0.1');
