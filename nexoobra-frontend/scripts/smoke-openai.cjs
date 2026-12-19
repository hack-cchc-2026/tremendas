'use strict';
// One real provider request with fictional data, never with project/user records.
// Run from nexoobra-frontend: node --env-file=backend/.env scripts/smoke-openai.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { createServer } = require('../backend/server.cjs');
const snapshot = {
  stock: { quantity: 240, daily: 80, lead: 4, reserve: 1 },
  crew: { required: 12, present: 8, qualifiedAvailable: 3, stage: 'I' },
  order: { daysToNeed: 2, daysToDelivery: 5, received: false, stage: 'I' },
  activities: ['F', 'E', 'I', 'P', 'T'].map(id => ({ id, actual: 50, plan: 60 })),
  incidents: [{ id: 101, stage: 'E', type: 'equipment' }]
};
async function main() {
  if (!process.env.OPENAI_API_KEY?.trim()) {
    console.error('PENDIENTE: configura OPENAI_API_KEY en backend/.env (no subir a Git).');
    process.exitCode = 2;
    return;
  }
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'nexo-real-'));
  const server = createServer({ file: path.join(dir, 'snapshot.json') });
  try {
    await new Promise((resolve, reject) => {
      server.once('error', reject);
      server.listen(0, '127.0.0.1', resolve);
    });
    const base = 'http://127.0.0.1:' + server.address().port;
    const request = async (route, method = 'GET', body) => {
      const response = await fetch(base + route, {
        method, headers: { 'Content-Type': 'application/json' },
        body: body === undefined ? undefined : JSON.stringify(body),
        signal: AbortSignal.timeout(45000)
      });
      const data = await response.json();
      if (!response.ok) throw new Error('HTTP ' + response.status + ': ' + (data.error || 'Solicitud rechazada'));
      return data;
    };
    assert.equal((await request('/api/health')).aiConfigured, true);
    const saved = await request('/api/projects/demo/snapshot', 'PUT', { expectedRevision: 0, snapshot });
    assert.equal(saved.record.revision, 1);
    const stock = saved.facts.find(f => f.id === 'STOCK');
    assert.equal(stock.evidence.shortfall, 160);
    assert.equal(stock.evidence.gap, 1);
    const result = await request('/api/projects/demo/analyze', 'POST', { revision: 1 });
    assert.equal(result.source, 'openai');
    assert.equal(result.revision, 1);
    assert.ok(result.model && result.summary && result.limitations);
    assert.ok(result.actions.length > 0, 'El escenario de riesgo debe devolver al menos una acción.');
    assert.ok(result.actions.every(a => a.evidence_ids.length > 0 && a.evidence_ids.every(id => saved.facts.some(f => f.id === id))));
    console.log(JSON.stringify({ status: 'PASS', provider: result.source, model: result.model, revision: result.revision, facts: saved.facts.length, summary: result.summary, actions: result.actions, limitations: result.limitations }, null, 2));
  } finally {
    if (server.listening) await new Promise(resolve => server.close(resolve));
    fs.rmSync(dir, { recursive: true, force: true });
  }
}
main().catch(error => {
  console.error('FAIL: ' + error.message);
  process.exitCode = 1;
});
