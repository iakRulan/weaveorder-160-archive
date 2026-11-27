const defaultServer = 'http://127.0.0.1:8000'
const statusNames = {
  queued: '等待运行', running: '正在编排', waiting_approval: '等待审批',
  ok: '已完成', ok_with_warnings: '完成，含待核实项', degraded: '已降级',
  failed: '任务失败', error: '运行出错', cancelled: '已取消', needs_input: '需要补充信息'
}
const eventNames = {
  stage_start: '阶段开始', stage_end: '阶段结束', step_start: '开始执行',
  step_end: '步骤结果', tool_call: '工具调用', tool_result: '工具返回',
  repair_attempt: '自动修复', optimization: '预算优化', replan: '重规划',
  approval_required: '等待确认', approval_result: '审批已记录', run_end: '运行结束'
}

function request(base, path, method, data) {
  return new Promise((resolve, reject) => {
    wx.request({
      url: base + path,
      method: method || 'GET',
      data,
      timeout: 12000,
      success(res) {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data)
        } else {
          const detail = res.data && res.data.detail
          const error = new Error(typeof detail === 'string' ? detail : '请求失败，HTTP ' + res.statusCode)
          error.statusCode = res.statusCode
          reject(error)
        }
      },
      fail() {
        reject(new Error('无法连接服务，请检查地址、网络及微信合法域名设置。'))
      }
    })
  })
}

function dateAfter(days) {
  const date = new Date()
  date.setDate(date.getDate() + days)
  return [date.getFullYear(), String(date.getMonth() + 1).padStart(2, '0'), String(date.getDate()).padStart(2, '0')].join('-')
}

function sampleGoal() {
  return '安排 ' + dateAfter(10) + ' 上海到深圳客户拜访，' + dateAfter(12) + ' 返回，预算 4000 元，优先直飞。'
}

function normalizeServer(value) {
  const server = value.trim().replace(/\/+$/, '')
  if (!/^https:\/\/[a-z0-9.-]+(?::\d{1,5})?$/i.test(server) &&
      !/^http:\/\/(?:127\.0\.0\.1|localhost):\d{1,5}$/.test(server)) {
    throw new Error('请输入 HTTPS 服务域名。本机开发可用 http://127.0.0.1:8000。')
  }
  return server
}

