// V, QA_DISPLAY e CDP no ambiente; rodar em <gravação>/work, onde está o playwright-core.
const path = require('path')
const api = require(path.join(process.env.SK, 'scripts/palco-api/api-lib.js'))

;(async () => {
  const a = await api.iniciar({ video: process.env.V, display: process.env.QA_DISPLAY, cdp: process.env.CDP })
  await a.cena('abertura', async () => { await a.apontar('#etapas', { dy: 0 }) })
  await a.cena('login-req', async () => { await a.destacar('req.body.email'); await a.pausa(1800); await a.destacar('req.body.password') }, async () => { await a.mostrar('login') })
  await a.cena('login-res', async () => { await a.enviar(); await a.destacar('res.status'); await a.pausa(1500); await a.destacar('res.body.token') })
  await a.cena('salas', async () => { await a.destacar('req.headers.authorization'); await a.pausa(1500); await a.enviar(); await a.destacar('res.body.total') }, async () => { await a.mostrar('salas') })
  await a.cena('reserva-req', async () => { await a.destacar('req.body.sala'); await a.pausa(1500); await a.destacar('req.body.inicio') }, async () => { await a.mostrar('reserva') })
  await a.cena('reserva-res', async () => { await a.enviar(); await a.destacar('res.status'); await a.pausa(1500); await a.destacar('res.body.status') })
  await a.cena('conflito', async () => { await a.apontar('#nota', { dx: -300 }); await a.pausa(2500); await a.enviar(); await a.destacar('res.status'); await a.pausa(1200); await a.destacar('res.body.code', { manter: true }) }, async () => { await a.mostrar('conflito') })
  await a.cena('worker', async () => { await a.enviar(); await a.destacar('log:recebida'); await a.pausa(2500); await a.destacar('log:convite'); await a.pausa(2500); await a.destacar('log:concluída') }, async () => { await a.mostrar('worker') })
  await a.cena('consulta', async () => { await a.enviar(); await a.destacar('res.body.status') }, async () => { await a.mostrar('consulta') })
  await a.cena('fechamento', async () => { await a.limpar(); await a.apontar('#etapas') })
  await a.fim()
})().catch(e => { console.error(e); process.exit(1) })
