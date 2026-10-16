// API de brinquedo para o teste de instalação do palco: node alvo.js <porta> <arquivo-de-log>
'use strict'
const http = require('http')
const fs = require('fs')

const porta = Number(process.argv[2] || 18950)
const log = process.argv[3] || 'alvo.log'
const salas = [{ id: 'sala-azul', nome: 'Sala Azul', lugares: 6 }, { id: 'sala-verde', nome: 'Sala Verde', lugares: 12 }]
const reservas = {}
const escrever = (texto) => fs.appendFileSync(log, `${new Date().toISOString()} ${texto}\n`)

const ler = (req) => new Promise(resolve => {
  let dados = ''
  req.on('data', c => { dados += c })
  req.on('end', () => { try { resolve(dados ? JSON.parse(dados) : {}) } catch (_) { resolve({}) } })
})

http.createServer(async (req, res) => {
  const responder = (status, corpo) => { res.writeHead(status, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(corpo)) }
  const corpo = await ler(req)
  const logado = req.headers.authorization === 'Bearer tk-exemplo-123'
  if (req.method === 'POST' && req.url === '/api/login') {
    return corpo.password === 'senha-de-teste' ? responder(200, { token: 'tk-exemplo-123', user: { id: 42, name: 'Pessoa Teste' } }) : responder(401, { detail: 'credenciais inválidas' })
  }
  if (!logado) return responder(401, { detail: 'token ausente ou inválido' })
  if (req.method === 'GET' && req.url === '/api/salas') return responder(200, { total: salas.length, salas })
  if (req.method === 'POST' && req.url === '/api/reservas') {
    const ocupada = Object.values(reservas).some(r => r.sala === corpo.sala && r.inicio === corpo.inicio)
    if (ocupada) return responder(409, { code: 'horario_ocupado', detail: 'A sala já está reservada nesse horário' })
    const id = `rs-${Date.now().toString(36)}`
    reservas[id] = { id, sala: corpo.sala, inicio: corpo.inicio, status: 'PENDENTE' }
    escrever(`[worker] tarefa reservas.confirmar[${id}] recebida`)
    setTimeout(() => escrever(`[worker] convite enviado reserva=${id} participantes=${(corpo.participantes || []).length}`), 1200)
    setTimeout(() => { reservas[id].status = 'CONFIRMADA'; escrever(`[worker] tarefa reservas.confirmar[${id}] concluída em 2.1s: CONFIRMADA`) }, 2500)
    return responder(202, reservas[id])
  }
  const m = req.url.match(/^\/api\/reservas\/([\w-]+)$/)
  if (req.method === 'GET' && m && reservas[m[1]]) return responder(200, reservas[m[1]])
  responder(404, { detail: 'não encontrado' })
}).listen(porta, '127.0.0.1', () => console.log(JSON.stringify({ alvo: `http://127.0.0.1:${porta}`, log })))