Page({
  data: {
    serverInput: defaultServer, server: '', connected: false, working: false, error: '',
    goal: '', runInput: '', runId: '', active: false, status: '', stage: '',
    canUseModel: false, useModel: false, modelName: '',
    canUseFlyai: false, useFlyai: false, runSource: '', runModel: '',
    approval: null, facts: {}, hasTotal: false, metrics: {}, events: [], report: ''
  },

  onLoad() {
    const serverInput = wx.getStorageSync('weaveorder-server') || defaultServer
    this.cursor = 0
    this.generation = 0
    this.setData({ serverInput, goal: sampleGoal() })
    this.connect()
  },

  onShow() {
    this.visible = true
    if (this.data.runId && this.data.active) this.refresh()
  },

  onHide() {
    this.visible = false
    clearTimeout(this.timer)
  },

  onUnload() {
    this.onHide()
    this.generation++
  },

  changeServer(e) { this.setData({ serverInput: e.detail.value }) },
  changeGoal(e) { this.setData({ goal: e.detail.value }) },
  changeRun(e) { this.setData({ runInput: e.detail.value }) },
  setModel(e) { this.setData({ useModel: e.detail.value && this.data.canUseModel }) },
  setFlyai(e) { this.setData({ useFlyai: e.detail.value && this.data.canUseFlyai }) },
  fillExample() { this.setData({ goal: sampleGoal() }) },

  async connect() {
    if (this.data.working) return
    this.setData({ working: true, error: '' })
    try {
      const server = normalizeServer(this.data.serverInput)
      const health = await request(server, '/api/health')
      if (!health.ok) throw new Error('目标地址未返回织序服务的健康状态。')
      const canUseModel = !!health.key_configured && health.demo_mode !== 'mock'
      const canUseFlyai = (health.quote_sources || []).includes('flyai')
      if (server !== this.data.server) this.resetRun()
      this.setData({
        server, connected: true, canUseModel, useModel: canUseModel,
        canUseFlyai, useFlyai: canUseFlyai, modelName: health.model || ''
      })
      wx.setStorageSync('weaveorder-server', server)
    } catch (error) {
      this.setData({ error: error.message })
    } finally {
      this.setData({ working: false })
    }
  },

  resetRun() {
    clearTimeout(this.timer)
    this.generation++
    this.cursor = 0
    this.setData({
      runId: '', active: false, status: '', stage: '', events: [], report: '',
      approval: null, facts: {}, hasTotal: false, metrics: {}, runSource: '', runModel: ''
    })
  },

  async startRun() {
    const state = this.data
    if (state.working || state.active || !state.connected) return
    const goal = state.goal.trim()
    if (goal.length < 2) {
      this.setData({ error: '请输入差旅目标。' })
      return
    }
    this.setData({ working: true, error: '' })
    try {
      const run = await request(state.server, '/api/runs', 'POST', {
        goal, mode: 'dag', mock: !state.useModel,
        quote_source: state.useFlyai ? 'flyai' : 'catalog',
        use_memory: false, auto_approve: false
      })
      this.openRun(run.run_id)
    } catch (error) {
      this.setData({ error: error.message })
    } finally {
      this.setData({ working: false })
    }
  },

  openEnteredRun() {
    const runId = this.data.runInput.trim()
    if (!/^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$/.test(runId)) {
      this.setData({ error: '请输入网页控制台上的运行 ID。' })
      return
    }
    this.openRun(runId)
  },

  openRun(runId) {
    this.resetRun()
    this.setData({ runId, runInput: runId, status: '正在读取', active: true, error: '' })
    this.refresh()
  },

  async refresh() {
    const { runId, server } = this.data
    const generation = this.generation
    if (!runId || this.inflight === generation) return
    clearTimeout(this.timer)
    this.inflight = generation
    try {
      const path = '/api/runs/' + encodeURIComponent(runId) + '/progress?after=' + this.cursor
      const run = await request(server, path)
      if (this.generation !== generation) return
      this.cursor = run.cursor
      const incoming = run.events.map(event => ({
        seq: event.seq,
        title: eventNames[event.type] || event.type,
        detail: event.note || event.label || event.action || event.message || event.reason ||
          event.summary || [event.step_id, event.tool, event.status].filter(Boolean).join(' · ')
      }))
      const stage = [...run.events].reverse().find(event => event.type === 'stage_start')
      const approval = run.pending[0] || null
      const facts = run.facts || {}
      this.setData({
        active: run.active,
        status: approval ? '等待审批' : (statusNames[run.status] || run.status),
        stage: stage ? stage.label : this.data.stage,
        runSource: run.quote_source === 'flyai' ? '飞猪实时查询' : '内置目录',
        runModel: run.mock ? '规则规划' : (run.planner === 'rule' ? '规则回退' : run.model),
        facts, hasTotal: Number.isFinite(facts.total), metrics: run.metrics || {}, report: run.report,
        events: this.data.events.concat(incoming).sort((a, b) => b.seq - a.seq).slice(0, 30),
        approval,
        error: run.error || ''
      })
      if (run.active && this.visible) this.timer = setTimeout(() => this.refresh(), 1500)
    } catch (error) {
      if (this.generation === generation) {
        this.setData({ error: error.message })
        if (error.statusCode === 404) {
          this.setData({ active: false, status: '未找到运行' })
        } else if (this.visible) {
          this.timer = setTimeout(() => this.refresh(), 3500)
        }
      }
    } finally {
      if (this.inflight === generation) this.inflight = null
    }
  },

  resolveApproval(e) {
    const { approval, runId, server, working } = this.data
    if (!approval || working) return
    const approved = e.currentTarget.dataset.approved === 'yes'
    wx.showModal({
      title: approved ? '确认行程方案' : '拒绝行程方案',
      content: '操作会写入执行记录。织序仅记录审批，不下单或付款。',
      success: async res => {
        if (!res.confirm || this.data.runId !== runId || this.data.working) return
        this.setData({ working: true, error: '' })
        try {
          await request(server, '/api/runs/' + encodeURIComponent(runId) + '/approve', 'POST', {
            approval_id: approval.approval_id, approved,
            note: approved ? '微信小程序确认方案' : '微信小程序拒绝方案'
          })
          this.setData({ approval: null })
          this.refresh()
        } catch (error) {
          this.setData({ error: error.message })
        } finally {
          this.setData({ working: false })
        }
      }
    })
  },

  copyWeb() {
    wx.setClipboardData({ data: this.data.server + '/#run=' + encodeURIComponent(this.data.runId) })
  }
})
